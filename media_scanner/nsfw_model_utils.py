# media_scanner/nsfw_model_utils.py
from PIL import Image
import imagehash
from pathlib import Path
from typing import Optional, Dict

def load_model(name: str = "stub"):
    """
    Return a model handle. The rest of the code treats this as opaque.
    For now we return None as a stub sentinel.
    """
    return None

def classify(model, image_path: str) -> Dict[str, float]:
    """
    Return a simple classification dict: {"label": <str>, "confidence": <float>}
    This is a stub. If you integrate a real model, return the same keys.
    """
    img_path = Path(image_path)
    name = img_path.name.lower()
    # crude filename heuristic as placeholder
    if any(kw in name for kw in ("nude", "porn", "sex")):
        return {"label": "porn", "confidence": 0.98}
    # safe default
    return {"label": "neutral", "confidence": 0.12}
