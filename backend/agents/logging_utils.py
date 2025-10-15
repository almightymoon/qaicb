# backend/agents/logging_utils.py
import json
import os
from pathlib import Path
from datetime import datetime
import uuid

# Base project path
BASE_PATH = Path(__file__).resolve().parents[1]  # This will always point to Quantam Ai chatbot/

quantum_path = BASE_PATH / "datasets/quantum/quantum_decision.json"
loyalty_path = BASE_PATH / "datasets/memory/loyalty_dataset.json"
emotion_path = BASE_PATH / "datasets/memory/emotional_memory.json"
# Ensure files exist
for p in [quantum_path, loyalty_path, emotion_path]:
    p.parent.mkdir(parents=True, exist_ok=True)  # ✅ create parent folders if missing
    if not p.exists():
        with open(p, "w") as f:
            json.dump([], f)

def log_quantum_decision(user_id, input_vector, decision, heatmap_state):
    entry = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "input_vector": input_vector,
        "grover_target": "0011",  # placeholder logic
        "decision": decision,
        "heatmap_state": heatmap_state,
        "confidence": 0.92,
        "timestamp": datetime.utcnow().isoformat()
    }
    with open(quantum_path, "r+", encoding="utf-8") as f:
        data = json.load(f)
        data.append(entry)
        f.seek(0)
        json.dump(data, f, indent=2)

def log_loyalty(user_id, emotion_vector, character_name):
    entry = {
        "user_id": user_id,
        "character": character_name,
        "last_emotion_vector": emotion_vector,
        "loyalty_score": round(sum(emotion_vector) / 3, 2),
        "timestamp": datetime.utcnow().isoformat()
    }
    with open(loyalty_path, "r+", encoding="utf-8") as f:
        data = json.load(f)
        data.append(entry)
        f.seek(0)
        json.dump(data, f, indent=2)

def log_emotion_memory(user_id, message_text, emotion_vector, heatmap):
    entry = {
        "user_id": user_id,
        "message": message_text,
        "emotion_vector": emotion_vector,
        "heatmap": heatmap,
        "timestamp": datetime.utcnow().isoformat()
    }
    with open(emotion_path, "r+", encoding="utf-8") as f:
        data = json.load(f)
        data.append(entry)
        f.seek(0)
        json.dump(data, f, indent=2)
