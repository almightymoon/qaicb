#nsfw_onlyfans_bot/clients/nsfw_engine_client.py

from __future__ import annotations
import os, httpx
from typing import Optional, Dict, Any, List

NSFW_ENGINE_URL = os.getenv("NSFW_ENGINE_URL", "").rstrip("/")
TIMEOUT = float(os.getenv("NSFW_ENGINE_TIMEOUT", "6.0"))

def call_nsfw_engine(message: str, persona: Dict[str, Any], history: List[Dict[str,str]]) -> Optional[str]:
    if not NSFW_ENGINE_URL:
        return "[nsfw engine url not set]"
    try:
        r = httpx.post(f"{NSFW_ENGINE_URL}/generate_nsfw",
                       json={"message": message, "persona": persona, "history": history},
                       timeout=TIMEOUT)
        if r.status_code == 200:
            j = r.json()
            return j.get("text") or "[nsfw engine empty text]"
        return f"[nsfw engine http {r.status_code}]"
    except Exception as e:
        return f"[nsfw engine error: {e.__class__.__name__}]"
