# GameState-Blockchain-Validator 🔗

![tests](https://github.com/AkhilJoji20/GameState-Blockchain-Validator/actions/workflows/tests.yml/badge.svg)

**GameState Blockchain Validator** is a prototype that uses blockchain ideas to detect tampering in offline game progress. Each play session is stored as a hash-linked block. When the game syncs, the server checks the chain, compares it with its own trusted copy, and checks that each step is believable. If anything fails, it restores the last trusted state.

<!-- Demo GIF goes here: ![Dashboard demo](docs/demo.gif) -->

---

## 🧩 Problem Statement

Many games allow offline play: progress is saved on the player's device and synced to a server later. Because the save file lives on the device, players can edit it to give themselves higher levels, more money or rare items.

This project shows how a **tamper-evident ledger** of game progress lets the server catch edited saves when the game syncs.

---

## 🚀 Features

- 🔗 Each play session recorded as a hash-linked block
- 🔍 Full chain verification: every hash recomputed, every link checked
- 🗄 Server keeps an exact copy of accepted blocks, so rewritten history is caught
- 🛡 Game-rule checks on new progress (level and money limits)
- 🔄 Automatic rollback to the server's trusted copy
- 🖥 Tkinter dashboard with buttons for normal play and different tampering attacks
- 🧪 pytest suite, run on every push by GitHub Actions

---

## 🔗 How It Works

Each block stores:

| Field | What it is |
|---|---|
| `index` | Position in the chain |
| `timestamp` | When the session was recorded |
| `game_state` | Snapshot of level, money and items |
| `previous_hash` | Hash of the block before it |
| `hash` | SHA-256 of all the fields above |

Because each block contains the previous block's hash, changing any block breaks its own hash and every link after it.

### What happens when the client syncs

The server runs three checks, in order:

1. **Is the chain intact?** Recompute every block's hash and check each block links to the one before. This catches edits to any block in the save file.
2. **Does it match the server's history?** The client's chain must start with exactly the blocks the server already accepted. This catches a player who rebuilds the whole chain with fresh hashes to hide an edit.
3. **Do the new blocks look possible?** Each new session can add at most 1 level and 5,000 money, and money can't go negative.

If all three pass, the server stores the new blocks exactly as received. If any check fails, the client's chain and game state are replaced with the server's trusted copy.

---

## 🛡 Security Model

**Catches:**
- Editing the game state file and recording it as a new block (level and money rules)
- Editing any old block in the save file (hash check)
- Rewriting old history and recomputing all the hashes (comparison with the server's copy)
- Deleting blocks the server already accepted

**Doesn't catch:**
- **Small cheats inside the rules.** A player who adds 1 level and 5,000 money per fake block can make blocks that pass every check. The hashes use no secret key, so anyone can create valid-looking blocks. Stopping this needs something the player can't fake, such as the server replaying the actual game inputs or issuing signed session tokens.
- **Anything before the first sync.** The first block is only checked against a fresh game's starting state.

This is a learning prototype with one central server, not a distributed blockchain. There are no nodes, no consensus and no real network.

---

## 📂 Project Structure

```
GameState-Blockchain-Validator
├── client
│   ├── game_state.py      load, save and play a session
│   └── offline_play.py    record sessions as blocks
├── common
│   ├── block.py           Block: hashing, save and load
│   └── blockchain.py      Blockchain: add, save, verify()
├── server
│   ├── sync_server.py     the three sync checks and rollback
│   └── validator.py       game rules
├── gui
│   └── dashboard.py       demo dashboard
├── tests
│   └── test_sync.py       pytest suite
└── data/                  save files, created when you run the demo
```

---

## 🧪 How to Run

**Requires:** Python 3.10+ (Tkinter comes with Python on Windows and macOS)

```bash
python gui/dashboard.py
```

Run it from the project folder.

### Demo: normal play
1. **Reset Demo**
2. **Normal Offline Play**, then **Sync with Server** → *Server baseline established*
3. **Normal Offline Play** a few times, then **Sync with Server** → *Sync successful*

### Demo: edited save file
1. **Tamper Game State** (sets level 100, money 999999)
2. **Create Block from Current State**
3. **Sync with Server** → *Invalid level jump detected*, state restored

### Demo: edited old block
1. Play and sync a few times as above
2. **Tamper an Old Block**
3. **Sync with Server** → *Block 0 was modified*, state restored

---

## ✅ Running the Tests

```bash
pip install pytest
pytest -q
```

---

## 🔮 Future Improvements

- Server-issued signed session tokens, so the client can't create believable fake blocks
- Real client-server networking
- Multiple validating nodes
- Smarter anti-cheat rules (e.g. based on time played)

## License

MIT
