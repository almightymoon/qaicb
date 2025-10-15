#nsfw_onlyfans_bot/layers/layer2_contextual.py

from __future__ import annotations
from typing import Dict, Any, Optional, List
from importlib import import_module
from ..memory import store
from ..clients.chat_engine_client import call_chat_engine

def _history_list(user_id: str|None, session_id: str|None) -> List[Dict[str,str]]:
    return store.get_history(user_id, session_id, limit=6)

def _call_local_model(message: str, persona: Optional[Dict[str, Any]], hist: List[Dict[str,str]]) -> Optional[str]:
    """
    If nsfw_onlyfans_bot.deepseek_local has a function:
        generate(message: str, persona: dict, history: list[dict]) -> str
    we'll use it. Otherwise return None.
    """
    try:
        mod = import_module("nsfw_onlyfans_bot.deepseek_local")
        if hasattr(mod, "generate"):
            return mod.generate(message, persona or {}, hist)  
    except Exception:
        pass
    return None

def run(message: str, persona: Optional[Dict[str, Any]], user_id: str|None, session_id: str|None) -> Dict[str, Any]:
    style  = (persona or {}).get("style") or "default"
    name   = (persona or {}).get("name")  or "Companion"
    greet  = (persona or {}).get("greeting") or ""

    hist = _history_list(user_id, session_id)

    # 1) Local model hook (preferred if available)
    text = _call_local_model(message, persona, hist)
    if text:
        return {"name": "contextual", "score": 0.87, "text": text}

    # 2) HTTP chat engine hook (set CHAT_ENGINE_URL to enable)
    text = call_chat_engine(message, persona, hist)
    if text:
        return {"name": "contextual", "score": 0.85, "text": text}

    # 3) Fallback (short, persona-styled)
    last_user = next((t["text"].strip() for t in reversed(hist) if t.get("role") == "user"), None)
    body = message.strip()
    pre  = f"{greet} " if not hist and greet else ""
    ctx  = f" (earlier you said: “{last_user[:80]}”)" if last_user else ""
    text = f"[{style}] {pre}{body}{ctx} — {name}"
    return {"name":"contextual","score":0.74,"text":text}
