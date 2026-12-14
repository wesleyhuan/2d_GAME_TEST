"""玩家角色：提燈守夜人 Lumi。"""
import math

import pygame

from . import settings


class Player:
    def __init__(self, x: float = 0.0, y: float = 0.0):
        # pos 是「世界座標」：角色在整張無限大地圖上的位置，跟螢幕無關
        self.pos = pygame.Vector2(x, y)
        self.speed = settings.PLAYER_SPEED
        self.radius = settings.PLAYER_RADIUS
        # 記住最後面向的方向（之後第 3 步攻擊、或畫角色朝向會用到）
        self.facing = pygame.Vector2(1, 0)
        self._time = 0.0  # 用來做燈火閃爍動畫

    def update(self, dt: float, direction: pygame.Vector2) -> None:
        """依照方向與經過時間 dt（秒）移動。

        距離 = 速度 × 時間，所以不管電腦跑 30 FPS 還是 144 FPS，
        一秒內走的距離都一樣。
        """
        self._time += dt
        if direction.length_squared() > 0:
            self.facing = pygame.Vector2(direction)
            self.pos += direction * self.speed * dt

    def draw(self, surface: pygame.Surface, camera) -> None:
        center = camera.world_to_screen(self.pos)
        cx, cy = round(center.x), round(center.y)

        # 燈籠的光暈：半透明的圓，半徑隨時間輕微閃爍
        flicker = 1.0 + 0.06 * math.sin(self._time * 9.0)
        glow_r = int(self.radius * 4 * flicker)
        glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*settings.COLOR_GLOW, 40), (glow_r, glow_r), glow_r)
        pygame.draw.circle(glow, (*settings.COLOR_GLOW, 80), (glow_r, glow_r), glow_r // 2)
        surface.blit(glow, (cx - glow_r, cy - glow_r))

        # 斗篷身體
        pygame.draw.circle(surface, settings.COLOR_CLOAK, (cx, cy), self.radius)
        # 燈籠提在面向的那一側
        lantern = center + self.facing * (self.radius + 4)
        pygame.draw.circle(surface, settings.COLOR_LANTERN,
                           (round(lantern.x), round(lantern.y)), 5)
