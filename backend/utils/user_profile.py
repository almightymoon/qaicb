# backend/utils/user_profile.py

import json
import os

CHAR_DIR = "D:/Quantam Ai chatbot/characters"

def load_user_profile(user_id, character="Nova"):
    char_path = os.path.join(CHAR_DIR, f"{character}.json")
    try:
        with open(char_path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"name": character, "style": "default"}
