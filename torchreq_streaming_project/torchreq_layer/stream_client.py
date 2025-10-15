# torchreq_streaming_project/torchreq_layer/stream_client.py
import requests
from .embed_model import get_embedding
try:
    from proxies.proxy_manager import get_proxy
except Exception:
    # fallback import path (if run from different CWD)
    from torchreq_streaming_project.proxies.proxy_manager import get_proxy  # type: ignore

import os

BACKEND_INGEST_URL = os.getenv("TORCHREQ_BACKEND_INGEST_URL", "http://localhost:8000/ingest")

def stream_data_to_backend(text, source_id=None, region_code="uk"):
    embedding = get_embedding(text)
    payload = {
        "source_id": source_id or "unknown",
        "raw_text": text,
        "embedding": embedding
    }

    proxy_url = None
    try:
        proxy_url = get_proxy(region_code)
    except Exception:
        proxy_url = None

    proxies = None
    if proxy_url:
        proxies = {"http": proxy_url, "https": proxy_url}

    try:
        response = requests.post(BACKEND_INGEST_URL, json=payload, proxies=proxies, timeout=15)
        response.raise_for_status()
        return response.status_code
    except Exception as e:
        print(f"[stream_client] Failed to POST to backend: {e}")
        return None
