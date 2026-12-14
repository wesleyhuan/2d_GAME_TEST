"""整合測試：真的跑遊戲迴圈幾秒（無視窗），確認各零件接得起來。"""
import pygame
import pytest

from conftest import make_keys
from emberwatch import settings
from emberwatch.game import Game


def test_holding_d_moves_player_and_keeps_them_near_center(pygame_ready):
    screen = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    game = Game(screen)
    keys = make_keys(pygame.K_d)
    for _ in range(120):            # 約 2 秒
        game.step(1 / 60, keys)
    assert game.player.pos.x == pytest.approx(settings.PLAYER_SPEED * 2, rel=1e-6)

    on_screen = game.camera.world_to_screen(game.player.pos)
    center = pygame.Vector2(screen.get_size()) / 2
    # 平滑鏡頭有一點延遲，但玩家不應離中央太遠
    assert on_screen.distance_to(center) < 40


def test_huge_dt_is_clamped(pygame_ready):
    game = Game(pygame.Surface((320, 240)))
    game.step(5.0, make_keys(pygame.K_d))   # 模擬卡頓了 5 秒
    assert game.player.pos.x == pytest.approx(settings.PLAYER_SPEED * settings.MAX_DT)
