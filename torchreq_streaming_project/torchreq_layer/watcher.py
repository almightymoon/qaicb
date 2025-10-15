# torchreq_streaming_project/torchreq_layer/watcher.py

import os
import time
import json
from .stream_client import stream_data_to_backend
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


WATCH_DIR = "/mnt/data/scraped_json"
processed_files = set()

# Simple region mapper based on source
def infer_region_from_source(source: str) -> str:
    mapping = {
        "onlyfans.com": "de",
        "xvideos.com": "pl",
        "pornhub.com": "es",
        "fansly.com": "uk",
        "xhamster.com": "it"
    }
    return mapping.get(source.lower(), "uk")  # fallback to 'uk'

def watch_folder():
    os.makedirs(WATCH_DIR, exist_ok=True)
    print(f"Watching folder: {WATCH_DIR}")
    while True:
        files = [f for f in os.listdir(WATCH_DIR) if f.endswith(".json")]
        for file in files:
            if file in processed_files:
                continue
            path = os.path.join(WATCH_DIR, file)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    print(f" Processing file: {file}")
                    for item in data.get("conversations", []):
                        text = item.get("text", "").strip()
                        source = item.get("source", "onlyfans.com")  # Get source
                        region = infer_region_from_source(source)    # Get region from source
                        if text:
                            stream_data_to_backend(text, source_id=file, region_code=region)
                processed_files.add(file)
            except Exception as e:
                print(f" Failed to process {file}: {e}")
        time.sleep(5)

if __name__ == "__main__":
    watch_folder()
