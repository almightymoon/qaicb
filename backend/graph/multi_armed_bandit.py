# backend/graph/multi_armed_bandit.py
import random
import json
from pathlib import Path

BANDIT_FILE = Path("bandit_scores.json")

# Initialize bandit state
if BANDIT_FILE.exists():
    scores = json.loads(BANDIT_FILE.read_text())
else:
    scores = {
        "flirty": {"wins": 1, "plays": 2},
        "direct": {"wins": 1, "plays": 2},
        "suggestive": {"wins": 1, "plays": 2},
        "romantic": {"wins": 1, "plays": 2},
    }


def choose_style(epsilon=0.1):
    if random.random() < epsilon:
        return random.choice(list(scores.keys()))

    def ucb(style):
        data = scores[style]
        avg_reward = data["wins"] / data["plays"]
        total_plays = sum(s["plays"] for s in scores.values())
        return avg_reward + (2 * (2 * (total_plays ** 0.5) / data["plays"]))

    return max(scores.keys(), key=ucb)


def update_score(style, reward):
    scores[style]["plays"] += 1
    scores[style]["wins"] += reward
    BANDIT_FILE.write_text(json.dumps(scores, indent=2))


# Example test logic
if __name__ == "__main__":
    selected = choose_style()
    print(f"Selected style: {selected}")

    # Simulate reward based on behavior (e.g., tip or no tip)
    reward = 1 if selected in ["flirty", "suggestive"] else 0

    update_score(selected, reward)
    print("Bandit scores updated.")
