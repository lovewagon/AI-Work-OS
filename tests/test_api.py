from fastapi.testclient import TestClient
from skydive.api import app
from skydive.config import settings

client = TestClient(app)

def test_vision_requires_local_enablement(monkeypatch):
    monkeypatch.setattr(settings, "vision_enabled", False)
    response = client.post("/vision/plan", json={
        "goal": "Open a browser tab",
        "external_upload_consent": True
    })
    assert response.status_code == 503

def test_vision_requires_explicit_upload_consent(monkeypatch):
    monkeypatch.setattr(settings, "vision_enabled", True)
    response = client.post("/vision/plan", json={
        "goal": "Open a browser tab",
        "external_upload_consent": False
    })
    assert response.status_code == 403

def test_manual_action_rejects_unsupported_operation():
    response = client.post("/actions/request", json={
        "kind": "delete",
        "text": "C:/important.txt"
    })
    assert response.status_code == 400
