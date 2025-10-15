# backend/graph/user_heatmap_tracker.py
import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime

class HeatmapTracker:
    def __init__(self, heatmap_file="heatmap_data.json"):
        self.heatmap_path = Path(heatmap_file)
        if self.heatmap_path.exists():
            with open(self.heatmap_path, "r") as f:
                self.heatmap = json.load(f)
        else:
            self.heatmap = defaultdict(lambda: {"count": 0, "last_visited": None})

    def log_node_visit(self, user_id, node_name):
        key = f"{user_id}:{node_name}"
        if key not in self.heatmap:
            self.heatmap[key] = {"count": 0, "last_visited": None}
        self.heatmap[key]["count"] += 1
        self.heatmap[key]["last_visited"] = datetime.now().isoformat()
        self._save()

    def get_heatmap(self):
        return self.heatmap

    def _save(self):
        with open(self.heatmap_path, "w") as f:
            json.dump(self.heatmap, f, indent=2)

# Add this block to make update_heatmap available
_tracker_instance = HeatmapTracker()

def update_heatmap(user_id, node_name):
    _tracker_instance.log_node_visit(user_id, node_name)

# Optional test run
if __name__ == "__main__":
    tracker = HeatmapTracker()
    tracker.log_node_visit("user_001", "flirty_greeting")
    print(json.dumps(tracker.get_heatmap(), indent=2))
