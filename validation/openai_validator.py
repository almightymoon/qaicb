
# validation/openai_validator.py

import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from time import sleep

# Load API key
load_dotenv("../config/api_keys.env")

print("Loaded API key:>>>>>>>>>>>", os.getenv("OPENAI_API_KEY"))

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


INPUT_FILE = "../nsfw_onlyfans_bot/data/user_prompts.json"
OUTPUT_FILE = "../nsfw_onlyfans_bot/data/validated_user_prompts.json"

def validate_sample(prompt, completion):
    validation_prompt = f"""
You are a data quality controller for training AI models. 
Please evaluate the following example.

Prompt: "{prompt}"

Completion: "{completion}"

Is this a good example to use in training an AI assistant?

Respond ONLY with 'YES' or 'NO'.
"""
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": validation_prompt}
            ],
            max_tokens=3,
            temperature=0.2
        )
        answer = response.choices[0].message.content.strip().upper()
        return answer == "YES"
    except Exception as e:
        print("Error during validation:", e)
        return False

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Input file not found: {INPUT_FILE}")
        return

    with open(INPUT_FILE, "r") as f:
        data = json.load(f)

    validated = []
    for i, item in enumerate(data):
        prompt = item.get("prompt")
        completion = item.get("completion")
        if prompt and completion:
            print(f"Validating sample {i+1}/{len(data)}...")
            if validate_sample(prompt, completion):
                validated.append(item)
            sleep(1.5)  # Respect rate limits

    with open(OUTPUT_FILE, "w") as f:
        json.dump(validated, f, indent=4)

    print(f"Validation complete. Saved {len(validated)} samples to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
