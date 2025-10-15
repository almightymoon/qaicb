# nsfw_onlyfans_bot/memory/redis_store.py

from __future__ import annotations
import os, json, time
from typing import List, Dict, Optional

REDIS_URL = os.getenv("REDIS_URL")
_r = None
_mem: Dict[str, List[Dict[str,str]]] = {}

def _key(user_id: Optional[str], session_id: Optional[str]) -> str:
    return f"{user_id or 'anon'}::{session_id or 'default'}"

def _redis():
    global _r
    if _r is not None: return _r
    if not REDIS_URL:
        _r = False
        return _r
    try:
        import redis  # type: ignore
        _r = redis.from_url(REDIS_URL, decode_responses=True)
    except Exception:
        _r = False
    return _r

def append(user_id: Optional[str], session_id: Optional[str], role: str, text: str):
    rec = {"role": role, "text": text, "ts": int(time.time())}
    k = _key(user_id, session_id)
    r = _redis()
    if r:
        pipe = r.pipeline()
        pipe.rpush(k, json.dumps(rec))
        pipe.ltrim(k, -100, -1)  # keep last 100
        pipe.execute()
        return
    _mem.setdefault(k, []).append(rec)
    _mem[k] = _mem[k][-100:]

def get_history(user_id: Optional[str], session_id: Optional[str], limit: int = 6) -> List[Dict[str,str]]:
    k = _key(user_id, session_id)
    r = _redis()
    if r:
        data = r.lrange(k, max(-limit, -100), -1)
        return [{"role": json.loads(x)["role"], "text": json.loads(x)["text"]} for x in data] if data else []
    arr = _mem.get(k, [])
    return [{"role": t["role"], "text": t["text"]} for t in arr[-limit:]]

def reset(user_id: Optional[str], session_id: Optional[str]):
    k = _key(user_id, session_id)
    r = _redis()
    if r:
        r.delete(k)
    else:
        _mem.pop(k, None)

def reset_all():
    r = _redis()
    if r:
        for k in r.scan_iter("*::*"):
            r.delete(k)
    else:
        _mem.clear()
