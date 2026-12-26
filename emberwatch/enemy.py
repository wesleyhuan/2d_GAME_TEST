"""敵人。所有種類共用同一套行為：朝玩家直線走過去，碰到玩家會造成傷害。

不同種類（血量、速度、大小、顏色……）的數值來自 enemy_types.py。
"""
import pygame

from . import settings
from .enemy_types import ASHLING, EnemyType


class Enemy:
    def __init__(self, x: float, y: float, kind: EnemyType = ASHLING,
                 speed: float | None = None, hp_scale: float = 1.0):
        self.kind = kind
        self.pos = pygame.Vector2(x, y)
        self.speed = kind.speed if speed is None else speed
        self.radius = kind.radius
        # 血量可以乘上一個倍率：遊戲越久，敵人越硬
        self.hp = max(1, round(kind.hp * hp_scale))
        self.damage = kind.damage
        self.hit_flash = 0.0     # 被打中後剩下幾秒要閃白
        self.orbit_cooldown = 0.0  # 被守燈螢打到後，要隔多久才能再被打

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: int) -> None:
        self.hp -= amount
        self.hit_flash = settings.ENEMY_HIT_FLASH

    def update(self, dt: float, target: pygame.Vector2) -> None:
        """「追蹤」= 每幀算出指向目標的方向，然後往那裡走 速度×dt。"""
        self.hit_flash = max(self.hit_flash - dt, 0.0)
        self.orbit_cooldown = max(self.orbit_cooldown - dt, 0.0)
        to_target = pygame.Vector2(target) - self.pos
        distance = to_target.length()
        step = self.speed * dt
        if distance <= step:
            # 這一步就會走到（或走過頭）：直接站到目標上，避免來回抖動
            self.pos.update(target)
        else:
            # to_target / distance 就是長度為 1 的方向向量
            self.pos += to_target / distance * step

    def draw(self, surface: pygame.Surface, camera, target: pygame.Vector2) -> None:
        center = camera.world_to_screen(self.pos)
        cx, cy = round(center.x), round(center.y)
        color = settings.COLOR_ENEMY_HIT if self.hit_flash > 0 else self.kind.color
        pygame.draw.circle(surface, color, (cx, cy), self.radius)
        if self.radius >= 16:
            # 大型敵人加一圈外殼
            pygame.draw.circle(surface, (40, 40, 55), (cx, cy), self.radius, 3)
        # 兩隻眼睛看向玩家；體型越大，眼睛離得越開
        eye_offset = max(3, self.radius // 3)
        look = pygame.Vector2(target) - self.pos
        if look.length_squared() > 0:
            look.scale_to_length(eye_offset)
        side = pygame.Vector2(-look.y, look.x)
        if side.length_squared() > 0:
            side.scale_to_length(eye_offset)
        eye_r = 3 if self.radius >= 16 else 2
        for s in (side, -side):
            eye = center + look + s
            pygame.draw.circle(surface, settings.COLOR_ENEMY_EYES,
                               (round(eye.x), round(eye.y)), eye_r)
