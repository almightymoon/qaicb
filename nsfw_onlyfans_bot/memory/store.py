# nsfw_onlyfans_bot/memory/store.py
from __future__ import annotations
from pathlib import Path
import json
from typing import List, Dict, Any

ROOT = Path(__file__).resolve().parents[1]
LOG_PATH = ROOT / "chat_logs.json"
LOG_PATH.touch(exist_ok=True)

def _load_all() -> Dict[str, Any]:
    try:
        raw = LOG_PATH.read_text(encoding="utf-8")
        return json.loads(raw) if raw.strip() else {}
    except Exception:
        return {}

def _save_all(data: Dict[str, Any]) -> None:
    LOG_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def _key(user_id: str, session_id: str) -> str:
    return f"{user_id or 'anon'}::{session_id or 'default'}"

def get_history(user_id: str | None, session_id: str | None, limit: int = 8) -> List[Dict[str, str]]:
    store = _load_all()
    k = _key(user_id or "anon", session_id or "default")
    items = store.get(k, [])
    return items[-limit:]

def append(user_id: str | None, session_id: str | None, role: str, text: str) -> None:
    store = _load_all()
    k = _key(user_id or "anon", session_id or "default")
    store.setdefault(k, []).append({"role": role, "text": text})
    # cap history
    if len(store[k]) > 32:
        store[k] = store[k][-32:]
    _save_all(store)

def reset(user_id: str | None, session_id: str | None) -> None:
    data = _load_all()
    k = _key(user_id or "anon", session_id or "default")
    if k in data:
        del data[k]
        _save_all(data)

def reset_all() -> None:
    _save_all({})