"""自動武器：燼火彈 Ember Bolt。

不用按鍵：武器冷卻好了，就自己找「射程內最近的敵人」射一發。
分成三個小零件，每個都能單獨測試：
    find_nearest  —— 找目標
    Projectile    —— 飛行中的火球
    BoltWeapon    —— 冷卻計時 + 決定什麼時候開火
"""
import pygame

from . import settings
from .enemy_types import MAX_ENEMY_RADIUS


def find_nearest(origin, enemies, max_range: float | None = None):
    """回傳離 origin 最近、還活著的敵人；射程內沒有就回傳 None。

    比距離時用「距離的平方」：省掉開根號，結果的大小順序一樣。
    這是一個一個檢查的 O(n) 寫法；遊戲裡改用 SpatialGrid.nearest，
    這個版本留著當「標準答案」，測試會拿兩者互相比對。
    """
    origin = pygame.Vector2(origin)
    best = None
    best_d2 = float("inf") if max_range is None else max_range * max_range
    for enemy in enemies:
        if not enemy.alive:
            continue
        d2 = origin.distance_squared_to(enemy.pos)
        if d2 <= best_d2:
            best, best_d2 = enemy, d2
    return best


class Projectile:
    def __init__(self, pos, direction, speed=settings.BOLT_SPEED,
                 damage=settings.BOLT_DAMAGE, radius=settings.BOLT_RADIUS,
                 lifetime=settings.BOLT_LIFETIME):
        self.pos = pygame.Vector2(pos)
        # 射出時就決定方向，之後直線飛（不會轉彎追蹤），玩家要靠走位幫它瞄準
        self.velocity = pygame.Vector2(direction).normalize() * speed
        self.damage = damage
        self.radius = radius
        self.lifetime = lifetime
        self.alive = True

    def update(self, dt: float) -> None:
        self.pos += self.velocity * dt
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False

    def hits(self, enemy) -> bool:
        """兩個圓重疊 ⇔ 圓心距離 < 半徑相加（一樣用平方比較）。"""
        reach = self.radius + enemy.radius
        return self.pos.distance_squared_to(enemy.pos) < reach * reach

    def draw(self, surface, camera) -> None:
        c = camera.world_to_screen(self.pos)
        tail = camera.world_to_screen(self.pos - self.velocity * 0.03)
        pygame.draw.line(surface, settings.COLOR_GLOW, tail, c, self.radius)
        pygame.draw.circle(surface, settings.COLOR_BOLT, (round(c.x), round(c.y)), self.radius)


class BoltWeapon:
    SPREAD_DEGREES = 12      # 多顆火球時，每顆之間張開的角度

    def __init__(self, cooldown=settings.BOLT_COOLDOWN, attack_range=settings.BOLT_RANGE,
                 damage=settings.BOLT_DAMAGE, count=1):
        self.cooldown = cooldown
        self.range = attack_range
        self.damage = damage
        self.count = count       # 每次射幾顆（升級「分燼」會增加）
        self.timer = 0.0   # 還要等幾秒才能再射；0 = 已就緒

    def update(self, dt: float, origin, enemies, grid=None) -> list:
        """回傳這一幀射出的火球（沒射就是空 list）。

        和生成器不同，這裡冷卻到 0 就停住等目標：
        身邊沒敵人時不會「存」好幾發，敵人一進射程就立刻射一發。
        """
        self.timer = max(self.timer - dt, 0.0)
        if self.timer > 0:
            return []
        if grid is not None:
            target = grid.nearest(origin, self.range, predicate=lambda e: e.alive)
        else:
            target = find_nearest(origin, enemies, self.range)
        if target is None:
            return []
        direction = target.pos - pygame.Vector2(origin)
        if direction.length_squared() == 0:
            direction = pygame.Vector2(1, 0)   # 敵人剛好疊在身上：隨便挑個方向
        self.timer = self.cooldown
        # 多顆時呈扇形：例如 3 顆 → 偏 -12°、0°、+12°，中間那顆正對目標
        shots = []
        for i in range(self.count):
            angle = (i - (self.count - 1) / 2) * self.SPREAD_DEGREES
            shots.append(Projectile(origin, direction.rotate(angle), damage=self.damage))
        return shots


def resolve_hits(projectiles, enemies, grid=None) -> int:
    """處理火球打敵人，回傳這一幀打死幾隻。

    沒給 grid：雙層迴圈，火球數 × 敵人數 次檢查。
    有給 grid：每顆火球只看附近格子裡的敵人。
    """
    kills = 0
    for proj in projectiles:
        if not proj.alive:
            continue
        if grid is not None:
            # 最大的敵人半徑 + 火球半徑 就是可能碰到的最遠距離
            candidates = grid.query_radius(proj.pos, proj.radius + MAX_ENEMY_RADIUS)
        else:
            candidates = enemies
        for enemy in candidates:
            if enemy.alive and proj.hits(enemy):
                enemy.take_damage(proj.damage)
                proj.alive = False          # 一發只打一隻
                if not enemy.alive:
                    kills += 1
                break
    return kills
