# tests/test_chat_engine.py
from fastapi.testclient import TestClient
import importlib

def test_chat_engine_health_and_generate():
    # Import the FastAPI app from chat_engine/main.py
    m = importlib.import_module("chat_engine.main")
    app = m.app
    client = TestClient(app)

    # health
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json().get("ok") is True

    # generate (stub-friendly)
    payload = {"message": "hi", "persona": {"name": "Lia", "supports_nsfw": True}}
    r = client.post("/generate", json=payload)
    assert r.status_code == 200
    assert "text" in r.json()
