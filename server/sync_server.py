"""Server-side sync: decide which offline blocks from the client to accept.

Three checks, in order:
  1. Integrity: every client block still matches its hash and links to the one before.
  2. History:   the client's chain starts with exactly the blocks the server already accepted.
  3. Rules:     each new block is a believable step from the one before (validator.py).

If any check fails, the client is restored to the server's trusted copy.
"""

import json
import os
import shutil

from common.blockchain import Blockchain
from server.validator import validate_block


def _paths(data_dir):
    return (
        os.path.join(data_dir, "client_chain.json"),
        os.path.join(data_dir, "server_chain.json"),
        os.path.join(data_dir, "game_state.json"),
    )


def rollback(data_dir, server_chain, reason):
    """Restore the client to the last state the server trusts."""
    client_path, server_path, state_path = _paths(data_dir)

    if server_chain.chain:
        shutil.copyfile(server_path, client_path)
        trusted_state = server_chain.chain[-1].game_state
    else:
        # nothing trusted yet: start over from a fresh game
        if os.path.exists(client_path):
            os.remove(client_path)
        trusted_state = {"level": 1, "money": 0, "items": []}

    with open(state_path, "w") as f:
        json.dump(trusted_state, f, indent=4)

    return "rolled_back", f"Tampering detected: {reason}. Restored last trusted state."


def sync(data_dir="data"):
    """Returns (status, message). status is 'baseline', 'ok', 'up_to_date' or 'rolled_back'."""
    client_path, server_path, _ = _paths(data_dir)
    client_chain = Blockchain(client_path)
    server_chain = Blockchain(server_path)

    # 1. integrity of the client's chain
    ok, reason = client_chain.verify()
    if not ok:
        return rollback(data_dir, server_chain, reason)

    if not client_chain.chain:
        return "up_to_date", "Nothing to sync yet. Play a session first."

    # 2. the client must agree with everything the server already accepted
    if len(client_chain.chain) < len(server_chain.chain):
        return rollback(data_dir, server_chain, "client chain is missing blocks the server accepted")
    for server_block, client_block in zip(server_chain.chain, client_chain.chain):
        if server_block.hash != client_block.hash:
            return rollback(
                data_dir, server_chain,
                f"block {server_block.index} differs from the server's copy (history was rewritten)",
            )

    # first ever sync: check the starting state, then trust it as the baseline
    new_blocks = client_chain.chain[len(server_chain.chain):]
    if not server_chain.chain:
        genesis = new_blocks[0]
        ok, reason = validate_block({"level": 1, "money": 0}, genesis.game_state)
        if not ok:
            return rollback(data_dir, server_chain, f"block 0: {reason}")
        server_chain.append_existing(genesis)
        new_blocks = new_blocks[1:]
        if not new_blocks:
            return "baseline", "Server baseline established."

    if not new_blocks:
        return "up_to_date", "Already in sync."

    # 3. game rules for each new block
    previous = server_chain.chain[-1]
    for block in new_blocks:
        ok, reason = validate_block(previous.game_state, block.game_state)
        if not ok:
            return rollback(data_dir, server_chain, f"block {block.index}: {reason}")
        server_chain.append_existing(block)
        previous = block

    return "ok", f"Sync successful: accepted {len(new_blocks)} new block(s)."


if __name__ == "__main__":
    status, message = sync()
    print(message)
