from math import isqrt
from typing import List, Dict

import networkx as nx
import pytest
import z3

from point import Point


def grid_coordinates(g: nx.Graph) -> dict[int, Point]:
    n = isqrt(len(g)) - 1
    corners = [light for light, degree in g.degree() if degree == 2]
    assert len(corners) == 4, "not a square grid"
    from_corner = nx.single_source_shortest_path_length(g, corners[0])
    axis_a, axis_b = (c for c in corners if from_corner[c] == n)
    from_a = nx.single_source_shortest_path_length(g, axis_a)
    from_b = nx.single_source_shortest_path_length(g, axis_b)
    return {light: Point((d + n - from_a[light]) // 2,  (d + n - from_b[light]) // 2) for light, d in from_corner.items()}


def place(pos: Dict[int, Point], anchors: Dict[int, Point], wanted: int) -> Point:
    """Find the grid mapping (a*x + tx, b*y + ty) that lights 1, 2 and 3 pin down."""
    a, b, tx, ty, px, py = z3.Ints("a b tx ty px py")
    for flip in (True, False):
        s = z3.Solver()
        for light, (target_x, target_y) in anchors.items():
            x, y = (pos[light] if flip else pos[light][::-1])
            s.add(a * x + tx == target_x)
            s.add(b * y + ty == target_y)
        wx, wy = pos[wanted] if flip else pos[wanted][::-1]
        s.add(px == a * wx + tx)
        s.add(py == b * wy + ty)
        if s.check() == z3.sat:
            return Point(s.model()[px].as_long(), s.model()[py].as_long())
    assert False, "lights 1, 2 and 3 do not pin down a grid mapping"


@pytest.mark.data('7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3', 6, None)
def test_06(data: List[str], level):
    g = nx.Graph()
    for line in data:
        light1, wired_to = line.split("-")
        for other in wired_to.split(","):
            g.add_edge(int(light1), int(other))
    coords = grid_coordinates(g)

    n = isqrt(len(coords)) // 2
    if not level:
        return next(light for light, pos in coords.items() if pos == Point(n, n))

    pos = place(coords, anchors={1: Point(47, 30), 2: Point(29, 59), 3: Point(56, 35)}, wanted=2026)
    return f"{pos[0]},{pos[1]}"
