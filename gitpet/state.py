import json
import os

STATE_DIR = os.path.expanduser("~/.gitpet")
STATE_FILE = os.path.join(STATE_DIR, "state.json")

DEFAULT_STATE = {
    "pet": "dog",
    "name": "Buddy",
    "commits": 0,
    "unlocked": [],
    "equipped": {"hat": "none", "bed": "none"},
    "repos": [],
    "last_seen": {},
    "test_cmd": None,
}


def load_state():
    if not os.path.exists(STATE_FILE):
        return dict(DEFAULT_STATE)
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULT_STATE)
    merged = dict(DEFAULT_STATE)
    merged.update(data)
    if "equipped" not in merged or not isinstance(merged["equipped"], dict):
        merged["equipped"] = {"hat": "none", "bed": "none"}
    return merged


def save_state(state):
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    return STATE_FILE
