"""敵人種類表。每一種敵人只是一筆資料，行為都共用 Enemy 類別。

要新增敵人：在 ENEMY_TYPES 多加一筆就好，生成器會自動依
unlock_time（第幾秒開始出現）和 weight（出現機率的權重）挑選。
"""
from dataclasses import dataclass

from . import settings


@dataclass(frozen=True)
class EnemyType:
    key: str
    name_zh: str
    name_en: str
    hp: int
    speed: float
    radius: int
    damage: int          # 碰到玩家扣多少血
    xp: int              # 掉的寶石值多少經驗
    score: int           # 打倒得幾分
    color: tuple
    unlock_time: float   # 開局後第幾秒開始出現
    weight: float        # 出現權重：數字越大越常見


ASHLING = EnemyType(
    "ashling", "灰燼影", "Ashling",
    hp=settings.ENEMY_HP, speed=settings.ENEMY_SPEED, radius=settings.ENEMY_RADIUS,
    damage=8, xp=1, score=10, color=settings.COLOR_ENEMY,
    unlock_time=0, weight=10)

# 疾影：又小又快又脆，速度接近玩家（220），光靠逃跑甩不掉
FLITTER = EnemyType(
    "flitter", "疾影", "Flitter",
    hp=1, speed=195.0, radius=9,
    damage=6, xp=1, score=15, color=(150, 70, 90),
    unlock_time=30, weight=6)

# 岩殼：又大又慢又硬，擋路用；打倒會掉大顆寶石
CINDERHULK = EnemyType(
    "cinderhulk", "岩殼", "Cinderhulk",
    hp=14, speed=55.0, radius=20,
    damage=20, xp=5, score=60, color=(70, 75, 95),
    unlock_time=60, weight=2)

ENEMY_TYPES = [ASHLING, FLITTER, CINDERHULK]

# 空間分格要知道「最大的敵人有多大」，才不會漏判碰撞
MAX_ENEMY_RADIUS = max(t.radius for t in ENEMY_TYPES)
