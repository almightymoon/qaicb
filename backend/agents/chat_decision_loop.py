#backend/agents/chat_decision_loop.py

import os
import re
from chat_engine.generator import generate_response, load_character

# Characters directory (already populated)
CHARACTERS = ["Ember", "Blaze", "Nova", "Luna", "Scarlett", "Raven", "Zara", "Aria", "Vixen", "Lexa"]

# Track current persona
current_persona = None

def detect_character(user_input):
    """Return character name if input references a known character."""
    for name in CHARACTERS:
        if re.search(rf"\b{name.lower()}\b", user_input.lower()):
            return name
    return None

def chat_loop():
    global current_persona
    print("You: ", end="")
    while True:
        user_input = input()
        if not user_input.strip():
            break

        # Check for character switch
        new_character = detect_character(user_input)
        if new_character:
            current_persona = new_character
            print(f"> Persona switched to: {current_persona}")
        
        # Load persona details
        character_profile = load_character(current_persona)
        persona_label = character_profile.get("name", "Default")
        
        # Generate response using persona
        bot_response = generate_response(user_input, persona=persona_label)
        print(f"> {bot_response}")
        print("You: ", end="")

if __name__ == "__main__":
    chat_loop()
