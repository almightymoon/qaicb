import requests
from bs4 import BeautifulSoup
import json
import os

SAVE_DIR = "/mnt/data/scraped_json/"
os.makedirs(SAVE_DIR, exist_ok=True)

URL = "https://example.com"
response = requests.get(URL)

soup = BeautifulSoup(response.text, 'html.parser')

conversations = [{"text": p.get_text()} for p in soup.find_all('p')]

json_filename = os.path.join(SAVE_DIR, "test_data.json")
with open(json_filename, "w") as file:
    json.dump({"conversations": conversations}, file, indent=2)

print(f"Data saved to {json_filename}")
