"""升級選項。每個選項是一筆資料 + 一個「套用效果」的函式。

把效果寫成函式（而不是一大串 if/elif），之後要加新升級只要在
UPGRADES 裡多加一筆，其他程式完全不用改。
"""
import random
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Upgrade:
    key: str
    name_zh: str
    name_en: str
    desc_zh: str
    desc_en: str
    apply: Callable          # apply(game) -> None
    max_level: int = 5


def _faster(game):
    game.weapon.cooldown *= 0.85


def _damage(game):
    game.weapon.damage += 1


def _more_bolts(game):
    game.weapon.count += 1


def _range(game):
    game.weapon.range *= 1.15


def _speed(game):
    game.player.speed *= 1.10


def _magnet(game):
    game.pickup_range *= 1.30


def _wardfly(game):
    game.orbit.level += 1      # 第 1 次拿：取得守燈螢（2 隻）；之後每次多 1 隻


def _hearth(game):
    game.player.max_hp += 20
    game.player.heal(30)


UPGRADES = [
    Upgrade("rapid", "疾火", "Rapid Flame", "射擊間隔 -15%", "Fire 15% faster", _faster),
    Upgrade("core", "熾芯", "Searing Core", "火球傷害 +1", "Bolt damage +1", _damage),
    Upgrade("twin", "分燼", "Split Ember", "每次多射 1 顆", "+1 bolt per shot", _more_bolts, max_level=4),
    Upgrade("reach", "遠焰", "Far Flame", "射程 +15%", "Range +15%", _range),
    Upgrade("steps", "輕靴", "Light Steps", "移動速度 +10%", "Move speed +10%", _speed),
    Upgrade("pull", "引燼", "Ember Pull", "拾取範圍 +30%", "Pickup range +30%", _magnet),
    Upgrade("wardfly", "守燈螢", "Wardflies", "螢火蟲繞身灼敵 +1", "+1 orbiting firefly", _wardfly),
    Upgrade("hearth", "暖燈", "Hearth", "生命上限 +20，回復 30", "Max HP +20, heal 30", _hearth),
]


def roll_choices(levels: dict, rng: random.Random, k: int = 3) -> list:
    """從還沒滿級的升級裡隨機挑 k 個不重複的。

    levels：{升級 key: 已經拿了幾次}
    """
    available = [u for u in UPGRADES if levels.get(u.key, 0) < u.max_level]
    # rng.sample：不放回抽樣，保證三張卡不會重複
    return rng.sample(available, min(k, len(available)))
