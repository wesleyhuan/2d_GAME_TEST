import random

import pygame
import pytest

from emberwatch import settings
from emberwatch.gems import Gem
from emberwatch.progression import Experience, xp_to_next
from emberwatch.upgrades import UPGRADES, roll_choices
from emberwatch.weapon import BoltWeapon
from emberwatch.enemy import Enemy


# ---- 經驗與等級 ----
def test_xp_curve_grows_linearly():
    assert [xp_to_next(lv) for lv in (1, 2, 3)] == [
        settings.XP_BASE, settings.XP_BASE + settings.XP_GROWTH,
        settings.XP_BASE + 2 * settings.XP_GROWTH]


def test_level_up_carries_leftover_xp():
    exp = Experience()
    assert exp.add(xp_to_next(1) - 1) == 0
    assert exp.add(3) == 1
    assert exp.level == 2 and exp.xp == 2


def test_big_xp_gives_several_levels_at_once():
    exp = Experience()
    total = xp_to_next(1) + xp_to_next(2) + xp_to_next(3)
    assert exp.add(total) == 3
    assert exp.level == 4 and exp.xp == 0


# ---- 寶石 ----
def test_gem_far_away_stays_put():
    g = Gem((500, 0))
    assert g.update(0.1, (0, 0), pickup_range=90, player_radius=14) == 0
    assert g.pos == pygame.Vector2(500, 0)


def test_gem_in_range_is_pulled_then_collected():
    g = Gem((80, 0), value=2)
    total = 0
    for _ in range(60):
        total += g.update(1 / 60, (0, 0), pickup_range=90, player_radius=14)
        if g.collected:
            break
    assert g.collected and total == 2


def test_pulled_gem_keeps_chasing_after_player_leaves_range():
    g = Gem((80, 0))
    g.update(1 / 60, (0, 0), 90, 14)            # 被吸住
    g.update(1 / 60, (-1000, 0), 90, 14)        # 玩家瞬間跑超遠
    assert g.pulled and g.pos.x < 80


# ---- 升級選項 ----
def test_roll_gives_three_distinct_choices():
    for seed in range(50):
        picks = roll_choices({}, random.Random(seed))
        assert len(picks) == 3 and len({u.key for u in picks}) == 3


def test_maxed_upgrades_are_not_offered():
    levels = {u.key: u.max_level for u in UPGRADES[:-2]}   # 只剩 2 種沒滿
    picks = roll_choices(levels, random.Random(0))
    assert {u.key for u in picks} == {u.key for u in UPGRADES[-2:]}
    all_max = {u.key: u.max_level for u in UPGRADES}
    assert roll_choices(all_max, random.Random(0)) == []


def test_multi_shot_spreads_around_target():
    w = BoltWeapon(cooldown=0.5, attack_range=1000, count=3)
    shots = w.update(1 / 60, (0, 0), [Enemy(100, 0)])
    angles = sorted(round(pygame.Vector2(1, 0).angle_to(s.velocity)) for s in shots)
    assert angles == [-BoltWeapon.SPREAD_DEGREES, 0, BoltWeapon.SPREAD_DEGREES]
