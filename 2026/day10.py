import multiprocessing
from functools import cache
from heapq import heappop, heappush

import networkx as nx
import numpy as np
import pytest

from point import DIR, Point

START, END = Point(0, 0), Point(-1, -1)


class Region:
    def __init__(self, world: np.ndarray):
        assert world[START] == "@" and world[END] == "S", "unexpected start or shelter"
        self.maze = nx.grid_2d_graph(*world.shape)
        self.maze.remove_nodes_from(map(tuple, np.argwhere(world == "#")))
        self.maze = nx.relabel_nodes(self.maze, {cell: Point(cell) for cell in self.maze})
        self.shelter = Point(*world.shape) + END
        self.distances = nx.single_source_shortest_path_length(self.maze, self.shelter)

    @cache
    def step(self, cell: Point, dir: Point) -> Point:
        target = cell + dir
        return target if target in self.maze else cell


def solve_multi(regions: list[Region]) -> int:
    queue = [((max(r.distances[START] for r in regions)), 0, (START,) * len(regions))]
    seen = set()
    while queue:
        _, moves, cells = heappop(queue)
        if cells == tuple(r.shelter for r in regions):
            return moves
        if cells in seen:
            continue
        seen.add(cells)
        for move in DIR:
            nxt = tuple(r.step(c, move) for r, c in zip(regions, cells))
            if nxt not in seen:
                heuristic: int = max(r.distances[c] for r, c in zip(regions, nxt))
                heappush(queue, (moves + 1 + heuristic, moves + 1, nxt))
    raise RuntimeError

def solve_chunk(chunk: str, level: int) -> int:
    world = np.array([list(line) for line in chunk.split("\n")])
    walls = np.flatnonzero((world == "#").all(axis=0))
    parts = [world[1:-1, a + 1:b] for a, b in zip(walls, walls[1:])]
    regions = [Region(p) for p in parts]
    return solve_multi(regions) if level else sum(r.distances[START] for r in regions)


@pytest.mark.data('''###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################''', 48384, 11424)
def test_10(data: list[str], level: int) -> int:
    # forkserver (the 3.14 default) re-imports networkx in every worker; fork shares it
    with multiprocessing.get_context("fork").Pool() as pool:
        return int(np.prod(pool.starmap(solve_chunk, [(chunk, level) for chunk in data])))