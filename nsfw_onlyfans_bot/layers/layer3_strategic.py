#nsfw_onlyfans_bot/layers/layer3_strategic.py

from __future__ import annotations
from typing import Dict, Any, List

DEFAULT_WEIGHTS = {"reflex": 0.35, "contextual": 0.65}
PRIORITY_REFLEX = {"reflex:help", "reflex:boundaries", "reflex:safeword"}

def combine(cands: List[Dict[str, Any]], weights: Dict[str,float] | None = None) -> Dict[str, Any]:
    # hard preference for safety/help intents
    for c in cands:
        if c["name"] in PRIORITY_REFLEX and c.get("score", 0) >= 0.6 and c.get("text"):
            return {"name": "strategic", "text": c["text"].strip(), "picked": c["name"]}

    w = weights or DEFAULT_WEIGHTS
    def wscore(c: Dict[str, Any]) -> float:
        if c["name"].startswith("reflex"):
            return w.get("reflex", 0.35) * c.get("score", 0.0)
        return w.get("contextual", 0.65) * c.get("score", 0.0)

    best = max(cands, key=wscore)
    return {"name": "strategic", "text": best["text"].strip(), "picked": best["name"]}
