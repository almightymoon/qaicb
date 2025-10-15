# chat_engine/memory/redis_memory.py
from __future__ import annotations
import os, json
from typing import List, Dict, Optional
REDIS_URL = os.getenv("REDIS_URL")
_r = None
_buf: Dict[str, List[Dict[str,str]]] = {}

def _k(sid: str) -> str: return f"chat::{sid or 'default'}"

def _redis():
    global _r
    if _r is not None: return _r
    if not REDIS_URL:
        _r = False; return _r
    try:
        import redis  # type: ignore
        _r = redis.from_url(REDIS_URL, decode_responses=True)
    except Exception:
        _r = False
    return _r

def push(session_id: str, role: str, text: str):
    r = _redis(); k = _k(session_id)
    rec = {"role": role, "text": text}
    if r:
        r.rpush(k, json.dumps(rec)); r.ltrim(k, -50, -1)
    else:
        _buf.setdefault(k, []).append(rec); _buf[k] = _buf[k][-50:]

def get(session_id: str, limit: int = 6) -> List[Dict[str,str]]:
    r = _redis(); k = _k(session_id)
    if r:
        arr = r.lrange(k, -limit, -1) or []
        return [{"role": json.loads(x)["role"], "text": json.loads(x)["text"]} for x in arr]
    return _buf.get(k, [])[-limit:]
