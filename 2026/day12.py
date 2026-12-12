from itertools import combinations, product
from math import inf
from typing import NamedTuple

import networkx as nx
import numpy as np
import pytest

from parsers import parse_array, parse_line
from point import DIR, L, Point, R


class Device(NamedTuple):
    terms: list[tuple[Point, int]]
    distances: list[list[int | float]]

    def prune(self: Device) -> Device:
        keep = [i for i, row in enumerate(self.distances) if any(d < inf for j, d in enumerate(row) if i != j)]
        return Device([self.terms[i] for i in keep], [[self.distances[i][j] for j in keep] for i in keep])


def tile_device(tile: np.ndarray) -> Device:
    mid = len(tile) // 2
    doors = [Point(mid, mid) + d * mid for d in DIR]
    graph = nx.grid_2d_graph(*tile.shape)
    graph.remove_nodes_from(map(tuple, np.argwhere(tile == "#")))
    paths = [nx.single_source_shortest_path_length(graph, door) for door in doors]
    return Device([(d, 0) for d in DIR], [[path.get(end, inf) for end in doors] for path in paths]).prune()


def assemble(rec: list[str], devices: dict[str, Device], side_len: int) -> Device:
    size = len(rec)
    graph = nx.Graph()
    ports = []
    for i, j in product(range(size), repeat=2):
        p = Point(i, j)
        terms, distances = devices[rec[i][j]]
        for a, b in combinations(range(len(terms)), 2):
            if distances[a][b] < inf:
                graph.add_edge((i, j, a), (i, j, b), weight=distances[a][b])
        for d in DIR:
            ni, nj = p + d
            if not (0 <= ni < size and 0 <= nj < size):
                continue
            here = {pos: ti for ti, (s, pos) in enumerate(terms) if s == d}
            there = {pos: ti for ti, (s, pos) in enumerate(devices[rec[ni][nj]][0]) if s == d.opposite}
            for pos in here.keys() & there.keys():
                graph.add_edge((i, j, here[pos]), (ni, nj, there[pos]), weight=1)
        for ti, (d, pos) in enumerate(terms):
            n = p + d
            if not (0 <= n[0] < size and 0 <= n[1] < size):
                offset = i if d[0] == 0 else j
                ports.append(((i, j, ti), (d, offset * side_len + pos)))

    sources = [node for node, _ in ports]
    paths = [nx.single_source_dijkstra_path_length(graph, source, weight="weight") for source in sources]
    return Device([label for _, label in ports], [[path.get(dst, inf) for dst in sources] for path in paths]).prune()


@pytest.mark.data('''Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##''', 19472200, None)
def test_12(data: str, level_a: int) -> int:
    rooms = {}
    for chunk in data.strip().split("\n\n\n"):
        header, rec, tile = chunk.split("\n\n")
        rooms[header.split('"')[1]] = parse_line(rec), parse_array(tile)
    size = len(rooms["T"][0])
    # B_0 is the mundane tile; unroll B_1 ... B_9 bottom-up, reducing each level.
    devices = {name: tile_device(tile) for name, (_, tile) in rooms.items()}
    for depth in range(9):
        devices = {name: assemble(rec, devices, size ** depth) for name, (rec, _) in rooms.items()}
    terms, distances = devices["T"]
    return min(distances[i][j] for i, (a, _) in enumerate(terms) for j, (b, _) in enumerate(terms) if a == L and b == R)
