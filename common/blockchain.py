import json
import os

from common.block import Block

GENESIS_PREVIOUS_HASH = "0"


class Blockchain:
    def __init__(self, path):
        self.path = path
        self.chain = []
        self.load_chain()

    def load_chain(self):
        self.chain = []
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            return
        self.chain = [Block.from_dict(b) for b in (data or [])]

    def add_block(self, game_state):
        if not self.chain:
            block = Block(0, game_state, GENESIS_PREVIOUS_HASH)
        else:
            last = self.chain[-1]
            block = Block(len(self.chain), game_state, last.hash)
        self.chain.append(block)
        self.save_chain()
        return block

    def append_existing(self, block):
        """Store a block exactly as received (same timestamp and hash), so the
        server's copy of the chain stays identical to the client's."""
        self.chain.append(block)
        self.save_chain()

    def save_chain(self):
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w") as f:
            json.dump([b.to_dict() for b in self.chain], f, indent=4)

    def verify(self):
        """Check that every block still matches its hash and links to the one before.

        Returns (True, "Valid") or (False, reason). Editing any block's game
        state changes its hash, so the edit is caught here.
        """
        for i, block in enumerate(self.chain):
            if block.index != i:
                return False, f"Block {i} has the wrong index ({block.index})"
            if block.calculate_hash() != block.hash:
                return False, f"Block {i} was modified (hash does not match its contents)"
            expected_prev = GENESIS_PREVIOUS_HASH if i == 0 else self.chain[i - 1].hash
            if block.previous_hash != expected_prev:
                return False, f"Block {i} is not linked to block {i - 1}"
        return True, "Valid"
