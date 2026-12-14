import pygame
import pytest

from emberwatch import settings
from emberwatch.player import Player


def test_moves_speed_times_dt():
    p = Player(0, 0)
    p.update(0.5, pygame.Vector2(1, 0))
    assert p.pos.x == pytest.approx(settings.PLAYER_SPEED * 0.5)
    assert p.pos.y == 0


def test_same_distance_regardless_of_frame_rate():
    slow, fast = Player(), Player()
    right = pygame.Vector2(1, 0)
    for _ in range(30):
        slow.update(1 / 30, right)
    for _ in range(144):
        fast.update(1 / 144, right)
    assert slow.pos.x == pytest.approx(fast.pos.x)


def test_standing_still_keeps_position_and_facing():
    p = Player(5, 5)
    p.update(0.1, pygame.Vector2(-1, 0))
    p.update(0.1, pygame.Vector2(0, 0))
    assert p.facing == pygame.Vector2(-1, 0)
    assert p.pos.x == pytest.approx(5 - settings.PLAYER_SPEED * 0.1)
