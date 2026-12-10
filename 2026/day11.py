from functools import cache
from heapq import heappop, heappush
from typing import List

import networkx as nx
import numpy as np
import pytest

from point import DIR, Point

@pytest.mark.data('''data''', 48384, 11424)
def test_11(data: List[str], level):
    return 123