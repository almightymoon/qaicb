#nsfw_onlyfans_bot/clients/chat_engine_client.py

from __future__ import annotations
import os, httpx
from typing import Optional, Dict, Any, List

CHAT_ENGINE_URL = os.getenv("CHAT_ENGINE_URL", "").rstrip("/")
TIMEOUT = float(os.getenv("CHAT_ENGINE_TIMEOUT", "6.0"))

def call_chat_engine(message: str, persona: Optional[Dict[str, Any]], history: List[Dict[str,str]]) -> Optional[str]:
    if not CHAT_ENGINE_URL:
        return "[chat engine url not set]"
    try:
        r = httpx.post(f"{CHAT_ENGINE_URL}/generate",
                       json={"message": message, "persona": persona or {}, "history": history},
                       timeout=TIMEOUT)
        if r.status_code == 200:
            j = r.json()
            return j.get("text") or "[chat engine empty text]"
        return f"[chat engine http {r.status_code}]"
    except Exception as e:
        return f"[chat engine error: {e.__class__.__name__}]"
