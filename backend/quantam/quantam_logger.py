# backend/quantam/quantam_logger.py
import json
from datetime import datetime
import uuid

QUANTUM_LOG = "D:/Quantam Ai chatbot/datasets/quantum/quantum_decision.json"

def log_quantum_decision(user_id, input_vector, decision, heatmap_state):
    try:
        with open(QUANTUM_LOG, "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        data = []

    data.append({
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "input_vector": input_vector,
        "grover_target": "0011",  # static for now
        "decision": decision,
        "heatmap_state": heatmap_state,
        "confidence": round(sum(input_vector) / 3, 2),
        "timestamp": str(datetime.utcnow())
    })

    with open(QUANTUM_LOG, "w") as f:
        json.dump(data, f, indent=2)
