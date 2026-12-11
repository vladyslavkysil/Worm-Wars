import pytest

from game.engine import Game
from game.entities import Worm
from game.exceptions import InvalidMoveError
from game.field import Field


def make_game(field: Field, x: int) -> Game:
    return Game(field, [Worm(1, x, field.drop(x, 0)), Worm(2, 7, 3)], "Тест")


@pytest.mark.parametrize(
    ("x", "dx", "end", "climbed"),
    [
        pytest.param(3, 1, (4, 3), False, id="звичайний крок вправо"),
        pytest.param(3, -1, (2, 2), True, id="на сходинку вліво"),
        pytest.param(1, 1, (2, 2), True, id="на сходинку вправо"),
        pytest.param(1, -1, (0, 3), False, id="звичайний крок вліво"),
    ],
)
def test_move_on_small_field(small_field: Field, x: int, dx: int, end: tuple[int, int], climbed: bool) -> None:
    game = make_game(small_field, x)
    result = game.move(dx)
    assert result.end == end
    assert result.climbed == climbed
    assert game.worms[1].position == end
    assert game.turn == 2


@pytest.mark.parametrize(
    ("x", "dx", "message"),
    [
        pytest.param(5, 1, "височина", id="стіна у дві клітинки"),
        pytest.param(0, -1, "межі", id="край карти"),
    ],
)
def test_bad_move_keeps_turn(small_field: Field, x: int, dx: int, message: str) -> None:
    game = make_game(small_field, x)
    start = game.worms[1].position
    with pytest.raises(InvalidMoveError, match=message):
        game.move(dx)
    assert game.worms[1].position == start
    assert game.turn == 1
