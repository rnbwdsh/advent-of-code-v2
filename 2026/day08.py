from math import isqrt
from typing import List

import pytest


# Map offset in the reversed append block of step N back to source index 2N-2-j, recurse
# (offset shrinks from ~N²/2 to ~2N each call, so only O(log log offset) depth).
def letter_at(seed: str, offset: int) -> str:
    if offset < len(seed):
        return seed[offset]
    target = offset - len(seed)
    n = int(isqrt(2 * target)) - 1
    while n * (n + 1) // 2 <= target:
        n += 1
    prev_len = len(seed) + n * (n - 1) // 2
    return letter_at(seed, offset=2 * n + prev_len - offset)


@pytest.mark.data('''Seed: abcde
Password start: 60
Password length: 8''', "dceacbed", "edebcaac")
def test_08(data: List[str], level):
    seed = data[0][6:]
    pw_start = int(data[1][len("Password start: "):]) + (100000000000000 if level else 0)
    pw_len = int(data[2][len("Password length: "):])
    return ''.join(letter_at(seed, pw_start - 1 + i) for i in range(pw_len))
