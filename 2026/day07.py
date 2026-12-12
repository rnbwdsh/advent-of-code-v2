from collections.abc import Iterator

import pytest
from sympy import Expr, linsolve, symbols

from point import Point


@pytest.mark.data('''A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B''', "10185,13797", None)
def test_07(data: list[str], level: int) -> str:
    def line_equations(line: str) -> Iterator[Expr | Point]:
        for magic in [" is at ", " is between ", " is ", " from ", " and "]:
            line = line.replace(magic, " ")
        (vx, vy), *rest = [Point(*map(int, t.split(","))) if "," in t else
                           symbols(f"{t}_x {t}_y") for t in line.split()]
        match rest:
            case [Point() as pos]:
                yield vx - pos[0]
                yield vy - pos[1]
            case [Point() as pos, (tx, ty)]:
                yield vx - tx - pos[0]
                yield vy - ty - pos[1]
            case [(ax, ay), (bx, by)]:
                yield 2 * vx - ax - bx
                yield 2 * vy - ay - by

    # linsolve treats each expression as == 0
    equations = [eq for line in data for eq in line_equations(line)]
    target = "X" if level else "SHOVEL"
    tx, ty = symbols(f"{target}_x {target}_y")
    variables = [tx, ty] + sorted({s for eq in equations for s in eq.free_symbols} - {tx, ty}, key=str)
    solutions = linsolve(equations, variables)
    x, y, *_ = next(iter(solutions))
    return str(Point(int(x), int(y)))
