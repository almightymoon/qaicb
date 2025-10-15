# backend/agents/memory/memory_utils.py

import json
import os
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np

MEMORY_PATH = Path("D:/Quantam Ai chatbot/datasets/memory/emotional_memory.json")

def load_memory_entries() -> List[Dict]:
    with open(MEMORY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    if np.linalg.norm(v1) == 0 or np.linalg.norm(v2) == 0:
        return 0.0
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

def find_similar_memories(current_vector: List[float], top_k: int = 3) -> List[Tuple[Dict, float]]:
    memories = load_memory_entries()
    scored = []
    for entry in memories:
        score = cosine_similarity(current_vector, entry.get("emotion_vector", [0, 0, 0]))
        scored.append((entry, score))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]

# Example usage
if __name__ == "__main__":
    example_vec = [0.82, 0.13, 0.4]
    top_memories = find_similar_memories(example_vec)
    for mem, score in top_memories:
        print(f"Match Score: {score:.2f} | Message: {mem['message']}")
