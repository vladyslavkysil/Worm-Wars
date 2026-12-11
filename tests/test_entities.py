from game.entities import Projectile, Worm


def test_new_worm_has_full_hp() -> None:
    worm = Worm(1, 5, 3)
    assert worm.hp == Worm.MAX_HP
    assert worm.is_alive()
    assert worm.symbol == "1"
    assert worm.name == "Гравець 1"


def test_take_damage_reduces_hp() -> None:
    worm = Worm(1, 0, 0)
    lost = worm.take_damage(30)
    assert lost == 30
    assert worm.hp == 70


def test_hp_never_goes_below_zero() -> None:
    worm = Worm(2, 0, 0, hp=20)
    lost = worm.take_damage(50)
    assert lost == 20
    assert worm.hp == 0
    assert not worm.is_alive()


def test_negative_damage_does_not_heal() -> None:
    worm = Worm(1, 0, 0, hp=40)
    assert worm.take_damage(-10) == 0
    assert worm.hp == 40


def test_worm_occupies_only_its_cell() -> None:
    worm = Worm(1, 4, 7)
    assert worm.position == (4, 7)
    assert worm.occupies(4, 7)
    assert not worm.occupies(5, 7)


def test_projectile_step_applies_gravity_and_wind() -> None:
    shot = Projectile(0.0, 0.0, 2.0, -1.0)
    assert shot.step(gravity=0.5, wind=0.25) == (2, -1)
    assert shot.vx == 2.25
    assert shot.vy == -0.5


def test_projectile_does_not_block_anything() -> None:
    shot = Projectile(1.0, 1.0, 0.0, 0.0)
    assert not shot.blocks_move()
    assert not shot.stops_shot()
    assert Worm(1, 0, 0).blocks_move()


def test_hp_setter_keeps_value_in_range() -> None:
    worm = Worm(1, 0, 0)
    worm.hp = -5
    assert worm.hp == 0
    worm.hp = 500
    assert worm.hp == Worm.MAX_HP
    assert Worm(2, 0, 0, hp=500).hp == Worm.MAX_HP


def test_velocity_is_static_method() -> None:
    assert Projectile.velocity(0, 2, 1) == (2, 0)
    vx, vy = Projectile.velocity(90, 3, -1)
    assert abs(vx) < 1e-9
    assert vy == -3
