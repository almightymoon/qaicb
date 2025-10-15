#nsfw_onlyfans_bot/media/api.py

"""
Small FastAPI app exposing /phash/add and /phash/match.
Stores hashes in nsfw_onlyfans_bot/media/db.json.
Run: uvicorn nsfw_onlyfans_bot.media.api:app --port 9100
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from .phash import compute_phash_bytes, hamming

DB = Path("nsfw_onlyfans_bot/media/db.json")
app = FastAPI(title="Media Hash API")

def _load_db():
    if DB.exists():
        return json.loads(DB.read_text(encoding="utf-8"))
    return {}

def _save_db(d):
    DB.parent.mkdir(parents=True, exist_ok=True)
    DB.write_text(json.dumps(d, indent=2), encoding="utf-8")

@app.post("/phash/add")
async def add_phash(image: UploadFile = File(...), key: str = Form(...)):
    data = await image.read()
    h = compute_phash_bytes(data)
    if not h:
        raise HTTPException(500, "pHash deps missing (install pillow, imagehash)")
    db = _load_db()
    db[key] = h
    _save_db(db)
    return {"ok": True, "key": key, "hash": h}

@app.post("/phash/match")
async def match_phash(image: UploadFile = File(...), threshold: int = Form(10)):
    data = await image.read()
    h = compute_phash_bytes(data)
    if not h:
        raise HTTPException(500, "pHash deps missing (install pillow, imagehash)")
    db = _load_db()
    hits = []
    for k, v in db.items():
        d = hamming(h, v)
        if d <= threshold:
            hits.append({"key": k, "distance": d})
    hits.sort(key=lambda x: x["distance"])
    return {"hash": h, "matches": hits, "threshold": threshold}
