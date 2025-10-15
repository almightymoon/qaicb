# backend/graph/app.py
import random
from dijkstra_router import find_best_path
from gpt_response_engine import generate_reply
from rl_reward_engine import update_q_value
from multi_armed_bandit import choose_style as choose_strategy
from user_heatmap_tracker import update_heatmap

# Simulated user profile
user_id = "user123"
user_profile = {"interests": set(), "visit_count": 0}

# Simulated chatbot flow
chatbot_flow = {
    "start": {
        "options": {"flirty_greeting": 1}
    },
    "flirty_greeting": {
        "options": {"custom_offer": 2, "free_chat": 4}
    },
    "custom_offer": {
        "options": {"pay_per_view": 1, "exit": 5}
    },
    "free_chat": {
        "options": {"exit": 5}
    },
    "pay_per_view": {
        "options": {"exit": 5}
    },
    "exit": {
        "options": {}
    }
}

# Start the chatbot session
current_node = "start"
goal_node = "exit"
path = find_best_path(chatbot_flow, current_node, goal_node)

print(f"Optimized Chat Path: {path}")

for i, node in enumerate(path):
    # Choose a strategy using bandit logic
    strategy = choose_strategy()

    # Generate a reply based on strategy
    prompt = f"[{strategy} style] {node.replace('_', ' ')}"
    reply = generate_reply(prompt)
    print(f"Bot: {reply}")

    # Determine next state for Q-value update
    next_state = path[i + 1] if i + 1 < len(path) else "exit"

    # Update reinforcement learning and heatmap
    update_q_value(state=node, action=strategy, reward=1.0, next_state=next_state)
    update_heatmap(user_id, node)

print("Chat session complete.")
