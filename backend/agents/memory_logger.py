# backend/agents/memory_logger.py

import json
from datetime import datetime

MEMORY_PATH = "D:/Quantam Ai chatbot/datasets/memory/emotional_memory.json"

def log_memory(user_id, message, emotion_vector, heatmap):
    try:
        with open(MEMORY_PATH, "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        data = []

    data.append({
        "user_id": user_id,
        "message": message,
        "emotion_vector": emotion_vector,
        "heatmap": heatmap,
        "timestamp": str(datetime.utcnow())
    })

    with open(MEMORY_PATH, "w") as f:
        json.dump(data, f, indent=2)
