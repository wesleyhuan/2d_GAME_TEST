import math

import pygame
import pytest

from conftest import make_keys
from emberwatch.controls import move_direction


@pytest.mark.parametrize("key, expected", [
    (pygame.K_w, (0, -1)), (pygame.K_s, (0, 1)),
    (pygame.K_a, (-1, 0)), (pygame.K_d, (1, 0)),
    (pygame.K_UP, (0, -1)), (pygame.K_RIGHT, (1, 0)),
])
def test_single_key(key, expected):
    assert move_direction(make_keys(key)) == pygame.Vector2(expected)


def test_no_keys_means_no_movement():
    assert move_direction(make_keys()) == pygame.Vector2(0, 0)


def test_opposite_keys_cancel_out():
    assert move_direction(make_keys(pygame.K_a, pygame.K_d)) == pygame.Vector2(0, 0)


def test_diagonal_is_normalized():
    d = move_direction(make_keys(pygame.K_w, pygame.K_d))
    assert d.length() == pytest.approx(1.0)
    assert d.x == pytest.approx(1 / math.sqrt(2))
    assert d.y == pytest.approx(-1 / math.sqrt(2))
