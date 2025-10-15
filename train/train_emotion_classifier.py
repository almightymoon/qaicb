# train/train_emotion_classifier.py
"""
Emotion classifier stub.
Later: replace with real dataset + sklearn/transformers. For now, writes a dummy 'model.json'.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path

def main(out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"model":"stub","labels":["positive","neutral","negative"]}, indent=2), encoding="utf-8")
    print(f"[STUB] Wrote emotion classifier → {out}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("outputs/emotion/model.json"))
    a = ap.parse_args()
    main(a.out)