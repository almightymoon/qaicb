#nsfw_onlyfans_bot/rl_reward_engine.py

import json

WEIGHT_PATH = "nsfw_onlyfans_bot/message_weights.json"

def get_node_reward(node):
    with open(WEIGHT_PATH) as f:
        weights = json.load(f)
    return weights.get(node, 0)
