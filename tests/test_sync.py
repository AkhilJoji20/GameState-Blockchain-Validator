"""Tests for the sync server.

Every test follows the same 3 steps:
    1. Set up   - create the situation (play some sessions, maybe tamper)
    2. Do       - call sync()
    3. Check    - assert the result is what we expect

Run them with:  pytest -q
"""

import json

import pytest

from client.game_state import play_session
from common.blockchain import Blockchain
from server.sync_server import sync


@pytest.fixture(autouse=True)
def fresh_folder(tmp_path, monkeypatch):
    """Run every test in its own empty temporary folder, so tests never touch
    your real data/ files or each other. autouse=True means every test gets
    this automatically."""
    monkeypatch.chdir(tmp_path)


def play(sessions=1):
    """Helper: play some offline sessions and record each one as a block."""
    chain = Blockchain("data/client_chain.json")
    for _ in range(sessions):
        chain.add_block(play_session())


def read_json(name):
    """Helper: read one of the data files, e.g. read_json("game_state.json")."""
    with open(f"data/{name}") as f:
        return json.load(f)


# ---------------------------------------------------------------- example

def test_normal_play_is_accepted():
    # 1. Set up: play one session and sync it, so the server has a baseline.
    #    Then play two more sessions offline.
    play(1)
    sync()
    play(2)

    # 2. Do: sync again
    status, message = sync()

    # 3. Check: the server accepted both new blocks,
    #    and its copy of the chain is now identical to the client's
    assert status == "ok"
    assert read_json("client_chain.json") == read_json("server_chain.json")


# ------------------------------------------------------- your tests go here
