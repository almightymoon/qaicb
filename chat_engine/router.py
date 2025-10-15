# chat_engine/router.py
from __future__ import annotations
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from .generator import generate_text

router = APIRouter()

class GenerateIn(BaseModel):
    message: str
    persona: Optional[Dict[str, Any]] = None
    history: Optional[List[Dict[str, str]]] = None

@router.post("/generate")
def generate(data: GenerateIn):
    txt = generate_text(data.message, data.persona or {}, data.history or [], mode="general")
    return {"text": txt}

@router.post("/generate_nsfw")
def generate_nsfw(data: GenerateIn):
    p = data.persona or {}
    if not p.get("supports_nsfw", True):
        raise HTTPException(400, "Persona does not support NSFW")
    txt = generate_text(data.message, p, data.history or [], mode="nsfw")
    return {"text": txt}
