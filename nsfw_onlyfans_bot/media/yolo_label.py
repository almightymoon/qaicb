#nsfw_onlyfans_bot/media/yolo_label.py

"""
YOLO labeler stub. If ultralytics/yolo isn't installed, returns [].
"""
from __future__ import annotations
from typing import List, Tuple, Optional

try:
    from ultralytics import YOLO  # pip install ultralytics
except Exception:
    YOLO = None  # type: ignore

_model = None

def _load(model_name: str = "yolov8n.pt"):
    global _model
    if _model is not None:
        return _model
    if YOLO is None:
        _model = False
        return _model
    _model = YOLO(model_name)
    return _model

def label_image(path: str) -> List[Tuple[str, float]]:
    m = _load()
    if not m:
        return []
    res = m(path)[0]
    out = []
    for b in res.boxes:
        cls = int(b.cls[0].item())
        conf = float(b.conf[0].item())
        name = res.names.get(cls, str(cls))
        out.append((name, conf))
    return out
