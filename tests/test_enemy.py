import pygame
import pytest

from emberwatch.enemy import Enemy


def test_moves_toward_target_at_its_speed():
    e = Enemy(0, 0, speed=100)
    e.update(0.5, pygame.Vector2(1000, 0))
    assert e.pos == pygame.Vector2(50, 0)


def test_diagonal_chase_uses_full_speed_not_more():
    e = Enemy(0, 0, speed=100)
    e.update(1.0, pygame.Vector2(300, 400))   # 3-4-5 直角三角形
    assert e.pos.x == pytest.approx(60)
    assert e.pos.y == pytest.approx(80)


def test_does_not_overshoot_target():
    e = Enemy(0, 0, speed=100)
    e.update(1.0, pygame.Vector2(10, 0))      # 一步 100 像素，但目標只有 10
    assert e.pos == pygame.Vector2(10, 0)
    e.update(1.0, pygame.Vector2(10, 0))      # 已經在目標上：不動、不報錯
    assert e.pos == pygame.Vector2(10, 0)


def test_follows_a_moving_target():
    e = Enemy(0, 0, speed=100)
    target = pygame.Vector2(500, 0)
    e.update(1.0, target)
    target.update(100, 500)                   # 目標換到別處
    before = e.pos.distance_to(target)
    e.update(1.0, target)
    assert e.pos.distance_to(target) == pytest.approx(before - 100)
