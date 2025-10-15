# nsfw_onlyfans_bot/router.py
from __future__ import annotations
import json
from pathlib import Path
from typing import Optional, Dict, Any
from .layers.pipeline import LayerPipeline

PIPE = LayerPipeline()

def _load_persona_prompt(persona: Optional[Dict[str, Any]]) -> str:
    if not persona or not persona.get("path"): return ""
    try:
        data = json.loads(Path(persona["path"]).read_text(encoding="utf-8"))
        return str(data.get("system_prompt",""))
    except Exception:
        return ""

def route_message(message: str, persona: Optional[Dict[str, Any]] = None,
                  user_id: str|None=None, session_id: str|None=None, debug: bool=False) -> str | Dict[str,Any]:
    # Use the pipeline (returns dict when debug=True)
    out = PIPE.generate(message, persona, user_id, session_id, debug=debug)
    return out if debug else out["text"]
