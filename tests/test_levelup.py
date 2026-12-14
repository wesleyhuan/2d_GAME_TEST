"""整合測試：殺敵 → 掉寶石 → 撿寶石 → 升級暫停 → 三選一 → 繼續。"""
import random

import pygame
import pytest

from conftest import make_keys
from emberwatch import settings
from emberwatch.enemy import Enemy
from emberwatch.gems import Gem
from emberwatch.game import Game
from emberwatch.progression import xp_to_next
from emberwatch.upgrades import UPGRADES


@pytest.fixture
def game(pygame_ready):
    g = Game(pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)),
             rng=random.Random(5))
    g.spawner.max_enemies = 0          # 關掉自動生成，場面由測試自己安排
    return g


def by_key(key):
    return next(u for u in UPGRADES if u.key == key)


def test_killed_enemy_drops_a_gem(game):
    e = Enemy(150, 0)
    e.hp = 1
    game.enemies.append(e)
    for _ in range(30):
        game.step(1 / 60, make_keys())
    assert game.kills == 1
    assert len(game.gems) == 1 or game.exp.xp > 0   # 掉了，或已經被吸過來撿走


def test_enough_xp_pauses_game_and_offers_three_cards(game):
    for _ in range(xp_to_next(1)):
        game.gems.append(Gem((0, 0)))
    game.step(1 / 60, make_keys())
    assert game.exp.level == 2
    assert game.choosing and len(game.choices) == 3

    # 暫停中：按住 D 也不會動，敵人也不會動
    e = Enemy(300, 0)
    game.enemies.append(e)
    for _ in range(30):
        game.step(1 / 60, make_keys(pygame.K_d))
    assert game.player.pos == pygame.Vector2(0, 0)
    assert e.pos == pygame.Vector2(300, 0)


def test_choosing_applies_upgrade_and_resumes(game):
    game.pending_levelups = 1
    game.choices = [by_key("core"), by_key("steps"), by_key("twin")]
    dmg = game.weapon.damage
    game.choose(0)
    assert game.weapon.damage == dmg + 1
    assert game.upgrade_levels == {"core": 1}
    assert not game.choosing
    game.step(1 / 60, make_keys(pygame.K_d))
    assert game.player.pos.x > 0                   # 恢復遊戲


def test_invalid_choice_is_ignored(game):
    game.pending_levelups = 1
    game.choices = [by_key("core")]
    game.choose(5)
    assert game.choosing


def test_multiple_level_ups_queue_one_after_another(game):
    total = xp_to_next(1) + xp_to_next(2)
    game.gems.append(Gem((0, 0), value=total))
    game.step(1 / 60, make_keys())
    assert game.pending_levelups == 2 and game.choosing
    game.choose(0)
    assert game.pending_levelups == 1 and game.choosing    # 第二組馬上出現
    game.choose(0)
    assert game.pending_levelups == 0 and not game.choosing


@pytest.mark.parametrize("key, check", [
    ("rapid", lambda g, b: g.weapon.cooldown == pytest.approx(b["cooldown"] * 0.85)),
    ("twin", lambda g, b: g.weapon.count == b["count"] + 1),
    ("reach", lambda g, b: g.weapon.range == pytest.approx(b["range"] * 1.15)),
    ("steps", lambda g, b: g.player.speed == pytest.approx(b["speed"] * 1.10)),
    ("pull", lambda g, b: g.pickup_range == pytest.approx(b["pickup"] * 1.30)),
])
def test_each_upgrade_effect(game, key, check):
    before = dict(cooldown=game.weapon.cooldown, count=game.weapon.count,
                  range=game.weapon.range, speed=game.player.speed,
                  pickup=game.pickup_range)
    by_key(key).apply(game)
    assert check(game, before)


def test_keyboard_and_mouse_pick_cards(game):
    game.pending_levelups = 2
    game.choices = [by_key("core"), by_key("steps"), by_key("twin")]
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2))
    game.handle_events()
    assert game.upgrade_levels.get("steps") == 1

    rect = game.card_rects()[0]
    picked = game.choices[0].key
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
    game.handle_events()
    assert game.upgrade_levels.get(picked, 0) >= 1 and not game.choosing
