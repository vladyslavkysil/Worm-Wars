import math

import pytest

from game.engine import Game
from game.entities import Worm
from game.exceptions import InvalidMoveError
from game.field import Field

WALL_ROWS = [
    "....#...",
    "....#...",
    "....#...",
    "....#...",
    "########",
    "XXXXXXXX",
]

HILL_ROWS = [
    "........",
    "........",
    "........",
    "....#...",
    "########",
    "XXXXXXXX",
]

OPEN_ROWS = [
    "........",
    "........",
    "........",
    "........",
    "########",
    "XXXXXXXX",
]

PIT_ROWS = [
    "........",
    "........",
    "........",
    "........",
    "..###...",
    "XXXXXXXX",
]


def make_game(rows: list[str], first: tuple[int, int], second: tuple[int, int]) -> Game:
    worms = [Worm(1, *first), Worm(2, *second)]
    return Game(Field.from_rows(rows), worms, "Тест")


def test_shot_into_wall_destroys_dirt_and_passes_turn() -> None:
    game = make_game(WALL_ROWS, (1, 3), (7, 3))
    result = game.fire(0, 1.5)
    assert result.impact == (4, 2)
    assert result.trajectory == [(2, 2)]
    assert result.destroyed == 3
    assert result.damage == {}
    assert game.field.to_rows()[1:4] == ["........"] * 3
    assert game.turn == 2


def test_direct_hit_damages_enemy_and_drops_him() -> None:
    game = make_game(HILL_ROWS, (1, 3), (4, 2))
    result = game.fire(0, 1.5)
    assert result.impact == (4, 2)
    assert result.damage == {2: 42}
    assert game.worms[2].hp == 58
    assert game.worms[2].position == (4, 3)
    assert game.worms[1].hp == 100


def test_shot_out_of_map_is_a_miss() -> None:
    game = make_game(OPEN_ROWS, (1, 3), (7, 3))
    result = game.fire(45, 4.5)
    assert result.missed
    assert result.destroyed == 0
    assert game.field.to_rows() == OPEN_ROWS
    assert game.turn == 2


def test_close_explosion_hurts_shooter_too() -> None:
    game = make_game(PIT_ROWS, (1, 4), (3, 3))
    result = game.fire(-30, 1.5)
    assert result.impact == (2, 4)
    assert result.damage == {1: 42, 2: 42}
    assert game.worms[2].position == (3, 4)


@pytest.mark.parametrize("power", [1.0, 5.0])
def test_power_out_of_range_is_rejected(power: float) -> None:
    game = make_game(OPEN_ROWS, (1, 3), (7, 3))
    with pytest.raises(InvalidMoveError, match="Сила"):
        game.fire(45, power)
    assert game.turn == 1


@pytest.mark.parametrize("angle", [math.nan, math.inf])
def test_angle_must_be_a_number(angle: float) -> None:
    game = make_game(OPEN_ROWS, (1, 3), (7, 3))
    with pytest.raises(InvalidMoveError, match="числами"):
        game.fire(angle, 2.0)
    assert game.turn == 1
