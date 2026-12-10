from collections.abc import Callable

import pytest

from game.engine import Game
from game.entities import Worm
from game.exceptions import InvalidMoveError
from game.field import Field

HILL_ROWS = [
    "........",
    "........",
    "........",
    "....#...",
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


def make_game(rows: list[str], first: Worm, second: Worm) -> Game:
    return Game(Field.from_rows(rows), [first, second], "Тест")


def finished_game() -> Game:
    game = make_game(HILL_ROWS, Worm(1, 1, 3), Worm(2, 4, 2, hp=40))
    game.fire(0, 1.5)
    return game


def test_direct_hit_kills_enemy_and_shooter_wins() -> None:
    game = finished_game()
    assert game.worms[2].hp == 0
    assert game.is_over
    assert not game.is_draw
    assert game.winner is game.worms[1]
    assert game.turn == 1


def test_enemy_with_hp_left_keeps_game_running() -> None:
    game = make_game(HILL_ROWS, Worm(1, 1, 3), Worm(2, 4, 2, hp=43))
    game.fire(0, 1.5)
    assert game.worms[2].hp == 1
    assert not game.is_over
    assert game.winner is None
    assert game.turn == 2


def test_both_worms_dead_is_draw() -> None:
    game = make_game(PIT_ROWS, Worm(1, 1, 4, hp=40), Worm(2, 3, 3, hp=40))
    game.fire(-30, 1.5)
    assert game.is_over
    assert game.is_draw
    assert game.winner is None


def test_second_player_surrender_gives_win_to_first() -> None:
    game = make_game(HILL_ROWS, Worm(1, 1, 3), Worm(2, 6, 3))
    game.move(-1)
    loser = game.surrender()
    assert loser.pid == 2
    assert game.winner is game.worms[1]


@pytest.mark.parametrize(
    "action",
    [
        lambda game: game.move(1),
        lambda game: game.fire(45, 2.0),
        lambda game: game.surrender(),
    ],
    ids=["move", "fire", "surrender"],
)
def test_no_actions_after_game_over(action: Callable[[Game], object]) -> None:
    game = finished_game()
    with pytest.raises(InvalidMoveError, match="завершено"):
        action(game)
    assert game.turn == 1
