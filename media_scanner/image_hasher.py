# media_scanner/image_hasher.py
import os
import json
import hashlib
from pathlib import Path
from .nsfw_model_utils import load_model, classify
from PIL import Image
import imagehash

# Set paths (adjust if needed)
image_dir = Path("media_scanner/example_images")
output_file = Path("media_scanner/media_scan_results.json")
image_dir.mkdir(parents=True, exist_ok=True)

# Load NSFW model (stub or actual model)
model = load_model("nsfw_model")

def hash_image_sha256(file_path: Path) -> str:
    with file_path.open("rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def compute_phash(file_path: Path) -> str | None:
    try:
        ph = imagehash.phash(Image.open(file_path).convert("RGB"))
        return str(ph)
    except Exception:
        return None

def classify_and_hash_images():
    results = []
    for img in sorted(image_dir.iterdir()):
        if not img.is_file(): 
            continue
        if img.suffix.lower() not in ['.jpg', '.jpeg', '.png']:
            continue
        cls = classify(model, str(img))
        label = cls.get("label", "unknown")
        score = float(cls.get("confidence", 0.0))
        results.append({
            "filename": img.name,
            "sha256": hash_image_sha256(img),
            "phash": compute_phash(img),
            "nsfw": label != "neutral",
            "label": label,
            "confidence": score
        })
    with output_file.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Scan complete: {len(results)} images checked. Output -> {output_file}")

if __name__ == "__main__":
    classify_and_hash_images()
