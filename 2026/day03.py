import numba
import numpy as np
import numpy.typing as npt
import pytest


@numba.njit
def get(data: npt.NDArray[np.uint8], i: int, j: int, n: int) -> bool:
    if i < 0 or i >= n or j < 0 or j >= n:
        return False
    return data[i, j]


# noinspection PyTypeChecker
@numba.njit
def lookup(grid: npt.NDArray[np.uint8], level: int) -> int:
    cnt = 0
    n = grid.shape[0]
    for i in range(n):
        for j in range(n):
            if get(grid, i, j, n):
                for k in range(1, n - i):
                    l_limit = (n - i - k) if level else 1
                    for l in range(l_limit):
                        cnt += get(grid, i + k + l, j + k - l, n) and get(grid, i + l, j + k, n) and get(grid, i + k,
                                                                                                         j - l, n)
    return cnt


# noinspection PyTypeChecker
@pytest.mark.data(("""#..#..#
.......
.......
#..#..#
.......
.......
#..#..#"""), 5, 6)
def test_03(data: np.array, level):
    return lookup((data == "#").astype(np.uint8), level)
