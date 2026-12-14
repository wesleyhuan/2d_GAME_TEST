import pygame
import pytest

from emberwatch.camera import Camera


def test_hard_follow_centers_target():
    cam = Camera(800, 600, sharpness=0)
    target = pygame.Vector2(1234, -567)
    cam.update(1 / 60, target)
    assert cam.world_to_screen(target) == pygame.Vector2(400, 300)


def test_world_screen_roundtrip():
    cam = Camera(800, 600)
    cam.snap_to(pygame.Vector2(50, 70))
    p = pygame.Vector2(-12.5, 99)
    assert cam.screen_to_world(cam.world_to_screen(p)) == p


def test_smooth_follow_approaches_but_does_not_overshoot():
    cam = Camera(800, 600, sharpness=10)
    cam.snap_to(pygame.Vector2(0, 0))
    target = pygame.Vector2(1000, 0)
    goal_x = cam.target_offset(target).x
    previous = cam.offset.x
    for _ in range(120):
        cam.update(1 / 60, target)
        assert previous <= cam.offset.x <= goal_x  # 單調靠近、不衝過頭
        previous = cam.offset.x
    assert cam.offset.x == pytest.approx(goal_x, abs=0.01)


def test_smooth_follow_is_frame_rate_independent():
    a = Camera(800, 600, sharpness=8)
    b = Camera(800, 600, sharpness=8)
    target = pygame.Vector2(500, 300)
    for _ in range(30):
        a.update(1 / 30, target)
    for _ in range(144):
        b.update(1 / 144, target)
    assert a.offset.x == pytest.approx(b.offset.x)
    assert a.offset.y == pytest.approx(b.offset.y)
