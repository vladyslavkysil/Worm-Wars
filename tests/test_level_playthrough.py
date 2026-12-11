from pathlib import Path

from game.engine import Game
from game.levels import load_level

DUEL_FILE = Path(__file__).parent / "levels" / "duel.txt"

SHOTS = [(0, 1.8), (45, 4.5), (-20, 1.8), (45, 4.5), (-20, 1.8)]


def test_duel_played_to_victory() -> None:
    level = load_level(DUEL_FILE)
    assert level.name == "Дуель"
    game = Game.from_level(level)

    for angle, power in SHOTS:
        assert not game.is_over
        game.fire(angle, power)

    assert game.is_over
    winner = game.winner
    assert winner is not None
    assert winner.pid == 1
    assert winner.position == (1, 4)
    assert winner.hp == 100
    assert game.worms[2].hp == 0
    assert game.turn == 5
