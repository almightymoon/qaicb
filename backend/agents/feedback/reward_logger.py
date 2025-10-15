# backend/agents/feedback/reward_logger.py

import json
from pathlib import Path
from datetime import datetime
from typing import List

FEEDBACK_PATH = Path("D:/Quantam Ai chatbot/datasets/feedback/reward_data.json")
FEEDBACK_PATH.parent.mkdir(parents=True, exist_ok=True)

def log_reward_feedback(user_id: str, emotion_before: List[float], emotion_after: List[float],
                        agent_response: str, feedback_score: float, agent_name: str):
    entry = {
        "user_id": user_id,
        "agent": agent_name,
        "emotion_before": emotion_before,
        "emotion_after": emotion_after,
        "feedback_score": feedback_score,
        "agent_response": agent_response,
        "timestamp": datetime.now().isoformat()
    }

    try:
        if FEEDBACK_PATH.exists():
            with open(FEEDBACK_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = []

        data.append(entry)

        with open(FEEDBACK_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        print("✅ Feedback logged successfully.")
    except Exception as e:
        print(f"❌ Error logging feedback: {e}")

# Example usage
if __name__ == "__main__":
    log_reward_feedback(
        user_id="U001",
        emotion_before=[0.82, 0.13, 0.4],
        emotion_after=[0.75, 0.1, 0.55],
        agent_response="You're not alone — I'm here with you.",
        feedback_score=0.92,
        agent_name="Nova"
    )
