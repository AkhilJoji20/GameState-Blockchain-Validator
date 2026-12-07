MAX_LEVEL_GAIN = 1      # levels a player can gain in one session
MAX_MONEY_GAIN = 5000   # money a player can earn in one session


def validate_block(prev_state, new_state):
    """Game rules: is the jump from prev_state to new_state possible in one session?"""
    for key in ("level", "money"):
        if not isinstance(new_state.get(key), int):
            return False, f"Missing or invalid '{key}' in game state"

    if new_state["level"] - prev_state["level"] > MAX_LEVEL_GAIN:
        return False, "Invalid level jump detected"

    if new_state["money"] - prev_state["money"] > MAX_MONEY_GAIN:
        return False, "Suspicious money gain detected"

    if new_state["money"] < 0:
        return False, "Negative money detected"

    return True, "Valid"
