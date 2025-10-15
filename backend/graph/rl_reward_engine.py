# backend/graph/rl_reward_engine.py
import json
import random
from pathlib import Path

# Q-table stored in memory (or optionally saved to disk)
Q = {}

# Load past Q-values if needed
Q_FILE = Path("rl_q_table.json")
if Q_FILE.exists():
    Q = json.loads(Q_FILE.read_text())

def get_q(state, action):
    return Q.get(state, {}).get(action, 0.0)

def update_q_value(state, action, reward, next_state, alpha=0.1, gamma=0.9):
    if state not in Q:
        Q[state] = {}
    max_future_q = max(Q.get(next_state, {}).values(), default=0.0)
    old_q = Q[state].get(action, 0.0)
    new_q = old_q + alpha * (reward + gamma * max_future_q - old_q)
    Q[state][action] = new_q

    # Optionally save Q-table
    Q_FILE.write_text(json.dumps(Q, indent=2))

def choose_action(state, actions, epsilon=0.1):
    if random.random() < epsilon:
        return random.choice(actions)  # Explore
    # Exploit
    q_values = {a: get_q(state, a) for a in actions}
    return max(q_values, key=q_values.get)

# Example test logic (can be used in a chat loop)
if __name__ == "__main__":
    current_state = "flirty_greeting"
    available_actions = ["custom_offer", "free_chat"]

    action = choose_action(current_state, available_actions)
    print(f"Chosen action: {action}")

    # Simulate a reward (e.g., user tipped)
    reward = 10 if action == "custom_offer" else 0

    next_state = action
    update_q_value(current_state, action, reward, next_state)

    print("Q-table updated.")
