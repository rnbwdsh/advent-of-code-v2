import numpy as np
import pytest


def squares(g: np.ndarray, level: int) -> int:
    n = len(g)
    padded = np.pad(g, n)
    at = lambda di, dj: padded[n + di:n + di + n, n + dj:n + dj + n]
    return sum(int((g & at(k, -l) & at(l, k) & at(k + l, k - l)).sum())
               for k in range(1, n) for l in range(n - k if level else 1))


@pytest.mark.skip
@pytest.mark.data(("""#..#..#
.......
.......
#..#..#
.......
.......
#..#..#"""), 5, 6)
def test_03(data: np.ndarray, level: int) -> int:
    return squares((data == "#").astype(np.uint8), level)
