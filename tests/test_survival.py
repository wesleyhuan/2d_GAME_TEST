"""受傷、遊戲結束、分數、重新開始、最高分存檔。"""
import random

import pygame
import pytest

from conftest import make_keys
from emberwatch import settings
from emberwatch.enemy import Enemy
from emberwatch.enemy_types import ASHLING, CINDERHULK
from emberwatch.game import Game
from emberwatch.highscore import load_best, save_best
from emberwatch.player import Player
from emberwatch.ui import format_time


@pytest.fixture
def game(pygame_ready, tmp_path):
    g = Game(pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)),
             rng=random.Random(5), save_path=str(tmp_path / "best.json"))
    g.spawner.max_enemies = 0
    g.weapon.cooldown = g.weapon.timer = 1e9          # 不開火，場面由測試自己控制
    return g


# ---- 玩家受傷 ----
def test_invulnerability_blocks_back_to_back_hits():
    p = Player()
    assert p.take_damage(10) and p.hp == settings.PLAYER_MAX_HP - 10
    assert not p.take_damage(10) and p.hp == settings.PLAYER_MAX_HP - 10
    p.update(settings.PLAYER_INVULN_TIME + 0.01, pygame.Vector2())
    assert p.take_damage(10) and p.hp == settings.PLAYER_MAX_HP - 20


def test_heal_never_exceeds_max_and_hp_never_below_zero():
    p = Player()
    p.take_damage(10_000)
    assert p.hp == 0 and not p.alive
    p.heal(10_000)
    assert p.hp == p.max_hp


def test_touching_enemy_hurts_player(game):
    game.enemies.append(Enemy(5, 0, kind=ASHLING))
    game.step(1 / 60, make_keys())
    assert game.player.hp == settings.PLAYER_MAX_HP - ASHLING.damage


def test_many_enemies_only_deal_the_strongest_hit(game):
    game.enemies += [Enemy(5, 0, kind=ASHLING), Enemy(-5, 0, kind=CINDERHULK),
                     Enemy(0, 5, kind=ASHLING)]
    game.step(1 / 60, make_keys())
    assert game.player.hp == settings.PLAYER_MAX_HP - CINDERHULK.damage


def test_far_enemy_does_not_hurt(game):
    game.enemies.append(Enemy(300, 0))
    game.step(1 / 60, make_keys())
    assert game.player.hp == settings.PLAYER_MAX_HP


# ---- 遊戲結束與重來 ----
def test_dying_ends_and_freezes_the_game(game):
    game.player.hp = 5
    game.enemies.append(Enemy(5, 0, kind=ASHLING))
    game.step(1 / 60, make_keys())
    assert game.game_over
    t = game.elapsed
    for _ in range(60):
        game.step(1 / 60, make_keys(pygame.K_d))
    assert game.elapsed == t and game.player.pos == pygame.Vector2(0, 0)


def test_restart_key_resets_everything(game):
    game.player.hp = 1
    game.kills, game.elapsed = 7, 42.0
    game.enemies.append(Enemy(5, 0))
    game.step(1 / 60, make_keys())
    assert game.game_over
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
    game.handle_events()
    assert not game.game_over
    assert game.player.hp == settings.PLAYER_MAX_HP
    assert (game.kills, game.elapsed, game.enemies, game.exp.level) == (0, 0.0, [], 1)


def test_restart_key_does_nothing_while_alive(game):
    game.elapsed = 10.0
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
    game.handle_events()
    assert game.elapsed == 10.0


# ---- 計時與分數 ----
def test_timer_and_score(game):
    # 1/60 加 180 次是 2.9999…（浮點誤差），int() 會得到 2，所以多跑一幀越過 3 秒
    for _ in range(60 * 3 + 1):
        game.step(1 / 60, make_keys())
    assert game.elapsed == pytest.approx(3.0, abs=0.02)
    assert game.score == 3 * settings.SCORE_PER_SECOND
    e = Enemy(0, 200, kind=CINDERHULK)
    e.hp = 0                                          # 模擬剛被打死
    game.enemies.append(e)
    game.step(1 / 60, make_keys())
    assert game.kills == 1
    assert game.score == CINDERHULK.score + 3 * settings.SCORE_PER_SECOND
    assert game.gems[-1].value == CINDERHULK.xp       # 大隻敵人掉大寶石


def test_format_time():
    assert format_time(0) == "00:00"
    assert format_time(125.9) == "02:05"


# ---- 最高分 ----
def test_highscore_roundtrip_and_bad_files(tmp_path):
    path = str(tmp_path / "hs.json")
    assert load_best(path) == 0                       # 還沒有檔案
    save_best(path, 1234)
    assert load_best(path) == 1234
    (tmp_path / "hs.json").write_text("this is not json")
    assert load_best(path) == 0                       # 壞檔不會讓遊戲當掉
    assert load_best(None) == 0


def test_new_record_is_saved_and_loaded_next_time(game, pygame_ready):
    game.kill_score = 500
    game.player.hp = 1
    game.enemies.append(Enemy(5, 0))
    game.step(1 / 60, make_keys())
    assert game.new_record and game.best_score == game.score
    again = Game(pygame.Surface((320, 240)), save_path=game.save_path)
    assert again.best_score == game.best_score


def test_lower_score_is_not_a_record(game):
    game.best_score = 10**6
    game.player.hp = 1
    game.enemies.append(Enemy(5, 0))
    game.step(1 / 60, make_keys())
    assert game.game_over and not game.new_record and game.best_score == 10**6


def test_full_run_eventually_ends(pygame_ready):
    """整合：不動、不選升級，最後一定會被圍死，而且畫面都畫得出來。"""
    g = Game(pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)),
             rng=random.Random(11))
    for _ in range(60 * 240):
        g.step(1 / 60, make_keys())
        if g.choosing:
            g.choose(0)
        if g.game_over:
            break
    assert g.game_over and g.kills > 0 and g.score > 0
