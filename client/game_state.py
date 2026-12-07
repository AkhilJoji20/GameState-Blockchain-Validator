import json
import os

FILE = "data/game_state.json"
NEW_GAME = {"level": 1, "money": 0, "items": []}


def load_state():
    if not os.path.exists(FILE):
        save_state(dict(NEW_GAME))
    with open(FILE, "r") as f:
        return json.load(f)


def save_state(state):
    os.makedirs(os.path.dirname(FILE), exist_ok=True)
    with open(FILE, "w") as f:
        json.dump(state, f, indent=4)


def play_session():
    state = load_state()
    state["level"] += 1
    state["money"] += 1000
    save_state(state)
    return state
