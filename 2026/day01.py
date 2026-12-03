from typing import List
from collections import Counter
from functools import reduce

import pytest


@pytest.mark.data('57\n57\n55\n57\n76\n78\n57\n45\n43\n78\n43\n76\n43\n78\n57\n45\n57\n76\n43\n43\n76', 186276, 193050)
def test_01(data: List[int], level):
    cnt = Counter(data).most_common()
    s = cnt[-3:] if level else cnt[:3]
    return reduce(lambda x, y: x*y[0], s, 1)