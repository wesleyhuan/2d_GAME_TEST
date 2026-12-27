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


def _angle_between(a, b) -> float:
    """兩個方向的夾角，0 ~ 180 度。"""
    angle = pygame.Vector2(a).angle_to(b)        # 可能是 -360 ~ 360
    return abs((angle + 180) % 360 - 180)


def test_spawn_ahead_puts_enemies_in_front_of_movement():
    rng = random.Random(4)
    center = pygame.Vector2(0, 0)
    ahead = pygame.Vector2(0, -1)                      # 往上走（螢幕 y 往下為正）
    in_front = 0
    n = 4000
    for _ in range(n):
        pos = random_offscreen_position(center, SCREEN, 20, rng, ahead=ahead,
                                        ahead_chance=0.5, ahead_spread=50)
        assert not is_on_screen(pos, center, SCREEN)   # 一樣要在畫面外
        if _angle_between(ahead, pos - center) <= 50:   # 和前進方向夾角 50° 以內
            in_front += 1
    # 一半刻意生在前方，另一半隨機（其中 100/360 也會落在前方）
    expected = 0.5 + 0.5 * 100 / 360
    assert in_front / n == pytest.approx(expected, abs=0.03)


def test_standing_still_spawns_uniformly():
    rng = random.Random(5)
    center = pygame.Vector2(0, 0)
    top = 0
    n = 4000
    for _ in range(n):
        pos = random_offscreen_position(center, SCREEN, 20, rng, ahead=pygame.Vector2(0, 0),
                                        ahead_chance=1.0, ahead_spread=50)
        if pos.y < 0:
            top += 1
    assert top / n == pytest.approx(0.5, abs=0.03)      # 沒在動：上下各半
