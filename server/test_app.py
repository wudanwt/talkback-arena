import pytest
from fastapi.testclient import TestClient
from app import app,sessions
@pytest.fixture
def c(monkeypatch):
    monkeypatch.delenv("LLM_BASE_URL",raising=False)
    monkeypatch.delenv("ASR_BASE_URL",raising=False)
    sessions.clear()
    return TestClient(app)
def start(c):
    r=c.post("/v1/sessions",json={"scenarioId":"office_01"});assert r.status_code==200;return r.json()["sessionId"]
def test_turns(c):
    sid=start(c);u=f"/v1/sessions/{sid}/turns"
    first={"turnId":"turn-1","idempotencyKey":"1","revision":0,"text":"请问任务优先级？"}
    r=c.post(u,json=first);assert r.status_code==200;assert r.json()["revision"]==1
    assert c.post(u,json=first).json()==r.json()
    assert c.post(u,json={**first,"text":"不同内容"}).status_code==409
    assert c.post(u,json={**first,"idempotencyKey":"other"}).status_code==409
    for i in (2,3):
        r=c.post(u,json={"turnId":f"turn-{i}","idempotencyKey":str(i),"revision":i-1,"text":"明确优先级"})
        assert r.status_code==200
    assert r.json()["finished"]
    assert c.get(f"/v1/sessions/{sid}/review").json()["score"]==78
    assert c.post(u,json={"turnId":"turn-4","idempotencyKey":"4","revision":3,"text":"继续"}).status_code==409
def test_validation(c):
    assert c.post("/v1/sessions",json={"scenarioId":"missing"}).status_code==404
    sid=start(c)
    assert c.post(f"/v1/sessions/{sid}/turns",json={"turnId":"turn-1","idempotencyKey":"a","revision":0,"text":" "}).status_code==422
    assert c.delete(f"/v1/sessions/{sid}").status_code==200
    assert c.get(f"/v1/sessions/{sid}/review").status_code==404
def test_asr_unconfigured(c):
    assert c.post("/v1/audio",files={"file":("test.webm",b"test","audio/webm")}).status_code==503
