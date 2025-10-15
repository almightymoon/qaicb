# torchreq_streaming_project/training/data_filter.py
import json
import os
import re
from typing import List

NSFW_KEYWORDS = ["sex", "nude", "porn", "xxx", "fetish"]  # add more if needed

def is_nsfw(text: str) -> bool:
    return any(re.search(rf"\b{word}\b", text, re.IGNORECASE) for word in NSFW_KEYWORDS)

def is_domain_violating(entry: dict) -> bool:
    domain = entry.get("domain", "").lower()
    return domain in ["prohibited.com", "banned.ai"]  # Example domains to skip

def clean_data(input_path: str, output_path: str):
    seen_texts = set()
    cleaned = []

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for entry in data.get("conversations", []):
        text = entry.get("text", "").strip()
        if (
            text not in seen_texts
            and not is_nsfw(text)
            and not is_domain_violating(entry)
        ):
            cleaned.append(entry)
            seen_texts.add(text)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"conversations": cleaned}, f, ensure_ascii=False, indent=2)

    print(f"Filtered data saved to: {output_path}")

if __name__ == "__main__":
    # Example paths — adjust based on where your data is
    clean_data("training/raw_data/input.json", "training/cleaned_data/output.json")
