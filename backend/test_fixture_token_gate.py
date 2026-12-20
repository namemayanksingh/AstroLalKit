import hashlib
import time
import app as backend

def issue(client):
    return client.post("/api/test-fixture/token").get_json()["token"]

def test_fixture_gate_accepts_local_issued_token(monkeypatch):
    monkeypatch.setattr(backend, "TEST_MODE", True)
    client=backend.app.test_client()
    token=issue(client)
    r=client.post("/api/test-fixture/session",json={"token":token})
    assert r.status_code==200 and r.get_json()["ok"]
    assert client.get_cookie("session") is not None

def test_fixture_gate_rejects_missing_and_bad_token(monkeypatch):
    monkeypatch.setattr(backend, "TEST_MODE", True)
    c=backend.app.test_client()
    assert c.post("/api/test-fixture/session",json={}).status_code==403
    assert c.post("/api/test-fixture/session",json={"token":"not-a-token"}).status_code==403

def test_fixture_gate_rejects_replay(monkeypatch):
    monkeypatch.setattr(backend, "TEST_MODE", True)
    c=backend.app.test_client();token=issue(c)
    assert c.post("/api/test-fixture/session",json={"token":token}).status_code==200
    assert c.post("/api/test-fixture/session",json={"token":token}).status_code==403

def test_fixture_gate_rejects_expired(monkeypatch):
    monkeypatch.setattr(backend, "TEST_MODE", True)
    c=backend.app.test_client();token=issue(c)
    digest=hashlib.sha256(token.encode()).hexdigest()
    backend.FIXTURE_TOKENS[digest]["expires"]=time.time()-1
    assert c.post("/api/test-fixture/session",json={"token":token}).status_code==403

def test_fixture_gate_test_mode_only(monkeypatch):
    monkeypatch.setattr(backend, "TEST_MODE", False)
    c=backend.app.test_client()
    assert c.post("/api/test-fixture/token").status_code==403
    assert c.post("/api/test-fixture/session",json={"token":"x"}).status_code==403
