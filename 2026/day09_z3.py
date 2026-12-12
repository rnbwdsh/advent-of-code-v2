import numpy as np
import pytest
import z3

from day09 import COST, DIR, OPPOSITE, SHAPES, TILES, deduce
from point import Point


def cycles(nbrs: dict[Point, list[Point]]) -> list[list[Point]]:
    """Split a 2-regular adjacency into its cycles."""
    found, seen = [], set()
    for start in nbrs:
        if start in seen:
            continue
        cycle, prev, p = [start], None, start
        while True:
            seen.add(p)
            nxt = nbrs[p][0] if nbrs[p][0] != prev else nbrs[p][1]
            if nxt == start:
                break
            cycle.append(nxt)
            prev, p = p, nxt
        found.append(cycle)
    return found


def complete_loop(board: np.ndarray) -> np.ndarray:
    """Close all traces into a single loop with z3 and return the repaired board."""
    cells = [Point(index) for index in np.ndindex(board.shape) if board[index] != "#"]
    index = {p: i for i, p in enumerate(cells)}
    edge = {}
    for p in cells:
        for d in DIR:
            if p + d in index and (p, d) not in edge:
                edge[p, d] = edge[p + d, OPPOSITE[d]] = z3.Bool(f"e{index[p]}_{index[p + d]}")

    solver = z3.Solver()
    for p in cells:
        solver.add(z3.PbEq([(edge[p, d], 1) for d in DIR if (p, d) in edge], 2))
        if board[p] == ".":
            continue
        for d in DIR:
            if (p, d) in edge:
                solver.add(edge[p, d] if d in TILES[board[p]] else ~edge[p, d])
            else:
                assert d not in TILES[board[p]], (p, d)

    while True:  # z3 has no circuit propagator, so cut the subtours of the 2-factor it suggests
        assert solver.check() == z3.sat
        model = solver.model()
        nbrs = {p: [p + d for d in DIR if (p, d) in edge and z3.is_true(model[edge[p, d]])] for p in cells}
        closed = cycles(nbrs)
        if len(closed) == 1:
            break
        for cycle in closed:
            inside = set(cycle)
            solver.add(z3.Or([edge[p, d] for p in cycle for d in DIR if (p, d) in edge and p + d not in inside]))

    for p in cells:
        if board[p] == ".":
            board[p] = SHAPES[frozenset(d for d in DIR if (p, d) in edge and z3.is_true(model[edge[p, d]]))]
    return board


@pytest.mark.skip
@pytest.mark.data('''...#..
......
F...F.
L..7..
......
...#..''', 290521, 662985)
def test_09(data: np.ndarray, level: int) -> int:
    data = deduce(data)
    data = complete_loop(data) if level else data
    return sum(COST[tile] * (1 + row + 1000 * col) for (row, col), tile in np.ndenumerate(data) if tile in COST)
