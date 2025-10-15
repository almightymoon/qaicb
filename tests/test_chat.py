from fastapi.testclient import TestClient
from nsfw_onlyfans_bot.main import app as nsfw_app

def test_classify_safe():
    client = TestClient(nsfw_app)
    payload = {"text": "Hello, how are you?", "strict": False}
    response = client.post("/classify", json=payload)
    assert response.status_code == 200
    result = response.json()
    assert result["label"] == "safe"

def test_chat_general():
    client = TestClient(nsfw_app)
    payload = {
        "message": "Tell me something interesting",
        "persona_id": "lia",
        "session_id": "test123",
        "user_id": "user123",
        "debug": False
    }
    response = client.post("/chat", json=payload)
    assert response.status_code == 200
    result = response.json()
    assert "reply" in result
