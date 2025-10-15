# backend/agents/emotion_classifier.py

from datetime import datetime
import random

def classify_emotion(message):
    # Dummy emotion vector simulation (for now)
    emotion_vector = [round(random.uniform(0, 1), 2) for _ in range(3)]
    
    # Rule-based heatmap label
    if any(word in message.lower() for word in ["sad", "alone", "angry", "hurt", "misunderstood"]):
        heatmap = "alert"
    else:
        heatmap = "normal"

    return emotion_vector, heatmap
