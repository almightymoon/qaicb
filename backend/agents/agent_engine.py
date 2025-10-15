# backend/agents/agent_engine.py

import json
import random
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load API key from environment file
dotenv_path = Path("D:/Quantam Ai chatbot/config/api_keys.env")
load_dotenv(dotenv_path)
API_KEY = os.getenv("DEEPSEEK_API_KEY")

CHARACTER_DIR = Path("D:/Quantam Ai chatbot/characters")

def load_character_config(character_name):
    file_path = CHARACTER_DIR / f"{character_name.lower()}.json"
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def simulate_emotion_injection(emotion_vector):
    tone_modifiers = ["softly", "gently", "passionately", "coldly", "excitedly"]
    idx = int(sum(emotion_vector) * 10) % len(tone_modifiers)
    return tone_modifiers[idx]

def call_deepseek_api(system_prompt, user_prompt):
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.8
    }
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

def generate_agent_reply(user_prompt, character_name="Nova", emotion_vector=None):
    if emotion_vector is None:
        emotion_vector = [random.random() for _ in range(3)]

    character = load_character_config(character_name)
    emotion_tone = simulate_emotion_injection(emotion_vector)

    system_prompt = (
        f"You are {character['name']}, a virtual companion with the following traits:"
        f"Tone: {character['tone']}"
        f"Personality: {character['personality']}"
        f"Respond {emotion_tone} with empathy and emotional depth."
    )

    try:
        reply = call_deepseek_api(system_prompt, user_prompt)
    except Exception as e:
        reply = f"[Error from DeepSeek API: {e}]"

    return reply

# Example usage
if __name__ == "__main__":
    test_reply = generate_agent_reply("Why do I feel so alone?", character_name="Nova", emotion_vector=[0.82, 0.13, 0.4])
    print(test_reply)
