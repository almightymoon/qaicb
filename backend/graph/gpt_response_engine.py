# backend/graph/gpt_response_engine.py
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load API keys from environment
load_dotenv(dotenv_path="../../config/api_keys.env")

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ✅ Main reply function
def generate_reply(prompt, persona="default", temperature=0.7, max_tokens=150):
    system_prompt = f"You are a charming and engaging chatbot. Persona: {persona}"
    
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"[Error generating reply: {e}]"

# ✅ For testing only
if __name__ == "__main__":
    test_prompt = "Hey, what are you wearing?"
    print(generate_reply(test_prompt, persona="Nova"))
