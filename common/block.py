import hashlib
import json
import time


class Block:
    def __init__(self, index, game_state, previous_hash, timestamp=None):
        self.index = index
        self.timestamp = time.time() if timestamp is None else timestamp
        self.game_state = game_state
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        data = json.dumps(self.game_state, sort_keys=True)
        content = f"{self.index}{self.timestamp}{data}{self.previous_hash}"
        return hashlib.sha256(content.encode()).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "game_state": self.game_state,
            "previous_hash": self.previous_hash,
            "hash": self.hash,
        }

    @classmethod
    def from_dict(cls, d):
        """Rebuild a block exactly as it was saved, keeping the stored hash
        so verify() can tell whether the contents still match it."""
        block = cls(d["index"], d["game_state"], d["previous_hash"], d["timestamp"])
        block.hash = d["hash"]
        return block
