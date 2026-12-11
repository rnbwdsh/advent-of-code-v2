from functools import reduce
from typing import List

import pytest


def clip(ranges, lo, hi):
    return [[max(a, lo), min(b, hi)] for a, b in ranges if a <= hi and b >= lo]


def merge(ranges):
    merged = []
    for lo, hi in sorted(ranges):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return merged


def parse(line):
    body, _, condition = line[6:].partition(" if ")
    left, op, right = body.split(" ")
    op_plus = op == "+"
    value = int(right) if op_plus else int(left)
    bigger, threshold = None, None
    if condition:
        _, comparison, threshold = condition.split(" ")
        bigger, threshold = comparison == ">", int(threshold)
    return op_plus, value, bigger, threshold


def forward(acc, instruction):
    op_plus, value, bigger, threshold = instruction
    if threshold is not None and not (acc > threshold if bigger else acc < threshold):
        return acc
    return acc + value if op_plus else value - acc


def backward(r, instruction):
    op_plus, value, bigger, threshold = instruction
    moved = [[lo - value, hi - value] if op_plus else[value - hi, value - lo] for lo, hi in r]
    if threshold is None:
        return moved
    if bigger:
        return merge(clip(moved, threshold + 1, float("inf")) + clip(r, -float("inf"), threshold))
    return merge(clip(moved, -float("inf"), threshold - 1) + clip(r, threshold, float("inf")))


@pytest.mark.data('''acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359''', 3545, 40)
def test_11(data: List[str], level):
    program = [parse(line) for line in data]
    if level:
        ranges = reduce(backward, reversed(program), [[2026, 2026]])
        return sum(hi - lo + 1 for lo, hi in ranges)
    return reduce(forward, program, 2026)
