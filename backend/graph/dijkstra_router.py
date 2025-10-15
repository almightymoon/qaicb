# backend/graph/dijkstra_router.py
import json
import heapq

def load_chat_flow(path="onlyfans_chat_flow.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)["nodes"]

def find_best_path(graph, start, goal):
    queue = [(0, start, [])]
    seen = set()

    while queue:
        cost, node, path = heapq.heappop(queue)
        if node in seen:
            continue
        path = path + [node]
        if node == goal:
            return path
        seen.add(node)
        for neighbor, weight in graph[node].get("options", {}).items():
            if isinstance(weight, str):
                # In case of JSON with string next states, treat all transitions equally
                weight = 1
            heapq.heappush(queue, (cost + weight, neighbor, path))
    return None

CHAT_GRAPH = {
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
        "options": {"custom_offer": 3, "exit": 5}
    },
    "pay_per_view": {
        "options": {"exclusive_bundle": 1, "exit": 5}
    },
    "exclusive_bundle": {
        "options": {"tip_request": 1}
    },
    "tip_request": {
        "options": {"thank_you": 1}
    },
    "thank_you": {
        "options": {}
    },
    "exit": {
        "options": {}
    }
}
__all__ = ["find_best_path", "CHAT_GRAPH"]

# Example usage
if __name__ == "__main__":
    graph = load_chat_flow("onlyfans_chat_flow.json")
    path = find_best_path(graph, "start", "exit")
    print("Best path to exit:", path)
