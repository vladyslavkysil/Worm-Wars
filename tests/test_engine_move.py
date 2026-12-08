import pytest

from game.engine import Game
from game.entities import Worm
from game.exceptions import InvalidMoveError
from game.field import Field

ROWS = [
    "........",
    "........",
    "....#...",
    "....#...",
    "########",
    "XXXXXXXX",
]


STEP_ROWS = [
    "........",
    "........",
    "........",
    "....#...",
    "########",
    "XXXXXXXX",
]


def make_game(x1: int, y1: int = 3, rows: list[str] = ROWS) -> Game:
    field = Field.from_rows(rows)
    return Game(field, [Worm(1, x1, y1), Worm(2, 7, 3)], "Тест")


def test_new_game_starts_with_player_one() -> None:
    game = make_game(1)
    assert game.turn == 1
    assert game.active_pid == 1
    assert not game.is_over
    assert game.winner is None


def test_move_right_passes_turn_to_player_two() -> None:
    game = make_game(1)
    result = game.move(1)
    assert result.start == (1, 3)
    assert result.end == (2, 3)
    assert not result.climbed
    assert game.turn == 2
    assert game.active_pid == 2


def test_worm_climbs_one_cell_step() -> None:
    game = make_game(3, rows=STEP_ROWS)
    result = game.move(1)
    assert result.climbed
    assert result.end == (4, 2)


def test_wall_of_two_cells_blocks_move_and_keeps_turn() -> None:
    game = make_game(3)
    with pytest.raises(InvalidMoveError, match="височина"):
        game.move(1)
    assert game.worms[1].position == (3, 3)
    assert game.turn == 1


def test_cannot_walk_out_of_map() -> None:
    game = make_game(0)
    with pytest.raises(InvalidMoveError, match="межі"):
        game.move(-1)
    assert game.turn == 1


def test_move_only_by_one_cell() -> None:
    game = make_game(1)
    with pytest.raises(InvalidMoveError):
        game.move(2)


def test_worm_falls_down_after_step_off_ledge() -> None:
    game = make_game(4, y1=1)
    result = game.move(1)
    assert result.end == (5, 3)


def test_surrender_ends_game_and_blocks_moves() -> None:
    game = make_game(1)
    loser = game.surrender()
    assert loser.pid == 1
    assert game.is_over
    assert game.winner is game.worms[2]
    assert not game.is_draw
    with pytest.raises(InvalidMoveError, match="завершено"):
        game.move(1)
