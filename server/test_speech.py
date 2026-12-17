import pytest
from fastapi.testclient import TestClient
from app import app,sessions
import speech
@pytest.fixture
def c(monkeypatch):
    sessions.clear()
    with speech.lock:
        speech.cache.clear();speech.cache_size=0
    monkeypatch.delenv("LLM_BASE_URL",raising=False)
    monkeypatch.delenv("TTS_BASE_URL",raising=False)
    monkeypatch.delenv("TTS_VOICE_MAP",raising=False)
    return TestClient(app)
def start(c):
    return c.post("/v1/sessions",json={"scenarioId":"office_01"}).json()
def test_disabled(c):
    r=start(c)
    assert not r["tts"] and not c.get("/health").json()["tts"]
    assert c.get(f'/v1/sessions/{r["sessionId"]}/speech/0.mp3').status_code==503
def test_speech(c,monkeypatch):
    for k,v in {"TTS_BASE_URL":"https://example.invalid/v1","TTS_MODEL":"test","TTS_VOICE":"default","TTS_VOICE_MAP":'{"boss":"boss_voice"}'}.items():monkeypatch.setenv(k,v)
    calls=[]
    def fake(payload):
        calls.append(payload);return b"ID3mock-audio"
    monkeypatch.setattr(speech,"request_audio",fake)
    r=start(c);sid=r["sessionId"];url=f"/v1/sessions/{sid}/speech"
    assert r["tts"]
    result=c.get(url+"/0.mp3")
    assert result.status_code==200 and result.content==b"ID3mock-audio"
    assert result.headers["cache-control"]=="no-store"
    assert calls[0]["input"]==r["npc"] and calls[0]["voice"]=="boss_voice"
    assert c.get(url+"/0.mp3").status_code==200 and len(calls)==1
    assert c.get(url+"/1.mp3").status_code==404
    t=c.post(f"/v1/sessions/{sid}/turns",json={"turnId":"turn-1","idempotencyKey":"x","revision":0,"text":"请明确工作安排"}).json()
    assert c.get(url+"/1.mp3").status_code==200
    assert calls[-1]["input"]==t["turn"]["npc"]
    assert len(speech.cache)==2
    c.delete(f"/v1/sessions/{sid}")
    assert c.get(url+"/0.mp3").status_code==404 and not speech.cache
def test_provider_failure(c,monkeypatch):
    for k,v in {"TTS_BASE_URL":"https://example.invalid/v1","TTS_MODEL":"test","TTS_VOICE":"default"}.items():monkeypatch.setenv(k,v)
    def fail(payload):raise RuntimeError("provider failure")
    monkeypatch.setattr(speech,"request_audio",fail)
    sid=start(c)["sessionId"]
    assert c.get(f"/v1/sessions/{sid}/speech/0.mp3").status_code==503
    assert c.post(f"/v1/sessions/{sid}/turns",json={"turnId":"turn-1","idempotencyKey":"x","revision":0,"text":"明确安排"}).status_code==200
