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


def place(coords: Dict[int, Point], anchors: Dict[int, Point], wanted: int) -> Point:
    """Find the grid mapping (a*x + b*y + tx, c*x + d*y + ty) that lights 1, 2 and 3 pin down."""
    a, b, c, d, tx, ty, px, py = z3.Ints("a b c d tx ty px py")
    s = z3.Solver()
    s.add(z3.Abs(a) + z3.Abs(b) == 1)
    s.add(z3.Abs(c) + z3.Abs(d) == 1)
    s.add(a * c + b * d == 0)  # each row is a signed axis
    for light, (target_x, target_y) in anchors.items():
        x, y = coords[light]
        s.add(a * x + b * y + tx == target_x)
        s.add(c * x + d * y + ty == target_y)
    wx, wy = coords[wanted]
    s.add(px == a * wx + b * wy + tx)
    s.add(py == c * wx + d * wy + ty)
    assert s.check() == z3.sat, "lights 1, 2 and 3 do not pin down a grid mapping"
    return Point(s.model()[px].as_long(), s.model()[py].as_long())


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
