from collections import Counter

import pytest


def distance(curr: int, nx: str) -> int:
    return ("roygbv".index(nx) - curr + 6) % 6 or 6

def re_order(data: str) -> str:
    d = Counter(data)
    data2 = ""
    curr = 0
    while d:
        next_chr = max([distance(curr, dd), dd] for dd in d)[1]
        cnt = d.pop(next_chr)
        curr = "roygbv".index(next_chr)
        data2 += next_chr * cnt
    return data2

@pytest.mark.data(("obbvb", "rybryb"), 16, 32)
def test_02(data: str, level: int) -> int:
    if level:
        data = re_order(data)
    curr = 0
    total = 0
    for c in data:
        total += distance(curr, c)
        curr = (curr + distance(curr, c)) % 6
    return total

