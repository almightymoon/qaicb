# nsfw_onlyfans_bot/fallback.py
from __future__ import annotations
from typing import Dict, Any, List

def fallback_generate(message: str, persona: Dict[str, Any] | None, history: List[Dict[str,str]]):
    style = (persona or {}).get("style", "default")
    name  = (persona or {}).get("name", "Companion")
    msg   = (message or "").strip()
    if not msg:
        return f"[{style}] {name}: Say that again?"
    if "compliment" in msg.lower():
        return f"[{style}] {name}: Your curiosity stands out—you actually notice details. I like that."
    return f"[{style}] {name}: Noted — {msg}"
