#chat_engine/generator.py
from __future__ import annotations
import os, json
from typing import Dict, Any, List, Optional
import httpx

BACKEND = os.getenv("LOCAL_GEN_BACKEND", "stub").lower()
HF_ID   = os.getenv("HF_MODEL_ID", "TinyLlama/TinyLlama-1.1B-Chat-v1.0")
HF_DEV  = os.getenv("HF_DEVICE", "auto")
HF_MAX  = int(os.getenv("HF_MAX_NEW_TOKENS", "160"))
HF_TEMP = float(os.getenv("HF_TEMP", "0.8"))

# NEW: TorchServe / torchreq settings
TS_URL  = os.getenv("TS_URL", "").rstrip("/")
TS_MODEL_GENERAL = os.getenv("TS_MODEL_GENERAL", "general-llm")

def _system_prompt(persona: Dict[str,Any], mode: str) -> str:
    name  = persona.get("name","Companion")
    style = persona.get("style","default")
    sp    = persona.get("system_prompt") or ""
    bounds = persona.get("boundaries") or []
    btxt = "; ".join(bounds) if bounds else "Adults only; consent; no violence or coercion."
    extra = ("Keep it SFW."
             if mode=="general"
             else "Intimacy allowed but strictly consensual and legal (adults 18+).")
    return (f"You are {name} (style={style}).\n"
            f"Persona behavior:\n{sp}\n\n"
            f"Safety/Boundaries: {btxt}\n{extra}\n"
            f"Be concise, natural, and helpful.")

# ---------------- STUB backend ----------------
def _stub(history: List[Dict[str,str]], message: str, persona: Dict[str,Any], mode: str) -> str:
    name  = persona.get("name","Companion")
    style = persona.get("style","default")
    mlow  = (message or "").strip().lower()
    last_user = next((t.get("text","").strip() for t in reversed(history) if t.get("role")=="user"), None)
    hint = f" (noted earlier: “{last_user[:60]}”)" if last_user else ""
    if "compliment" in mlow:
        return f"[{style}] {name}: Your curiosity stands out—most people skim; you *notice*. That’s rare and genuinely attractive."
    if "advice" in mlow or "help" in mlow:
        return f"[{style}] {name}: Let’s start simple—tell me the goal and I’ll map the quickest step."
    if mode == "nsfw" and any(k in mlow for k in ("intimate", "gentle", "sensual", "soft")):
        return f"[{style}] {name}: I’ll keep the pace slow and respectful—consent first, always.{hint}"
    return f"[{style}] {name}: Sure—{message.strip()}.{hint}"

# ---------------- HF backend (optional) ----------------
_PIPE = None
def _lazy_pipe():
    global _PIPE
    if _PIPE is not None:
        return _PIPE
    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
        tok = AutoTokenizer.from_pretrained(HF_ID, trust_remote_code=True)
        model = AutoModelForCausalLM.from_pretrained(
            HF_ID, trust_remote_code=True, device_map=HF_DEV, torch_dtype="auto"
        )
        _PIPE = pipeline("text-generation", model=model, tokenizer=tok,
                         max_new_tokens=HF_MAX, temperature=HF_TEMP, do_sample=True)
        return _PIPE
    except Exception:
        _PIPE = False
        return _PIPE

def _hf(history: List[Dict[str,str]], message: str, persona: Dict[str,Any], mode: str) -> Optional[str]:
    pipe = _lazy_pipe()
    if not pipe:
        return None
    system = _system_prompt(persona, mode)
    chat = [{"role":"system","content":system}]
    for t in history[-6:]:
        r, c = t.get("role"), t.get("text","")
        if r in ("user","assistant"):
            chat.append({"role":r,"content":c})
    chat.append({"role":"user","content":message})
    try:
        tok = pipe.tokenizer
        prompt = tok.apply_chat_template(chat, tokenize=False, add_generation_prompt=True)
    except Exception:
        def seg(r,c): return f"<|{r}|> {c}\n"
        prompt = seg("system", system) + "".join(
            seg(t["role"], t["content"]) for t in chat if "role" in t and "content" in t
        ) + "<|assistant|> "
    out = pipe(prompt)[0]["generated_text"]
    if isinstance(out, str) and out.startswith(prompt):
        out = out[len(prompt):]
    return out.strip() if isinstance(out, str) else None

def _ts(history: List[Dict[str,str]], message: str, persona: Dict[str,Any], mode: str) -> Optional[str]:
    if not TS_URL:
        return None
    model = TS_MODEL_GENERAL
    payload = {
        "prompt": message,
        "system": _system_prompt(persona, mode),
        "history": [t for t in history if t.get("role") in ("user","assistant")][-6:],
        "max_new_tokens": HF_MAX,
        "temperature": HF_TEMP
    }

    # Debug log for payload
    print(f"Sending request to TorchServe at {TS_URL}/predictions/{model} with payload: {json.dumps(payload)}")

    try:
        # 1) Try TorchServe style: /predictions/{model}
        url = f"{TS_URL}/predictions/{model}"
        r = httpx.post(url, json=payload, timeout=20.0)

        # Log the response status and content
        print(f"Received response status code: {r.status_code}")
        print(f"Response text: {r.text}")

        if r.status_code == 200:
            j = r.json() if r.headers.get("content-type", "").startswith("application/json") else {"text": r.text}
            return (j.get("text") or j.get("output") or r.text).strip()
        
        # 2) Try proxy style: /generate
        url = f"{TS_URL}/generate"
        r = httpx.post(url, json={"model": model, **payload}, timeout=20.0)

        # Log the response status and content
        print(f"Received response status code (proxy): {r.status_code}")
        print(f"Response text (proxy): {r.text}")

        if r.status_code == 200:
            j = r.json()
            return (j.get("text") or j.get("output") or "").strip()

    except httpx.RequestError as e:
        print(f"Error making request to TorchServe: {e}")
        return None

    except Exception as e:
        print(f"General error occurred: {e}")
        return None

    return None

# ---------------- public ----------------
def generate_text(message: str, persona: Dict[str,Any], history: List[Dict[str,str]], mode: str="general") -> str:
    backend = os.getenv("LOCAL_GEN_BACKEND","stub").lower()
    if backend == "hf":
        t = _hf(history, message, persona, mode)
        if t: return t
    elif backend == "ts":
        t = _ts(history, message, persona, mode)
        if t: return t
    return _stub(history, message, persona, mode)
