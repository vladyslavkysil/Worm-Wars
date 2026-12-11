import pytest

from game.field import Field

ROWS = [
    "...",
    ".#.",
    "###",
    "XXX",
]


def make_field() -> Field:
    return Field.from_rows(ROWS)


def test_len_is_number_of_cells() -> None:
    assert len(make_field()) == 12


def test_for_gives_all_cells_row_by_row() -> None:
    cells = list(make_field())
    assert len(cells) == 12
    assert cells[:4] == [(0, 0), (1, 0), (2, 0), (0, 1)]
    assert cells[-1] == (2, 3)


@pytest.mark.parametrize(
    ("item", "expected"),
    [
        pytest.param((0, 0), True, id="лівий верхній кут"),
        pytest.param((2, 3), True, id="правий нижній кут"),
        pytest.param((3, 0), False, id="правіше за поле"),
        pytest.param((0, -1), False, id="вище за поле"),
        pytest.param("ab", False, id="рядок"),
        pytest.param((1, 2, 3), False, id="три числа"),
        pytest.param((1.0, 1), False, id="не ціле число"),
    ],
)
def test_in_checks_coordinates(item: object, expected: bool) -> None:
    assert (item in make_field()) is expected


def test_index_gives_tile() -> None:
    field = make_field()
    assert field[1, 1].char == "#"
    assert field[0, 0].char == "."
    assert field[2, 3].char == "X"


@pytest.mark.parametrize("cell", [(3, 0), (0, 4), (-1, 0)])
def test_index_outside_raises(cell: tuple[int, int]) -> None:
    with pytest.raises(IndexError):
        make_field()[cell]


def test_slice_gives_copies_of_rows() -> None:
    field = make_field()
    rows = field[1:3]
    assert ["".join(tile.char for tile in row) for row in rows] == [".#.", "###"]
    rows[0][0] = field[2, 3]
    rows.clear()
    assert field.to_rows() == ROWS


@pytest.mark.parametrize("corner", [(0, 0), (2, 3)])
def test_explosion_in_corner_does_not_crash(corner: tuple[int, int]) -> None:
    field = make_field()
    field.explode(*corner)
    assert field.to_rows()[3] == "XXX"


def test_explosion_at_top_does_not_touch_bottom_rows() -> None:
    field = make_field()
    assert field.explode(1, 0) == 1
    assert field.to_rows() == ["...", "...", "###", "XXX"]
