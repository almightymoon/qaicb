# nsfw_onlyfans_bot/deepseek_local.py
"""
Local generator with 2 backends:
- STUB  (default): persona-styled template, no ML needed.
- HF    (optional): load a Hugging Face chat model (inference only).

Pick backend via env:
  LOCAL_GEN_BACKEND=stub|hf
If HF:
  HF_MODEL_ID=TinyLlama/TinyLlama-1.1B-Chat-v1.0   (default, CPU-friendly)
  HF_DEVICE=auto|cuda|cpu                          (default: auto)
  HF_MAX_NEW_TOKENS=160
  HF_TEMP=0.8
"""

from __future__ import annotations
import os
from typing import Dict, Any, List, Optional
import httpx

_BACKEND = os.getenv("LOCAL_GEN_BACKEND", "stub").lower()
_HF_ID   = os.getenv("HF_MODEL_ID", "TinyLlama/TinyLlama-1.1B-Chat-v1.0")
_HF_DEV  = os.getenv("HF_DEVICE", "auto")
_HF_MAX  = int(os.getenv("HF_MAX_NEW_TOKENS", "160"))
_HF_TEMP = float(os.getenv("HF_TEMP", "0.8"))

# NEW: TorchServe / torchreq
_TS_URL  = os.getenv("TS_URL", "").rstrip("/")
_TS_MODEL_NSFW = os.getenv("TS_MODEL_NSFW", "nsfw-llm")

# --------- helpers ---------
def _clean(text: str) -> str:
    t = (text or "").strip()
    for tok in ["<|assistant|>", "<|user|>", "<|system|>"]:
        t = t.replace(tok, "")
    return " ".join(t.split())

def _make_system_prompt(persona: Dict[str, Any]) -> str:
    style = persona.get("style", "default")
    name  = persona.get("name", "Companion")
    sp    = persona.get("system_prompt") or ""
    bounds = persona.get("boundaries") or []
    btxt = "; ".join(bounds) if bounds else "Adults only; consent; no violence or coercion."
    return (
        f"You are {name}, style={style}. "
        f"Personality & behavior:\n{sp}\n\n"
        f"Safety & boundaries (must follow): {btxt}\n"
        f"Keep responses concise and conversational."
    )

def _format_history(history: List[Dict[str,str]]) -> List[Dict[str,str]]:
    # Ensure roles are 'user' or 'assistant'
    out = []
    for t in history:
        r = t.get("role")
        if r in ("user", "assistant"):
            out.append({"role": r, "content": t.get("text","")})
    return out[-6:]  # last few turns

# --------- STUB backend ---------
def _generate_stub(message: str, persona: dict, history: list) -> str:
    style = persona.get("style", "default")
    name  = persona.get("name", "Companion")
    mlow  = (message or "").strip().lower()

    # simple intent hooks
    if "compliment" in mlow:
        return f"[{style}] {name}: Your curiosity stands out—most people skim, you *notice*. That’s rare and genuinely attractive."

    if "advice" in mlow or "help" in mlow:
        return f"[{style}] {name}: Let’s break it down into one easy step first—tell me the goal, I’ll map the quickest path."

    if "intimate" in mlow or "gentle" in mlow:
        return f"[{style}] {name}: I’ll keep the tone soft and caring—slow, consensual, and respectful of boundaries."

    # fallback
    return f"[{style}] {name}: Got it—{message.strip()}"

# --------- HF backend (optional) ---------
_HF_PIPE = None
def _lazy_hf():
    global _HF_PIPE
    if _HF_PIPE is not None:
        return _HF_PIPE
    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
        tok = AutoTokenizer.from_pretrained(_HF_ID, trust_remote_code=True)
        model = AutoModelForCausalLM.from_pretrained(
            _HF_ID,
            trust_remote_code=True,
            device_map=_HF_DEV,           # "auto" picks GPU if available
            torch_dtype="auto"
        )
        _HF_PIPE = pipeline(
            "text-generation",
            model=model,
            tokenizer=tok,
            max_new_tokens=_HF_MAX,
            temperature=_HF_TEMP,
            do_sample=True
        )
        return _HF_PIPE
    except Exception as e:
        # if HF fails (no pkg, no model, etc.), fall back to stub
        _HF_PIPE = False
        return _HF_PIPE

def _generate_hf(message: str, persona: Dict[str, Any], history: List[Dict[str,str]]) -> Optional[str]:
    pipe = _lazy_hf()
    if not pipe:
        return None

    system = _make_system_prompt(persona)
    chat = [{"role":"system","content":system}] + _format_history(history) + [{"role":"user","content":message}]
    # Try chat template if available, else simple concat
    try:
        # newer transformers can apply chat template
        tok = pipe.tokenizer
        prompt = tok.apply_chat_template(chat, tokenize=False, add_generation_prompt=True)
    except Exception:
        # simple fallback format
        def seg(r,c): return f"<|{r}|> {c}\n"
        prompt = seg("system", system)
        for t in _format_history(history):
            prompt += seg(t["role"], t["content"])
        prompt += seg("user", message) + "<|assistant|> "

    out = pipe(prompt)[0]["generated_text"]
    if isinstance(out, str):
        # if full prompt+gen returned, slice the new part
        if out.startswith(prompt):
            out = out[len(prompt):]
        return _clean(out)
    return None

# --------- Public API ---------
def generate(message: str, persona: Dict[str, Any], history: List[Dict[str,str]]) -> str:
    """
    Called by layer2. Always returns a string.
    """
    if _BACKEND == "hf":
        text = _generate_hf(message, persona, history)
        if text:
            return text
    # default / fallback
    return _generate_stub(message, persona, history)


# --------- TS backend (NEW) ---------
def _generate_ts(message: str, persona: Dict[str, Any], history: List[Dict[str,str]]) -> Optional[str]:
    if not _TS_URL:
        return None
    payload = {
        "prompt": message,
        "system": _make_system_prompt(persona),
        "history": _format_history(history),
        "max_new_tokens": _HF_MAX,
        "temperature": _HF_TEMP
    }
    try:
        # 1) TorchServe style
        url = f"{_TS_URL}/predictions/{_TS_MODEL_NSFW}"
        r = httpx.post(url, json=payload, timeout=20.0)
        if r.status_code == 200:
            j = r.json() if r.headers.get("content-type","").startswith("application/json") else {"text": r.text}
            return _clean(j.get("text") or j.get("output") or r.text)
        # 2) Proxy style
        url = f"{_TS_URL}/generate"
        r = httpx.post(url, json={"model": _TS_MODEL_NSFW, **payload}, timeout=20.0)
        if r.status_code == 200:
            j = r.json()
            return _clean(j.get("text") or j.get("output") or "")
    except Exception:
        pass
    return None