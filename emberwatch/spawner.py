"""敵人生成器：決定「什麼時候」和「在哪裡」生出新敵人。

在哪裡：畫面外的一圈。
    畫面中心到四個角的距離 = 半條對角線。
    在「半條對角線 + margin」為半徑的圓上取點，這個點一定在畫面外，
    而且離畫面邊緣不會太遠，敵人很快就會走進來。

什麼時候：用「計時累加器」。
    每幀把 dt 加進 timer，timer 超過間隔就生一隻並扣掉一個間隔。
    用 while 而不是 if：如果某幀 dt 很大，一次可能要補生好幾隻。
"""
import math
import random

import pygame

from . import settings
from .enemy import Enemy
from .enemy_types import ENEMY_TYPES


def spawn_radius(screen_size, margin: float) -> float:
    w, h = screen_size
    return math.hypot(w, h) / 2 + margin


def random_offscreen_position(view_center, screen_size, margin: float,
                              rng: random.Random, ahead=None,
                              ahead_chance: float = 0.0,
                              ahead_spread: float = 0.0) -> pygame.Vector2:
    """ahead：玩家前進的方向（長度不拘）。給了的話，有 ahead_chance 的機率
    把敵人生在「前進方向 ± ahead_spread 度」的扇形裡，堵住逃跑路線。"""
    if ahead is not None and pygame.Vector2(ahead).length_squared() > 0 \
            and rng.random() < ahead_chance:
        base = math.atan2(ahead[1], ahead[0])
        angle = base + math.radians(rng.uniform(-ahead_spread, ahead_spread))
    else:
        angle = rng.uniform(0, math.tau)  # tau = 2π，一整圈
    r = spawn_radius(screen_size, margin)
    return pygame.Vector2(view_center) + pygame.Vector2(math.cos(angle), math.sin(angle)) * r


class Spawner:
    def __init__(self, screen_size, rng: random.Random | None = None,
                 margin: float = settings.SPAWN_MARGIN,
                 interval_start: float = settings.SPAWN_INTERVAL_START,
                 interval_min: float = settings.SPAWN_INTERVAL_MIN,
                 ramp_seconds: float = settings.SPAWN_RAMP_SECONDS,
                 max_enemies: int = settings.MAX_ENEMIES):
        self.screen_size = screen_size
        # 可以傳入固定種子的 Random，測試結果才會每次一樣
        self.rng = rng or random.Random()
        self.margin = margin
        self.interval_start = interval_start
        self.interval_min = interval_min
        self.ramp_seconds = ramp_seconds
        self.max_enemies = max_enemies
        self.elapsed = 0.0
        self.timer = 0.0

    def current_interval(self) -> float:
        """隨時間線性變快：從 interval_start 慢慢降到 interval_min。"""
        progress = min(self.elapsed / self.ramp_seconds, 1.0) if self.ramp_seconds > 0 else 1.0
        return self.interval_start + (self.interval_min - self.interval_start) * progress

    def available_types(self) -> list:
        """目前已經解鎖（到了出場時間）的敵人種類。"""
        return [t for t in ENEMY_TYPES if self.elapsed >= t.unlock_time]

    def choose_type(self):
        """依權重隨機挑一種。例如權重 10 和 2：前者出現機率是 10/12。"""
        types = self.available_types()
        return self.rng.choices(types, weights=[t.weight for t in types])[0]

    def hp_scale(self) -> float:
        """每過 HP_SCALE_SECONDS 秒，新敵人的血量多 100%（線性成長）。"""
        return 1.0 + self.elapsed / settings.HP_SCALE_SECONDS

    def update(self, dt: float, view_center, enemies: list, ahead=None) -> list:
        """更新計時；需要時把新敵人加進 enemies，並回傳這一幀新生的敵人。"""
        self.elapsed += dt
        self.timer += dt
        spawned = []
        interval = self.current_interval()
        while self.timer >= interval:
            self.timer -= interval
            if len(enemies) >= self.max_enemies:
                continue  # 已達上限：這次不生，但時間照樣扣掉
            pos = random_offscreen_position(view_center, self.screen_size, self.margin, self.rng,
                                            ahead, settings.SPAWN_AHEAD_CHANCE,
                                            settings.SPAWN_AHEAD_SPREAD)
            enemy = Enemy(pos.x, pos.y, kind=self.choose_type(), hp_scale=self.hp_scale())
            enemies.append(enemy)
            spawned.append(enemy)
        return spawned
