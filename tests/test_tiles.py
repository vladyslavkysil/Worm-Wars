import pytest

from game.tiles import Air, Concrete, Dirt, tile_from_char


def test_air_is_passable_and_does_not_stop_shot() -> None:
    air = Air()
    assert air.is_passable()
    assert not air.stops_shot()


def test_dirt_blocks_movement_and_shots() -> None:
    dirt = Dirt()
    assert not dirt.is_passable()
    assert dirt.stops_shot()


def test_dirt_turns_into_air_after_explosion() -> None:
    assert isinstance(Dirt().on_explosion(), Air)


def test_concrete_survives_explosion() -> None:
    concrete = Concrete()
    assert concrete.on_explosion() is concrete


@pytest.mark.parametrize(
    "char, tile_class",
    [(".", Air), ("#", Dirt), ("X", Concrete)],
)
def test_tile_from_char_creates_right_tile(char: str, tile_class: type) -> None:
    tile = tile_from_char(char)
    assert isinstance(tile, tile_class)
    assert str(tile) == char


def test_tile_from_char_rejects_unknown_symbol() -> None:
    with pytest.raises(ValueError):
        tile_from_char("Z")


def test_repr_shows_class_name() -> None:
    assert repr(Dirt()) == "Dirt()"
