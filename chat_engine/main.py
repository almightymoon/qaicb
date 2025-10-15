from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from fastapi.responses import StreamingResponse
import os, httpx, json, time

app = FastAPI(title="ChatEngine (Dual Core)")

# ---- ENV / Config ----
TS_URL = (os.getenv("TS_URL", "") or "").rstrip("/")
TS_MODEL_GENERAL = os.getenv("TS_MODEL_GENERAL", "general-llm")
LOCAL_GEN_BACKEND = os.getenv("LOCAL_GEN_BACKEND", "stub").lower()
HF_MODEL_ID = os.getenv("HF_MODEL_ID")

CHAT_URL = (os.getenv("CHAT_ENGINE_URL") or "").rstrip("/")
TIMEOUT = 10

# ---- Models ----
class GenerateIn(BaseModel):
    message: str
    persona: Optional[Dict[str, Any]] = None
    history: Optional[List[Dict[str, str]]] = None 

# ---- Utilities ----
def _stub_reply(message: str, persona: Dict[str, Any]) -> str:
    name = persona.get("name") or persona.get("id") or "Assistant"
    style = persona.get("style", "helpful")
    return f"{name} ({style}): here's a thoughtful reply to '{message}'. (stub)"

async def _ts_generate(prompt: str, history: List[Dict[str, str]]) -> str:
    """
    Example non-stream call to TorchServe-like endpoint.
    Adapt path/body to your TorchServe handler contract.
    """
    if not TS_URL:
        raise RuntimeError("TS_URL not set")
    payload = {
        "prompt": prompt,
        "history": history[-6:],
        "max_new_tokens": 160,
        "temperature": 0.8,
        "model": TS_MODEL_GENERAL,
    }
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(f"{TS_URL}/generate", json=payload)
        if r.status_code != 200:
            raise RuntimeError(f"TorchServe error: {r.status_code} {r.text[:200]}")
        data = r.json()
        return data.get("text") or ""

# ---- Routes ----
@app.get("/health")
def health():
    return {
        "ok": True,
        "backend": LOCAL_GEN_BACKEND,
        "hf_model": HF_MODEL_ID,
        "ts_url_set": bool(TS_URL),
        "model_general": TS_MODEL_GENERAL,
    }

@app.post("/generate")
async def generate(data: GenerateIn):
    persona = data.persona or {}
    history = data.history or []

    # 1) Stub fallback 
    if LOCAL_GEN_BACKEND == "stub" and not TS_URL:
        return {"text": _stub_reply(data.message, persona)}

    # 2) TorchServe path 
    if TS_URL:
        try:
            text = await _ts_generate(data.message, history)
            return {"text": text or _stub_reply(data.message, persona)}
        except Exception as e:
            # fallback to stub so demos/tests never fail
            return {"text": _stub_reply(data.message, persona) + f" [fallback due to: {e}]"}

    return {"text": _stub_reply(data.message, persona)}

@app.post("/generate_nsfw")
async def generate_nsfw(data: GenerateIn):
    persona = data.persona or {}
    if not persona.get("supports_nsfw", True):
        raise HTTPException(400, "Persona does not support NSFW")

    history = data.history or []

    if LOCAL_GEN_BACKEND == "stub" and not TS_URL:
        return {"text": _stub_reply(data.message, persona)}

    if TS_URL:
        try:
            text = await _ts_generate(data.message, history)
            return {"text": text or _stub_reply(data.message, persona)}
        except Exception as e:
            return {"text": _stub_reply(data.message, persona) + f" [fallback due to: {e}]"}
    return {"text": _stub_reply(data.message, persona)}

@app.post("/generate_stream")
async def generate_stream(req: Request):
    if not TS_URL:
        raise HTTPException(500, "TS_URL not set for streaming")

    body = await req.json()
    message = body.get("message", "")
    history = (body.get("history") or [])[-6:]

    payload = {
        "prompt": message,
        "system": "You are a helpful assistant.",
        "history": history,
        "max_new_tokens": 160,
        "temperature": 0.8,
        "model": TS_MODEL_GENERAL,
    }

    async def _iter():
        try:
            async with httpx.AsyncClient(timeout=None) as client:
                async with client.stream("POST", f"{TS_URL}/generate_stream", json=payload) as r:
                    if r.status_code == 200:
                        async for chunk in r.aiter_text():
                            if chunk:
                                # stream raw text; frontend can parse tokens/lines
                                yield chunk
                    else:
                        yield json.dumps({"error": f"TS status {r.status_code}"})
        except Exception as e:
            yield json.dumps({"error": str(e)})

    return StreamingResponse(_iter(), media_type="text/event-stream")

def call_chat_engine(message, persona, history):
    if not CHAT_URL:
        return ""
    payload = {"message": message, "persona": persona, "history": history}
    for attempt in range(1, 4):  # 3 attempts
        try:
            with httpx.Client(timeout=TIMEOUT) as c:
                r = c.post(f"{CHAT_URL}/generate", json=payload)
                if r.status_code == 200:
                    return (r.json() or {}).get("text", "")
        except Exception:
            if attempt == 3:
                break
            time.sleep(1.5 * attempt)  # backoff
    return ""