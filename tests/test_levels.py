import random
from pathlib import Path

import pytest

from game.exceptions import LevelFormatError
from game.levels import load_catalog, load_level, make_random_level

HEADER = "name: Тест\nspawn1: 1\nspawn2: 8\n---\n"
MAP = "..........\n..........\n..........\n##########\nXXXXXXXXXX\n"
GOOD_LEVEL = HEADER + MAP

BAD_LEVELS = [
    pytest.param(HEADER, "utf-8", id="немає карти"),
    pytest.param(HEADER + ".........\n" + MAP, "utf-8", id="різна довжина рядків"),
    pytest.param(HEADER + "....?.....\n" + MAP, "utf-8", id="невідомий символ"),
    pytest.param("spawn2: 8\n---\n" + MAP, "utf-8", id="немає spawn1"),
    pytest.param("spawn1: abc\nspawn2: 8\n---\n" + MAP, "utf-8", id="spawn1 не число"),
    pytest.param("spawn1: 1\nspawn2: 20\n---\n" + MAP, "utf-8", id="spawn за картою"),
    pytest.param(HEADER + ".#........\n" + MAP, "utf-8", id="гравець у землі"),
    pytest.param(
        HEADER + ".....#....\n.....#....\n.....#....\n##########\nXXXXXXXXXX\n",
        "utf-8",
        id="стіна між гравцями",
    ),
    pytest.param(GOOD_LEVEL, "utf-16", id="не UTF-8"),
]

BAD_CATALOGS = [
    pytest.param('{"levels": [', "utf-8", id="битий JSON"),
    pytest.param('{"maps": []}', "utf-8", id="немає levels"),
    pytest.param('{"levels": [{"file": 1, "title": "А"}]}', "utf-8", id="file не рядок"),
    pytest.param('{"levels": []}', "utf-16", id="не UTF-8"),
]


def test_good_level_loads(tmp_path: Path) -> None:
    path = tmp_path / "good.txt"
    path.write_text(GOOD_LEVEL, encoding="utf-8")
    level = load_level(path)
    assert level.name == "Тест"
    assert level.spawns == (1, 8)


@pytest.mark.parametrize(("text", "encoding"), BAD_LEVELS)
def test_broken_level_raises(tmp_path: Path, text: str, encoding: str) -> None:
    path = tmp_path / "bad.txt"
    path.write_text(text, encoding=encoding)
    with pytest.raises(LevelFormatError):
        load_level(path)


def test_level_with_bom_loads(tmp_path: Path) -> None:
    path = tmp_path / "bom.txt"
    path.write_text(GOOD_LEVEL, encoding="utf-8-sig")
    assert load_level(path).name == "Тест"


@pytest.mark.parametrize(("text", "encoding"), BAD_CATALOGS)
def test_broken_catalog_raises(tmp_path: Path, text: str, encoding: str) -> None:
    path = tmp_path / "levels.json"
    path.write_text(text, encoding=encoding)
    with pytest.raises(LevelFormatError):
        load_catalog(path)


def test_random_level_same_seed_same_map() -> None:
    first = make_random_level(rng=random.Random(42))
    second = make_random_level(rng=random.Random(42))
    assert first.field.to_rows() == second.field.to_rows()
