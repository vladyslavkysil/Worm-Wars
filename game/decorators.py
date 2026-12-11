import functools
from collections.abc import Callable
from typing import TYPE_CHECKING, Concatenate, ParamSpec, TypeVar

from game.exceptions import InvalidMoveError

if TYPE_CHECKING:
    from game.engine import Game

P = ParamSpec("P")
R = TypeVar("R")


def requires_running(
    method: Callable[Concatenate["Game", P], R],
) -> Callable[Concatenate["Game", P], R]:
    @functools.wraps(method)
    def wrapper(game: "Game", /, *args: P.args, **kwargs: P.kwargs) -> R:
        if game.is_over:
            raise InvalidMoveError("Гру вже завершено")
        return method(game, *args, **kwargs)

    return wrapper
