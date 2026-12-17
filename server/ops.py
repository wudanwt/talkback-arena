"""Read-only development inventory; no player records, secrets, or write operations."""
import os,secrets
from fastapi import HTTPException
def authorize(token):
    configured=os.getenv("OPS_TOKEN","")
    if len(configured)<24:raise HTTPException(404,"operations disabled")
    if not isinstance(token,str) or not secrets.compare_digest(token,configured):raise HTTPException(401,"unauthorized")
def inventory(scenarios,npcs,tts):
    return {"scenarios":[{"id":s["id"],"title":s["title"],"scene":s["scene"],"npcId":s["npcId"],"difficulty":s["difficulty"]} for s in scenarios.values()],"npcs":[{"id":n["id"],"name":n["name"],"region":n["region"],"tactic":n["tactic"]} for n in npcs.values()],"providers":{"llm":bool(os.getenv("LLM_BASE_URL") and os.getenv("LLM_MODEL")),"asr":bool(os.getenv("ASR_BASE_URL")),"tts":tts},"readOnly":True,"productionReady":False}
