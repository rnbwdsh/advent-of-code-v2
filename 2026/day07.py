 from typing import List

import pytest


@pytest.mark.data('1234,4567', 6, None)
def test_07(data: List[str], level):
    return 0
