from collections import deque
import pytest


def apply_key(state: int, key: str) -> int:
    match key:
        case "oct":
            return int(oct(state)[2:])
        case "bksp":
            return state // 10
        case _ if len(key) == 1 and key.isdigit():
            return state * 10 + int(key)
        case _ if len(key) == 2 and key[0] == "*" and key[1].isdigit():
            return state * int(key[1])
        case _ if len(key) == 2 and key[0] == "/" and key[1].isdigit():
            return state // int(key[1])
        case _ if len(key) == 4 and key[1:3] == "->":
            return int(str(state).replace(key[0], key[3]))
    raise RuntimeError()


@pytest.mark.data(("""[9] [*9] [/2] [1->9] [oct] [bksp]"""), 4268, 35332647)
def test_05(data: str, level: int) -> int:
    keys = [token.strip("[]") for token in data.split()]
    seen = {0}
    queue = deque([(0, 0)])
    while queue:
        state, depth = queue.popleft()
        if not level and depth >= 3:
            continue
        for key in keys:
            next_state = apply_key(state, key)
            if level and next_state >= 10_000 or next_state in seen:
                continue
            seen.add(next_state)
            queue.append((next_state, depth + 1))
    return sum(seen)