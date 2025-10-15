
# validation/blacklist_filter.py
import json
import os


# File paths
VALIDATED_FILE = "../nsfw_onlyfans_bot/data/validated_user_prompts.json"
SENSITIVE_WORDS_FILE = "../nsfw_onlyfans_bot/data/sensitive_words.txt"
OUTPUT_FILE = "../nsfw_onlyfans_bot/data/clean_dataset.json"


BLACKLISTED_TERMS = [
    "sex", "nude", "fuck", "dick", "porn", "cum", "pussy", "boobs", "fetish",
    "suck", "lick", "ass", "hardcore", "blowjob", "orgasm", "show your boobs", "horny", "custom video", "nude"
]


def load_sensitive_words(path):
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip()]

def contains_blacklisted_terms(text, blacklist):
    text = text.lower()
    return any(term in text for term in blacklist)

def main():
    if not os.path.exists(VALIDATED_FILE):
        print(f"Error: Validated dataset not found at {VALIDATED_FILE}")
        return
    if not os.path.exists(SENSITIVE_WORDS_FILE):
        print(f"Error: Sensitive words file not found at {SENSITIVE_WORDS_FILE}")
        return

    with open(VALIDATED_FILE, "r") as f:
        data = json.load(f)

    blacklist = load_sensitive_words(SENSITIVE_WORDS_FILE)

    clean_data = []
    for entry in data:
        prompt = entry.get("prompt", "")
        completion = entry.get("completion", "")
        if not contains_blacklisted_terms(prompt, blacklist) and not contains_blacklisted_terms(completion, blacklist):
            clean_data.append(entry)

    with open(OUTPUT_FILE, "w") as f:
        json.dump(clean_data, f, indent=4)

    print(f"Filtering complete. {len(clean_data)} clean entries saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
