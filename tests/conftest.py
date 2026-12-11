import pytest

from game.field import Field

SMALL_ROWS = [
    "........",
    "........",
    "......#.",
    "..#...#.",
    "########",
    "XXXXXXXX",
]


@pytest.fixture
def small_field() -> Field:
    return Field.from_rows(SMALL_ROWS)
