# nsfw_onlyfans_bot/layers/layer1_reflex.py

from __future__ import annotations
import re
from typing import Dict, Any, Optional

HELLO_RE   = re.compile(r"\b(hi|hello|hey|yo|howdy)\b", re.I)
HELP_RE    = re.compile(r"\b(help|what can you do|commands?)\b", re.I)
BOUND_RE   = re.compile(r"\b(boundar(y|ies)|limits|rules)\b", re.I)
SAFEWORD_RE= re.compile(r"\b(safeword|safe word)\b", re.I)

def run(message: str, persona: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    m = message.strip()
    pstyle = (persona or {}).get("style") or "default"
    name   = (persona or {}).get("name") or "Companion"
    safew  = (persona or {}).get("safeword") or "Safe"

    if HELLO_RE.search(m):
        return {"name":"reflex:greet","score":0.72,
                "text": f"[{pstyle}] Hey, I’m {name}. How can I make your day nicer?"}

    if HELP_RE.search(m):
        return {"name":"reflex:help","score":0.70,
                "text": f"[{pstyle}] I can chat, comfort, and roleplay within clear consent. "
                        f"Ask for boundaries or say ‘safeword’ to review safety."}

    if BOUND_RE.search(m):
        b = (persona or {}).get("boundaries") or []
        btxt = "; ".join(b) if b else "Adults only (18+), consent first, no violence or coercion."
        return {"name":"reflex:boundaries","score":0.80,
                "text": f"[{pstyle}] Boundaries: {btxt}"}

    if SAFEWORD_RE.search(m):
        return {"name":"reflex:safeword","score":0.78,
                "text": f"[{pstyle}] Safeword is “{safew}”. If anything feels off, say it and we pause or stop."}

    return {"name":"reflex:none","score":0.0,"text":""}
