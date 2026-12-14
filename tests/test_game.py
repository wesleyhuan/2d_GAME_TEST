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


def test_enemies_appear_off_screen_and_close_in(pygame_ready):
    import random
    game = Game(pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)),
                rng=random.Random(42))
    idle = make_keys()
    seen = {}                                  # 敵人 → 剛出生時離玩家多遠
    screen_rect = game.screen.get_rect()
    for _ in range(60 * 5):                    # 5 秒
        before = len(game.enemies)
        game.step(1 / 60, idle)
        for e in game.enemies[before:]:        # 這一幀新生的
            # 出生瞬間已經走了一小步，但仍然要在畫面外
            assert not screen_rect.collidepoint(game.camera.world_to_screen(e.pos))
            seen[e] = e.pos.distance_to(game.player.pos)
    assert len(seen) >= 4
    for e, start in seen.items():
        assert e.pos.distance_to(game.player.pos) < start   # 都在靠近玩家


def test_auto_attack_kills_enemies_without_any_key(pygame_ready):
    import random
    game = Game(pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)),
                rng=random.Random(7))
    idle = make_keys()                         # 完全不按鍵
    for _ in range(60 * 20):                   # 20 秒
        game.step(1 / 60, idle)
    assert game.kills > 0
    assert all(e.alive for e in game.enemies)          # 死掉的都被清掉了
    assert all(p.alive for p in game.projectiles)      # 用掉的火球也是
    assert len(game.projectiles) < 10                  # 不會無限累積
