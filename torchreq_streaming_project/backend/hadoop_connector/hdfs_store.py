# torchreq_streaming_project/backend/hadoop_connector/hdfs_store.py
from pathlib import Path
import json
import os
from datetime import datetime

HDFS_URL = os.getenv("HDFS_URL", "http://localhost:9870")
HDFS_DIR = "/user/hadoop/torchreq/embeddings/"

# local fallback directory (inside project)
LOCAL_FALLBACK_DIR = Path("torchreq_streaming_project/backend/fallback_storage")
LOCAL_FALLBACK_DIR.mkdir(parents=True, exist_ok=True)

def save_to_hdfs(filename: str, data: dict) -> str:
    """
    Try to write to HDFS via 'hdfs' library. If that fails, write to local fallback dir.
    Returns path written (HDFS path or local path).
    """
    try:
        from hdfs import InsecureClient
        client = InsecureClient(HDFS_URL, user='hadoop')
        hdfs_path = f"{HDFS_DIR}{filename}"
        with client.write(hdfs_path, encoding='utf-8') as writer:
            json.dump(data, writer)
        return hdfs_path
    except Exception as e:
        # fallback to local file
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        fname = f"{filename}_{ts}.json"
        local_path = LOCAL_FALLBACK_DIR / fname
        try:
            with open(local_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return str(local_path)
        except Exception as e2:
            raise RuntimeError(f"HDFS write failed ({e}), local fallback failed ({e2})")

def write_embedding_to_hdfs(data: dict) -> str:
    source_id = data.get("source_id", "unknown")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{source_id}_{timestamp}.json"
    return save_to_hdfs(filename, data)
