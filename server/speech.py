"""Development TTS provider. Only server-owned NPC utterances are synthesized."""
from collections import OrderedDict
from pathlib import Path
from threading import RLock
import hashlib
import json
import os
import time
import httpx

PROFILES=json.loads((Path(__file__).resolve().parents[1]/"content/voices.json").read_text())["profiles"]
MAX_AUDIO_BYTES=3*1024*1024
CACHE_BYTES=24*1024*1024
CACHE_TTL=600
cache=OrderedDict()
lock=RLock()
cache_size=0
class SpeechUnavailable(Exception):pass

def enabled():
    return bool(os.getenv("TTS_BASE_URL") and os.getenv("TTS_MODEL") and os.getenv("TTS_VOICE"))

def config(npc_id):
    voices=json.loads(os.getenv("TTS_VOICE_MAP","{}"))
    if not isinstance(voices,dict):raise ValueError("invalid voice map")
    voice=voices.get(npc_id,os.getenv("TTS_VOICE",""))
    if not isinstance(voice,str) or not voice or len(voice)>100:raise ValueError("invalid voice")
    return {"model":os.getenv("TTS_MODEL",""),"voice":voice,"speed":PROFILES.get(npc_id,{}).get("speed",1.0),"response_format":"mp3"}

def request_audio(payload):
    url=os.environ["TTS_BASE_URL"].rstrip("/")+"/audio/speech"
    headers={"Authorization":"Bearer "+os.getenv("TTS_API_KEY","")}
    with httpx.stream("POST",url,headers=headers,json=payload,timeout=httpx.Timeout(20,connect=5)) as r:
        r.raise_for_status()
        media=r.headers.get("content-type","").split(";")[0].lower()
        if media not in ("audio/mpeg","audio/mp3","application/octet-stream"):raise SpeechUnavailable("bad media")
        chunks=[];size=0
        for chunk in r.iter_bytes():
            size+=len(chunk)
            if size>MAX_AUDIO_BYTES:raise SpeechUnavailable("audio too large")
            chunks.append(chunk)
    data=b"".join(chunks)
    # ID3 tag or MPEG frame sync; reject JSON/HTML even with misleading headers.
    if len(data)<4 or not (data[:3]==b"ID3" or (data[0]==255 and data[1]&224==224)):raise SpeechUnavailable("invalid mp3")
    return data

def synthesize(session_id,npc_id,text):
    global cache_size
    if not enabled():raise SpeechUnavailable("TTS not configured")
    if not isinstance(text,str) or not 1<=len(text)<=300:raise SpeechUnavailable("invalid utterance")
    try:
        payload={**config(npc_id),"input":text}
        # Scope cache to one session; no cross-user audio reuse.
        key=hashlib.sha256(json.dumps([session_id,os.getenv("TTS_BASE_URL"),payload],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
        now=time.monotonic()
        with lock:
            for k,(ts,data,sid) in list(cache.items()):
                if now-ts>CACHE_TTL:
                    cache_size-=len(data);del cache[k]
            if key in cache:
                cache.move_to_end(key);return cache[key][1]
        data=request_audio(payload)
        with lock:
            if key in cache:return cache[key][1]
            while cache and cache_size+len(data)>CACHE_BYTES:
                _,(_,old,_)=cache.popitem(last=False);cache_size-=len(old)
            cache[key]=(time.monotonic(),data,session_id);cache_size+=len(data)
        return data
    except SpeechUnavailable:raise
    except Exception as e:raise SpeechUnavailable("synthesis unavailable") from e

def purge(session_id):
    global cache_size
    with lock:
        for k,(_,data,sid) in list(cache.items()):
            if sid==session_id:
                del cache[k];cache_size-=len(data)
