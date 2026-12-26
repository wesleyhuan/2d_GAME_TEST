"""經驗寶石：餘燼結晶 Ember Shard。

敵人死掉的地方會留下一顆。玩家靠近到 PICKUP_RANGE 內，
寶石就被「吸」過來；碰到玩家就算撿到。
"""
import pygame

from . import settings


class Gem:
    def __init__(self, pos, value: int = settings.GEM_VALUE):
        self.pos = pygame.Vector2(pos)
        self.value = value
        # 經驗值越高的寶石越大顆
        self.radius = settings.GEM_RADIUS + (3 if value >= 5 else 0)
        self.pulled = False      # 一旦被吸住就不會掉下來，就算玩家又跑遠
        self.collected = False

    def update(self, dt: float, player_pos, pickup_range: float, player_radius: float) -> int:
        """回傳這一幀撿到的經驗值（沒撿到就是 0）。"""
        to_player = pygame.Vector2(player_pos) - self.pos
        dist = to_player.length()
        if dist <= pickup_range:
            self.pulled = True
        if self.pulled:
            step = settings.GEM_PULL_SPEED * dt
            if dist <= step:
                self.pos.update(player_pos)
                dist = 0
            else:
                self.pos += to_player / dist * step
                dist -= step
        if dist <= player_radius + self.radius:
            self.collected = True
            return self.value
        return 0

    def draw(self, surface, camera) -> None:
        c = camera.world_to_screen(self.pos)
        r = self.radius
        # 菱形：上、右、下、左四個點
        points = [(c.x, c.y - r - 2), (c.x + r, c.y), (c.x, c.y + r + 2), (c.x - r, c.y)]
        color = settings.COLOR_GEM_BIG if self.value >= 5 else settings.COLOR_GEM
        pygame.draw.polygon(surface, color, points)
