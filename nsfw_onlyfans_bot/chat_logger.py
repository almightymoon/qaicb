#nsfw_onlyfans_bot/chat_logger.py

import json
from datetime import datetime
import os

LOG_PATH = "nsfw_onlyfans_bot/chat_logs.json"

def log_chat(user_id, path, conversion=False):
    log_entry = {
        "user_id": user_id,
        "path": path,
        "conversion": conversion,
        "timestamp": datetime.utcnow().isoformat()
    }
    if not os.path.exists(LOG_PATH):
        with open(LOG_PATH, "w") as f:
            json.dump([log_entry], f, indent=2)
    else:
        with open(LOG_PATH, "r+") as f:
            data = json.load(f)
            data.append(log_entry)
            f.seek(0)
            json.dump(data, f, indent=2)
