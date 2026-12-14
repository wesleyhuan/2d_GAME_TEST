"""敵人：灰燼影 Ashling。目前只會做一件事——朝玩家直線走過去。"""
import pygame

from . import settings


class Enemy:
    def __init__(self, x: float, y: float, speed: float = settings.ENEMY_SPEED):
        self.pos = pygame.Vector2(x, y)
        self.speed = speed
        self.radius = settings.ENEMY_RADIUS
        self.hp = settings.ENEMY_HP
        self.hit_flash = 0.0   # 被打中後剩下幾秒要閃白

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: int) -> None:
        self.hp -= amount
        self.hit_flash = settings.ENEMY_HIT_FLASH

    def update(self, dt: float, target: pygame.Vector2) -> None:
        """「追蹤」= 每幀算出指向目標的方向，然後往那裡走 速度×dt。"""
        self.hit_flash = max(self.hit_flash - dt, 0.0)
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
        color = settings.COLOR_ENEMY_HIT if self.hit_flash > 0 else settings.COLOR_ENEMY
        pygame.draw.circle(surface, color, (cx, cy), self.radius)
        # 兩隻眼睛看向玩家
        look = pygame.Vector2(target) - self.pos
        if look.length_squared() > 0:
            look.scale_to_length(4)
        side = pygame.Vector2(-look.y, look.x)
        if side.length_squared() > 0:
            side.scale_to_length(4)
        for s in (side, -side):
            eye = center + look + s
            pygame.draw.circle(surface, settings.COLOR_ENEMY_EYES,
                               (round(eye.x), round(eye.y)), 2)
