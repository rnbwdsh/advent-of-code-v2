import numpy as np
import pytest
from ortools.sat.python import cp_model

from point import D, DIR, L, OPPOSITE, Point, R, U

COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
TILES = {"|": {U, D}, "-": {L, R}, "F": {D, R}, "7": {D, L}, "L": {U, R}, "J": {U, L}}
SHAPES = {frozenset(dirs): tile for tile, dirs in TILES.items()}


def connects(tile: str, d: Point) -> bool:
    return OPPOSITE[d] in TILES.get(tile, ())


def deduce(board: np.ndarray) -> np.ndarray:
    """Deduce the shape of every damaged trace that is forced by its neighbours."""
    board = np.pad(board, 1, constant_values="#")
    changed = True
    while changed:
        changed = False
        for (row, col), tile in np.ndenumerate(board):
            if tile != ".":
                continue
            p = Point(row, col)
            links = [d for d in DIR if connects(board[p + d], d)]
            if len(links) != 2:
                links = [d for d in DIR if board[p + d] == "." or connects(board[p + d], d)]
                if len(links) != 2:
                    continue
            board[p] = SHAPES[frozenset(links)]
            changed = True
    return board[1:-1, 1:-1]


def complete_loop(board: np.ndarray) -> np.ndarray:
    """Close all traces into a single loop with CP-SAT and return its print time."""
    cells = [Point(index) for index in np.ndindex(board.shape) if board[index] != "#"]
    index = {p: i for i, p in enumerate(cells)}
    model = cp_model.CpModel()
    arcs = {(p, d): model.new_bool_var(f"arc_{index[p]}_{d}") for p in cells for d in DIR if p + d in index}

    for p in cells:
        if board[p] == ".":
            continue
        for d in DIR:
            if p + d in index:
                model.add(arcs[p, d] + arcs[p + d, OPPOSITE[d]] == int(d in TILES[board[p]]))
            else:
                assert d not in TILES[board[p]], (p, d)
    model.add_circuit([(index[p], index[p + d], arc) for (p, d), arc in arcs.items()])

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 300
    status = solver.solve(model)
    assert status in (cp_model.OPTIMAL, cp_model.FEASIBLE), solver.status_name(status)

    for p in cells:
        if board[p] == ".":
            ports = {d for d in DIR
                     if (p, d) in arcs and solver.value(arcs[p, d]) + solver.value(arcs[p + d, OPPOSITE[d]])}
            board[p] = SHAPES[frozenset(ports)]
    return board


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
