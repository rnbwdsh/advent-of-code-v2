import pytest


def consistency_check(line: str, chunk_len: int) -> bool:
    line += "?" * (chunk_len - (len(line) % chunk_len))
    chunks = [line[i:i + chunk_len] for i in range(0, len(line), chunk_len)]
    chars_per_chunk = ({chunks[chunk_id][i] for chunk_id in range(len(chunks))} for i in range(len(chunks[0])))
    return not any(len(cp - set("?")) > 1 for cp in chars_per_chunk)


# noinspection PyTypeChecker
@pytest.mark.data('rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n?y??v?or\n????r?o\n??\n?????\n?r??v?r', 31, 16)
def test_04(data: list[str], level: int) -> int:
    return sum(next(min_len for min_len in range(1, len(line) + 1)
                    if consistency_check(line, min_len))
               for line in (["".join(data)] if level else data))

