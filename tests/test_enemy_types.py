import random
from collections import Counter

import pygame
import pytest

from emberwatch.enemy import Enemy
from emberwatch.enemy_types import ASHLING, CINDERHULK, ENEMY_TYPES, FLITTER, MAX_ENEMY_RADIUS
from emberwatch.spawner import Spawner

SCREEN = (960, 540)


def test_enemy_takes_stats_from_its_kind():
    e = Enemy(0, 0, kind=CINDERHULK)
    assert (e.hp, e.speed, e.radius, e.damage) == (
        CINDERHULK.hp, CINDERHULK.speed, CINDERHULK.radius, CINDERHULK.damage)


def test_hp_scale_makes_enemies_tougher_but_never_zero():
    assert Enemy(0, 0, kind=ASHLING, hp_scale=2.0).hp == ASHLING.hp * 2
    assert Enemy(0, 0, kind=FLITTER, hp_scale=0.1).hp == 1


def test_max_radius_covers_every_type():
    assert MAX_ENEMY_RADIUS == max(t.radius for t in ENEMY_TYPES)


@pytest.mark.parametrize("elapsed, expected", [
    (0, {"ashling"}),
    (FLITTER.unlock_time, {"ashling", "flitter"}),
    (CINDERHULK.unlock_time + 1, {"ashling", "flitter", "cinderhulk"}),
])
def test_types_unlock_over_time(elapsed, expected):
    sp = Spawner(SCREEN, random.Random(0))
    sp.elapsed = elapsed
    assert {t.key for t in sp.available_types()} == expected
    picked = {sp.choose_type().key for _ in range(300)}
    assert picked == expected


def test_weights_control_how_common_each_type_is():
    sp = Spawner(SCREEN, random.Random(1))
    sp.elapsed = 999
    counts = Counter(sp.choose_type().key for _ in range(6000))
    total_w = sum(t.weight for t in ENEMY_TYPES)
    for t in ENEMY_TYPES:
        assert counts[t.key] / 6000 == pytest.approx(t.weight / total_w, abs=0.03)


def test_spawned_enemies_get_tougher_over_time():
    sp = Spawner(SCREEN, random.Random(2), interval_start=0.1, interval_min=0.1)
    enemies = []
    sp.update(0.1, pygame.Vector2(0, 0), enemies)
    early = enemies[-1]
    sp.elapsed = 360                                  # 6 分鐘：血量 3 倍
    sp.update(0.1, pygame.Vector2(0, 0), enemies)
    late = enemies[-1]
    assert late.hp / late.kind.hp > early.hp / early.kind.hp
