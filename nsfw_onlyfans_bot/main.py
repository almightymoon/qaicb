# nsfw_onlyfans_bot/main.py

from fastapi import FastAPI
from pydantic import BaseModel
from pathlib import Path
import json, os

from .nsfw_filter import NSFWFilter
from .router import route_message

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
TEMPLATES_DIR = APP_DIR / "message_templates"

# ---- load sensitive words + personas ----
SENSITIVE_PATH = DATA_DIR / "sensitive_words.txt"
nsfw = NSFWFilter(str(SENSITIVE_PATH))
    
def load_personas():
    personas = []
    if not TEMPLATES_DIR.exists():
        return personas
    for p in TEMPLATES_DIR.glob("*.json"):
        try:
            j = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            j = {}
        pid = j.get("id") or p.stem
        personas.append({
            "id": pid,
            "name": j.get("name", pid),
            "style": j.get("style", j.get("tone", "default")),
            "greeting": j.get("greeting"),
            "boundaries": j.get("boundaries", []),
            "triggers": j.get("triggers", []),
            "supports_nsfw": j.get("supports_nsfw", True),
            "default_nsfw": j.get("default_nsfw", False),
            "safeword": j.get("safeword"),
            "path": str(p)  
        })
    return personas

PERSONAS = load_personas()

# ---- safe default persona ----
DEFAULT_PERSONA = {
    "id": "default",
    "name": "Nova",
    "style": "friendly, concise",
    "supports_nsfw": False,
    "default_nsfw": False,
    "boundaries": [
        "Be polite",
        "Avoid illegal or harmful content",
        "If content is unsafe, steer user to safe topics"
    ]
}

# ---- api models ----
class ClassifyIn(BaseModel):
    text: str
    strict: bool = False

class ChatIn(BaseModel):
    message: str
    persona_id: str | None = None
    session_id: str | None = None
    user_id: str | None = None
    debug: bool = False
    strict: bool = False  # NEW: allow strict gating on /chat too

class ResetIn(BaseModel):
    user_id: str | None = None
    session_id: str | None = None
    all: bool = False

app = FastAPI(title="NSFW Bot (Endpoints)")

@app.get("/health")
def health():
    return {"ok": True, "personas": len(PERSONAS), "sensitive_words_loaded": nsfw.word_count()}

@app.get("/personas")
def personas():
    return {"personas": PERSONAS}

@app.post("/classify")
def classify(payload: ClassifyIn):
    result = nsfw.classify(payload.text, strict=payload.strict)
    return result

@app.post("/chat")
def chat(payload: ChatIn):
    from .memory import store
    from .clients.chat_engine_client import call_chat_engine
    from .clients.nsfw_engine_client import call_nsfw_engine

    # 1) Resolve persona + history FIRST (prevents UnboundLocalError)
    persona = next((p for p in PERSONAS if p["id"] == (payload.persona_id or "")), None)
    if not persona:
        persona = DEFAULT_PERSONA
    history = store.get_history(payload.user_id, payload.session_id, limit=6)

    # 2) Classify the message
    clf = nsfw.classify(payload.message)
    cats = clf.get("categories", {}) or {}
    soft_intimacy = bool(cats.get("mild_intimacy"))

    # 3) Hard block: any illegal/minor context is blocked outright
    if clf.get("label") == "illegal_minor_context":
        return {
            "routed": "blocked",
            "classification": clf,
            "persona": persona,
            "reply": "[blocked: illegal/minor context detected]"
        }

    # 3.5) Strict mode: if user asked for strict gating, block all NSFW
    if payload.strict and clf.get("nsfw"):
        return {
            "routed": "blocked",
            "classification": clf,
            "persona": persona,
            "reply": "[blocked: NSFW detected (strict mode)]"
        }

    # 4) Soft NSFW routing:
    #    If text is not explicitly NSFW but persona prefers NSFW (default_nsfw)
    #    OR the user hints intimacy -> send to NSFW engine (if supported)
    if (not clf.get("nsfw")) and persona.get("supports_nsfw", True):
        if persona.get("default_nsfw", False) or soft_intimacy:
            txt = call_nsfw_engine(payload.message, persona, history) or "[nsfw engine unavailable]"
            store.append(payload.user_id, payload.session_id, "user", payload.message)
            store.append(payload.user_id, payload.session_id, "assistant", txt)
            return {
                "routed": "nsfw",
                "classification": clf,
                "persona": persona,
                "reply": txt
            }

    # 5) Explicit NSFW (classifier says nsfw=True)
    if clf.get("nsfw"):
        if persona.get("supports_nsfw", True):
            txt = call_nsfw_engine(payload.message, persona, history) or "[nsfw engine unavailable]"
            store.append(payload.user_id, payload.session_id, "user", payload.message)
            store.append(payload.user_id, payload.session_id, "assistant", txt)
            return {
                "routed": "nsfw",
                "classification": clf,
                "persona": persona,
                "reply": txt
            }
        # Persona doesn’t allow NSFW → block politely
        return {
            "routed": "blocked",
            "classification": clf,
            "persona": persona,
            "reply": "[blocked: persona does not support NSFW]"
        }

    # 6) Safe → General engine (with pipeline fallback)
    txt = call_chat_engine(payload.message, persona, history)
    if not txt:
        # fallback to your local pipeline
        result = route_message(payload.message, persona=persona,
                               user_id=payload.user_id, session_id=payload.session_id,
                               debug=payload.debug)
        txt = result if isinstance(result, str) else (result.get("final", {}) or {}).get("text", "") or ""

    store.append(payload.user_id, payload.session_id, "user", payload.message)
    store.append(payload.user_id, payload.session_id, "assistant", txt)
    return {
        "routed": "general",
        "classification": clf,
        "persona": persona,
        "reply": txt
    }

@app.post("/session/reset")
def reset_session(payload: ResetIn):
    from .memory import store
    if payload.all:
        store.reset_all()
        return {"ok": True, "cleared": "all"}
    store.reset(payload.user_id, payload.session_id)
    return {"ok": True, "cleared": f"{payload.user_id or 'anon'}::{payload.session_id or 'default'}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("nsfw_onlyfans_bot.main:app", host="0.0.0.0", port=int(os.getenv("PORT", 8001)), reload=True)
