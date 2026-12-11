import pytest

from game.field import Field

ROWS = [
    ".....",
    ".....",
    "..#..",
    "#####",
    "XXXXX",
]


def make_field() -> Field:
    return Field.from_rows(ROWS)


def test_field_size_and_rows_round_trip() -> None:
    field = make_field()
    assert field.width == 5
    assert field.height == 5
    assert field.to_rows() == ROWS


def test_rows_of_different_length_are_rejected() -> None:
    with pytest.raises(ValueError):
        Field.from_rows(["...", ".."])


def test_unknown_symbol_error_names_the_row() -> None:
    with pytest.raises(ValueError, match="Рядок 2"):
        Field.from_rows(["...", ".Z."])


def test_bounds_check() -> None:
    field = make_field()
    assert field.in_bounds(0, 0)
    assert field.in_bounds(4, 4)
    assert not field.in_bounds(5, 0)
    assert not field.in_bounds(0, -1)
    with pytest.raises(IndexError):
        field.tile_at(10, 10)


def test_neighbors_are_only_passable_cells() -> None:
    field = make_field()
    assert sorted(field.get_neighbors(2, 1)) == [(1, 1), (2, 0), (3, 1)]


def test_neighbors_generator_gives_one_cell_at_a_time() -> None:
    field = make_field()
    neighbors = field.get_neighbors(2, 1)
    assert next(neighbors) == (3, 1)
    assert next(neighbors) == (1, 1)


def test_drop_falls_until_ground() -> None:
    field = make_field()
    assert field.drop(0, 0) == 2
    assert field.drop(2, 0) == 1


def test_drop_stops_on_other_worm() -> None:
    field = make_field()
    assert field.drop(0, 0, blocked=[(0, 2)]) == 1


def test_explosion_destroys_dirt_but_not_concrete() -> None:
    field = make_field()
    destroyed = field.explode(2, 3)
    assert destroyed == 4
    assert field.to_rows() == [
        ".....",
        ".....",
        ".....",
        "#...#",
        "XXXXX",
    ]
