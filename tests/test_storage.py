import json
from pathlib import Path
from typing import Any

import pytest

from game.engine import Game
from game.entities import Worm
from game.exceptions import SaveFormatError
from game.field import Field
from game.storage import DRAW, Record, load_game, record_from_game, save_game, save_record, top_records

ROWS = [
    "........",
    "........",
    "........",
    "....#...",
    "########",
    "XXXXXXXX",
]


def make_game() -> Game:
    return Game(Field.from_rows(ROWS), [Worm(1, 1, 3), Worm(2, 6, 3)], "Тест")


def save_data(hp: int = 100, x2: int = 6) -> dict[str, Any]:
    return {
        "version": 3,
        "level_name": "Тест",
        "level_index": None,
        "turn": 1,
        "field": ROWS,
        "players": {"1": {"x": 1, "y": 3, "hp": hp}, "2": {"x": x2, "y": 3, "hp": 100}},
    }


BAD_SAVES = [
    pytest.param('{"turn": ', "utf-8", id="битий JSON"),
    pytest.param("[1, 2, 3]", "utf-8", id="не словник"),
    pytest.param("{}", "utf-8", id="порожній словник"),
    pytest.param(json.dumps(save_data(hp=0)), "utf-8", id="HP 0"),
    pytest.param(json.dumps(save_data(hp=500)), "utf-8", id="HP 500"),
    pytest.param(json.dumps(save_data(x2=1)), "utf-8", id="одна клітинка"),
    pytest.param(json.dumps(save_data()), "utf-16", id="не UTF-8"),
]


def test_save_and_load_after_shot(tmp_path: Path) -> None:
    game = make_game()
    game.fire(0, 1.5)
    path = save_game(game, tmp_path / "savegame.json")
    loaded = load_game(path)
    assert loaded.field.to_rows() == game.field.to_rows()
    assert loaded.turn == game.turn == 2
    for pid in (1, 2):
        assert loaded.worms[pid].hp == game.worms[pid].hp
        assert loaded.worms[pid].position == game.worms[pid].position


def test_good_save_data_loads(tmp_path: Path) -> None:
    path = tmp_path / "savegame.json"
    path.write_text(json.dumps(save_data()), encoding="utf-8")
    assert load_game(path).worms[2].position == (6, 3)


@pytest.mark.parametrize(("text", "encoding"), BAD_SAVES)
def test_broken_save_raises(tmp_path: Path, text: str, encoding: str) -> None:
    path = tmp_path / "savegame.json"
    path.write_text(text, encoding=encoding)
    with pytest.raises(SaveFormatError):
        load_game(path)


def test_top_records_sorted_without_draws_and_broken_lines(tmp_path: Path) -> None:
    path = tmp_path / "scores.txt"
    slow = Record("2026-12-01 10:00", "Гравець 1", 8, "Тест", 50)
    weak = Record("2026-12-01 10:05", "Гравець 2", 5, "Тест", 30)
    strong = Record("2026-12-01 10:10", "Гравець 1", 5, "Тест", 90)
    draw = Record("2026-12-01 10:15", DRAW, 3, "Тест", 0)
    for record in (slow, weak, strong, draw):
        save_record(record, path)
    with open(path, "ab") as file:
        file.write(b"\xff\xfe broken\n")
        file.write("2026-12-01;Гравець 1;багато;Тест;10\n".encode("utf-8"))
    assert top_records(path=path) == [strong, weak, slow]


def test_no_record_after_surrender() -> None:
    game = make_game()
    game.surrender()
    assert record_from_game(game) is None


def test_records_sorted_by_turns_then_hp() -> None:
    fast_weak = Record("2026-12-01 10:00", "Гравець 1", 4, "Тест", 20)
    fast_strong = Record("2026-12-01 10:05", "Гравець 2", 4, "Тест", 80)
    slow = Record("2026-12-01 10:10", "Гравець 1", 9, "Тест", 100)
    assert fast_strong < fast_weak
    assert fast_weak < slow
    assert not slow < fast_strong
    assert sorted([slow, fast_weak, fast_strong]) == [fast_strong, fast_weak, slow]
