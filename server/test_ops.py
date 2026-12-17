from fastapi.testclient import TestClient
from app import app
def test_ops(monkeypatch):
    c=TestClient(app)
    monkeypatch.delenv("OPS_TOKEN",raising=False)
    assert c.get("/ops").status_code==404
    assert c.get("/v1/ops/inventory").status_code==404
    token="local-test-token-only-123456789"
    monkeypatch.setenv("OPS_TOKEN",token)
    monkeypatch.setenv("LLM_API_KEY","secret-not-for-response")
    assert c.get("/ops").status_code==200
    assert c.get("/v1/ops/inventory").status_code==401
    r=c.get("/v1/ops/inventory",headers={"X-Ops-Token":token})
    assert r.status_code==200
    j=r.json();assert len(j["scenarios"])==30 and len(j["npcs"])==10 and j["readOnly"]
    assert "secret-not-for-response" not in r.text and token not in r.text
    assert "sessions" not in j
