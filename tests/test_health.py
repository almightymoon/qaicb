# tests/test_health.py

from fastapi.testclient import TestClient
from nsfw_onlyfans_bot.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["ok"] == True
