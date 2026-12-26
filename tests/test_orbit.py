import math
import random

import pygame
import pytest

from emberwatch import settings
from emberwatch.enemy import Enemy
from emberwatch.orbit import OrbitWeapon
from emberwatch.spatial_grid import SpatialGrid
from emberwatch.upgrades import UPGRADES


def grid_with(*enemies):
    g = SpatialGrid(settings.GRID_CELL_SIZE)
    g.rebuild(enemies)
    return g


def test_inactive_until_first_level():
    w = OrbitWeapon()
    e = Enemy(settings.ORBIT_RADIUS, 0)
    assert w.count == 0 and w.update(0.1, (0, 0), grid_with(e)) == 0
    assert e.hp == e.kind.hp


@pytest.mark.parametrize("level, count", [(1, 2), (2, 3), (4, 5)])
def test_orbs_are_evenly_spaced_on_the_circle(level, count):
    w = OrbitWeapon()
    w.level = level
    pos = w.orb_positions((100, 50))
    assert len(pos) == count
    for p in pos:
        assert p.distance_to((100, 50)) == pytest.approx(w.radius)
    # 相鄰兩隻之間的角度都是 360° / 隻數
    angles = sorted(math.degrees(math.atan2(p.y - 50, p.x - 100)) % 360 for p in pos)
    gaps = [(b - a) for a, b in zip(angles, angles[1:] + [angles[0] + 360])]
    assert all(g == pytest.approx(360 / count) for g in gaps)


def test_orbs_rotate_over_time():
    w = OrbitWeapon()
    w.level = 1
    before = w.orb_positions((0, 0))[0]
    w.update(0.25, (0, 0), grid_with())
    after = w.orb_positions((0, 0))[0]
    assert before.angle_to(after) == pytest.approx(math.degrees(w.speed * 0.25), abs=0.01)


def test_orb_damages_touching_enemy_with_cooldown():
    w = OrbitWeapon()
    w.level = 1
    e = Enemy(settings.ORBIT_RADIUS, 0)           # 正好在第一隻螢火蟲的位置
    e.hp = 10
    g = grid_with(e)
    assert w.update(0.001, (0, 0), g) == 1 and e.hp == 9
    assert w.update(0.001, (0, 0), g) == 0 and e.hp == 9     # 冷卻中
    e.update(settings.ORBIT_HIT_COOLDOWN, e.pos)               # 冷卻結束（站著不動）
    w.time = 0
    assert w.update(0.0, (0, 0), g) == 1 and e.hp == 8


def test_orb_hits_many_enemies_at_once():
    w = OrbitWeapon()
    w.level = 3                                    # 4 隻
    enemies = [Enemy(*p) for p in w.orb_positions((0, 0))]
    assert w.update(0.0, (0, 0), grid_with(*enemies)) == 4


def test_wardfly_and_hearth_upgrades(pygame_ready):
    from emberwatch.game import Game
    g = Game(pygame.Surface((320, 240)), rng=random.Random(0))
    by_key = {u.key: u for u in UPGRADES}
    by_key["wardfly"].apply(g)
    assert g.orbit.count == 2
    by_key["wardfly"].apply(g)
    assert g.orbit.count == 3
    g.player.hp = 50
    by_key["hearth"].apply(g)
    assert g.player.max_hp == settings.PLAYER_MAX_HP + 20 and g.player.hp == 80
