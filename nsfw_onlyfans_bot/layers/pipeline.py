#nsfw_onlyfans_bot/layers/pipeline.py

from __future__ import annotations
from typing import Dict, Any, Optional
import re
from .layer1_reflex import run as reflex_run
from .layer2_contextual import run as contextual_run
from .layer3_strategic import combine
from ..memory import store

_CLEAN_TAIL = re.compile(r"\s+—\s+[A-Za-z]+$")

def _clean_for_memory(text: str) -> str:
    t = text.replace("(Recent context)", "")
    t = re.sub(r"\(earlier you said:[^)]+\)", "", t)
    t = _CLEAN_TAIL.sub("", t)
    return " ".join(t.split()).strip()

class LayerPipeline:
    def generate(self, message: str, persona: Optional[Dict[str,Any]],
                 user_id: str|None, session_id: str|None, debug: bool=False) -> Dict[str, Any]:
        # L1 & L2
        l1 = reflex_run(message, persona)
        l2 = contextual_run(message, persona, user_id, session_id)
        final = combine([l1, l2], None)

        # memory: keep it compact to avoid recursion
        store.append(user_id, session_id, "user", message)
        store.append(user_id, session_id, "assistant", _clean_for_memory(final["text"]))

        if debug:
            return {"final": final, "l1_reflex": l1, "l2_contextual": l2}
        return final
