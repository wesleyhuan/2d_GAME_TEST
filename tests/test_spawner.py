import random

import pygame
import pytest

from emberwatch.spawner import Spawner, random_offscreen_position

SCREEN = (960, 540)


def is_on_screen(pos, view_center, screen_size):
    half = pygame.Vector2(screen_size) / 2
    return (abs(pos.x - view_center.x) <= half.x and
            abs(pos.y - view_center.y) <= half.y)


@pytest.mark.parametrize("center", [(0, 0), (12345, -678)])
def test_spawn_positions_are_always_off_screen(center):
    rng = random.Random(1)
    center = pygame.Vector2(center)
    for _ in range(2000):
        pos = random_offscreen_position(center, SCREEN, margin=20, rng=rng)
        assert not is_on_screen(pos, center, SCREEN)


def test_spawn_positions_surround_the_player():
    """四個方向都要有敵人來，不能只從某一邊出現。"""
    rng = random.Random(2)
    center = pygame.Vector2(0, 0)
    sides = set()
    for _ in range(200):
        p = random_offscreen_position(center, SCREEN, 20, rng)
        sides.add(("L" if p.x < 0 else "R", "U" if p.y < 0 else "D"))
    assert sides == {("L", "U"), ("L", "D"), ("R", "U"), ("R", "D")}


def test_spawns_one_per_interval():
    sp = Spawner(SCREEN, random.Random(0), interval_start=1.0, interval_min=1.0)
    enemies = []
    for _ in range(600):                       # 10 秒，每秒 60 幀
        sp.update(1 / 60, pygame.Vector2(0, 0), enemies)
    assert len(enemies) == pytest.approx(10, abs=1)


def test_big_dt_catches_up():
    sp = Spawner(SCREEN, random.Random(0), interval_start=0.5, interval_min=0.5)
    enemies = []
    new = sp.update(2.0, pygame.Vector2(0, 0), enemies)
    assert len(new) == 4 and len(enemies) == 4


def test_spawn_rate_speeds_up_over_time():
    sp = Spawner(SCREEN, interval_start=1.0, interval_min=0.2, ramp_seconds=100)
    assert sp.current_interval() == pytest.approx(1.0)
    sp.elapsed = 50
    assert sp.current_interval() == pytest.approx(0.6)
    sp.elapsed = 500
    assert sp.current_interval() == pytest.approx(0.2)


def test_respects_max_enemies():
    sp = Spawner(SCREEN, random.Random(0), interval_start=0.1, interval_min=0.1, max_enemies=5)
    enemies = []
    for _ in range(100):
        sp.update(0.1, pygame.Vector2(0, 0), enemies)
    assert len(enemies) == 5
