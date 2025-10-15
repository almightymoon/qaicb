#nsfw_onlyfans_bot/media/phash.py

"""
Perceptual hash helpers for leak tracking.
If PIL or imagehash are missing, functions degrade gracefully.
"""
from __future__ import annotations
from typing import Optional

try:
    from PIL import Image
    import imagehash
except Exception:  
    Image = None 
    imagehash = None  

def compute_phash_bytes(data: bytes) -> Optional[str]:
    if Image is None or imagehash is None:
        return None
    from io import BytesIO
    img = Image.open(BytesIO(data)).convert("RGB")
    h = imagehash.phash(img)
    return str(h)

def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")
