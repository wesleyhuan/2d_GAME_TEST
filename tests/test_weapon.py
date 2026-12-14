import pygame
import pytest

from emberwatch import settings
from emberwatch.enemy import Enemy
from emberwatch.weapon import BoltWeapon, Projectile, find_nearest, resolve_hits

ORIGIN = pygame.Vector2(0, 0)


# ---- 找最近的敵人 ----
def test_find_nearest_picks_closest():
    far, near, mid = Enemy(300, 0), Enemy(0, -50), Enemy(-100, 100)
    assert find_nearest(ORIGIN, [far, near, mid]) is near


def test_find_nearest_ignores_out_of_range_and_dead():
    dead = Enemy(10, 0)
    dead.hp = 0
    far = Enemy(500, 0)
    assert find_nearest(ORIGIN, [dead, far], max_range=200) is None
    assert find_nearest(ORIGIN, [dead, far]) is far      # 不限射程


def test_find_nearest_with_no_enemies():
    assert find_nearest(ORIGIN, []) is None


# ---- 開火節奏 ----
def test_no_target_no_shot():
    w = BoltWeapon(cooldown=0.5, attack_range=100)
    assert w.update(1 / 60, ORIGIN, [Enemy(500, 0)]) == []


def test_fires_immediately_when_enemy_enters_range():
    w = BoltWeapon(cooldown=0.5, attack_range=100)
    for _ in range(120):                       # 2 秒沒敵人：不會存子彈
        assert w.update(1 / 60, ORIGIN, []) == []
    shots = w.update(1 / 60, ORIGIN, [Enemy(50, 0)])
    assert len(shots) == 1


def test_fire_rate_matches_cooldown():
    w = BoltWeapon(cooldown=0.5, attack_range=1000)
    enemies = [Enemy(200, 0)]
    shots = 0
    for _ in range(300):                       # 5 秒
        shots += len(w.update(1 / 60, ORIGIN, enemies))
    assert shots == pytest.approx(10, abs=1)


def test_shot_flies_toward_nearest_enemy():
    w = BoltWeapon(cooldown=0.5, attack_range=1000)
    (bolt,) = w.update(1 / 60, ORIGIN, [Enemy(300, 0), Enemy(0, 100)])
    direction = bolt.velocity.normalize()
    assert direction.x == pytest.approx(0) and direction.y == pytest.approx(1)


# ---- 火球 ----
def test_projectile_moves_straight_and_expires():
    p = Projectile(ORIGIN, (1, 0), speed=100, lifetime=1.0)
    p.update(0.5)
    assert p.pos == pygame.Vector2(50, 0) and p.alive
    p.update(0.6)
    assert not p.alive


def test_hit_detection_uses_both_radii():
    e = Enemy(0, 0)
    touching = Projectile((e.radius + settings.BOLT_RADIUS - 1, 0), (1, 0))
    apart = Projectile((e.radius + settings.BOLT_RADIUS + 1, 0), (1, 0))
    assert touching.hits(e) and not apart.hits(e)


def test_hit_damages_one_enemy_and_consumes_projectile():
    a, b = Enemy(0, 0), Enemy(0, 0)            # 兩隻疊在一起
    p = Projectile((0, 0), (1, 0), damage=1)
    kills = resolve_hits([p], [a, b])
    assert kills == 0
    assert not p.alive
    assert sorted([a.hp, b.hp]) == [settings.ENEMY_HP - 1, settings.ENEMY_HP]


def test_enough_hits_kill():
    e = Enemy(0, 0)
    total = 0
    for _ in range(settings.ENEMY_HP):
        total += resolve_hits([Projectile((0, 0), (1, 0), damage=1)], [e])
    assert total == 1 and not e.alive
