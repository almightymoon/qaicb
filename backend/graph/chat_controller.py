
# backend/graph/chat_controller.py
import json
import random
from dijkstra_router import load_chat_flow, find_best_path
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv("../../config/api_keys.env")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def mirror_user_interest(user_message, mirror_phrases, user_profile):
    for interest, responses in mirror_phrases.items():
        if interest in user_message.lower():
            user_profile["interests"].add(interest)
            return random.choice(responses)
    return None

def generate_ai_response(prompt, model="gpt-3.5-turbo"):
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": "You are a seductive and clever chatbot."},
                      {"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content  
    except Exception as e:
        return f"API Error: {e}"

def run_chat_session(user_input, current_state="start"):
    chat_flow = load_chat_flow("onlyfans_chat_flow.json")
    mirror_phrases = chat_flow.get("mirror_phrases", {})
    user_profile = {"interests": set()}

    # Find best path
    path = find_best_path(chat_flow, current_state, "exit")
    if not path:
        return "Sorry, something went wrong with the conversation flow."

    # Mirror user input
    mirrored = mirror_user_interest(user_input, mirror_phrases, user_profile)
    if mirrored:
        return mirrored

    # Get current node's AI prompt
    for node in path:
        if node != current_state:
            prompt = chat_flow[node].get("text", "Let's keep chatting 😉")
            return generate_ai_response(prompt)

    return "Thanks for chatting!"

# Example use
if __name__ == "__main__":
    user_input = input("You: ")
    reply = run_chat_session(user_input)
    print("Bot:", reply)
