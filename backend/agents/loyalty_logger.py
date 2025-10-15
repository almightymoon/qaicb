# backend/agents/loyalty_logger.py

import json
from datetime import datetime

LOYALTY_PATH = "D:/Quantam Ai chatbot/datasets/loyalty_dataset.json"

def update_loyalty(user_id, character, emotion_vector):
    try:
        with open(LOYALTY_PATH, "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        data = []

    # Calculate dummy loyalty score from emotion
    loyalty_score = round(sum(emotion_vector) / 3, 2)

    data.append({
        "user_id": user_id,
        "character": character,
        "last_emotion_vector": emotion_vector,
        "loyalty_score": loyalty_score,
        "timestamp": str(datetime.utcnow())
    })

    with open(LOYALTY_PATH, "w") as f:
        json.dump(data, f, indent=2)
