import pytest
from fastapi.testclient import TestClient
import app as service
import director

@pytest.fixture
def c(monkeypatch):
    director.drafts.clear();service.sessions.clear()
    monkeypatch.delenv("LLM_BASE_URL",raising=False)
    return TestClient(service.app)

def req(**kw):
    return dict(scene="office",npcId="boss",incident="临时增加任务，原任务还没完成",opening="这件事今天也要做完",goal="确认任务优先级",temperament="calm",difficulty=3,useAI=False)|kw

def test_manual_roundtrip(c):
    sc=c.post("/v1/scenarios/draft",json=req()).json()["scenario"]
    assert sc["facts"]==[req()["incident"]] and sc["opening"]==req()["opening"]
    assert sc["custom"] and sc["source"]=="manual" and sc["maxTurns"]==3
    s=c.post("/v1/sessions",json={"scenarioId":sc["id"]}).json()
    assert s["npc"]==sc["opening"]
    r=c.post(f'/v1/sessions/{s["sessionId"]}/turns',json={"turnId":"turn-1","idempotencyKey":"1","revision":0,"text":"请明确优先级"})
    assert r.status_code==200 and '具体说说' in r.json()['turn']['npc']
    assert c.post(f'/v1/scenarios/{sc["id"]}/discard').status_code==200
    assert c.post("/v1/sessions",json={"scenarioId":sc["id"]}).status_code==404
    assert c.get(f'/v1/sessions/{s["sessionId"]}/review').status_code==404
    assert c.post("/v1/scenarios/office_01/discard").status_code==422

@pytest.mark.parametrize("change",[{"npcId":"host"},{"incident":" "},{"incident":"联系13812345678"},{"opening":"a@example.com"},{"difficulty":6}])
def test_reject(c,change):
    assert c.post("/v1/scenarios/draft",json=req(**change)).status_code==422

def test_ai(c,monkeypatch):
    assert c.post("/v1/scenarios/draft",json=req(useAI=True)).status_code==503
    monkeypatch.setenv("LLM_BASE_URL","https://example.invalid")
    monkeypatch.setattr(service,"model_json",lambda prompt,payload:{"title":"任务边界","skillHint":"协商安排","opening":"伪造事实","goals":[]})
    sc=c.post("/v1/scenarios/draft",json=req(useAI=True)).json()["scenario"]
    assert sc["source"]=="ai-assisted" and sc["title"]=="任务边界"
    assert sc["opening"]==req()["opening"] and sc["goals"][0]["description"]==req()["goal"]
    monkeypatch.setattr(service,"model_json",lambda *args:{"title":" ","skillHint":"x"})
    assert c.post("/v1/scenarios/draft",json=req(useAI=True)).status_code==503

def test_expiry(c,monkeypatch):
    monkeypatch.setattr(director.time,"monotonic",lambda:100)
    sc=c.post("/v1/scenarios/draft",json=req()).json()["scenario"]
    monkeypatch.setattr(director.time,"monotonic",lambda:100+director.TTL+1)
    assert c.post("/v1/sessions",json={"scenarioId":sc["id"]}).status_code==404
