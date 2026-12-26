"""第二武器：守燈螢 Wardfly。

幾隻螢火蟲繞著玩家轉圈，碰到的敵人就被灼燒。
和燼火彈互補：燼火彈打遠處、一次一隻；守燈螢保護身邊、可以同時打很多隻。

繞圈的數學：
    第 i 隻螢火蟲的角度 = 經過時間 × 角速度 + i × (一整圈 / 隻數)
    位置 = 玩家位置 + (cos 角度, sin 角度) × 半徑
    「+ i × 一整圈 / 隻數」讓幾隻螢火蟲平均分佈在圓上。
"""
import math

import pygame

from . import settings
from .enemy_types import MAX_ENEMY_RADIUS


class OrbitWeapon:
    def __init__(self):
        self.level = 0           # 0 = 還沒取得；升級時選「守燈螢」才會開始有
        self.radius = settings.ORBIT_RADIUS
        self.speed = settings.ORBIT_SPEED
        self.orb_radius = settings.ORBIT_ORB_RADIUS
        self.damage = settings.ORBIT_DAMAGE
        self.hit_cooldown = settings.ORBIT_HIT_COOLDOWN
        self.time = 0.0

    @property
    def count(self) -> int:
        """第 1 級 2 隻，之後每級多 1 隻。"""
        return 0 if self.level == 0 else self.level + 1

    def orb_positions(self, center) -> list:
        center = pygame.Vector2(center)
        n = self.count
        positions = []
        for i in range(n):
            angle = self.time * self.speed + i * math.tau / n
            positions.append(center + pygame.Vector2(math.cos(angle), math.sin(angle)) * self.radius)
        return positions

    def update(self, dt: float, center, grid) -> int:
        """轉動並灼燒碰到的敵人，回傳這一幀打中幾次。"""
        if self.level == 0:
            return 0
        self.time += dt
        hits = 0
        for orb in self.orb_positions(center):
            for enemy in grid.query_radius(orb, self.orb_radius + MAX_ENEMY_RADIUS):
                if not enemy.alive or enemy.orbit_cooldown > 0:
                    continue
                reach = self.orb_radius + enemy.radius
                if orb.distance_squared_to(enemy.pos) < reach * reach:
                    enemy.take_damage(self.damage)
                    # 不加冷卻的話，螢火蟲穿過敵人的那幾幀會連續打好幾下
                    enemy.orbit_cooldown = self.hit_cooldown
                    hits += 1
        return hits

    def draw(self, surface, camera, center) -> None:
        for orb in self.orb_positions(center):
            c = camera.world_to_screen(orb)
            glow = pygame.Surface((self.orb_radius * 6,) * 2, pygame.SRCALPHA)
            r = self.orb_radius * 3
            pygame.draw.circle(glow, (*settings.COLOR_ORB, 60), (r, r), r)
            surface.blit(glow, (c.x - r, c.y - r))
            pygame.draw.circle(surface, settings.COLOR_ORB, (round(c.x), round(c.y)), self.orb_radius)
