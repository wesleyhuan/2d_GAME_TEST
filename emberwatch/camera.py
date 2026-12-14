"""跟隨鏡頭。

核心觀念：
    螢幕座標 = 世界座標 - 鏡頭偏移 (offset)
offset 就是「螢幕左上角對應到世界的哪個點」。
只要讓 offset 跟著玩家走，玩家就會一直待在畫面中央，而世界在他腳下捲動。
"""
import math

import pygame


class Camera:
    def __init__(self, screen_width: int, screen_height: int, sharpness: float = 0.0):
        self.half_size = pygame.Vector2(screen_width / 2, screen_height / 2)
        self.offset = pygame.Vector2(0, 0)
        self.sharpness = sharpness  # 0 = 硬跟隨

    def target_offset(self, target_pos: pygame.Vector2) -> pygame.Vector2:
        """讓 target_pos 剛好在畫面正中央所需的 offset。"""
        return pygame.Vector2(target_pos) - self.half_size

    def snap_to(self, target_pos: pygame.Vector2) -> None:
        """立刻對準（遊戲開始時用，避免鏡頭從 (0,0) 慢慢滑過去）。"""
        self.offset = self.target_offset(target_pos)

    def update(self, dt: float, target_pos: pygame.Vector2) -> None:
        goal = self.target_offset(target_pos)
        if self.sharpness <= 0:
            self.offset = goal
            return
        # 平滑跟隨：每幀往目標靠近一個比例 t。
        # 用 1 - e^(-k·dt) 而不是固定 0.1，這樣不同 FPS 下手感一致。
        t = 1.0 - math.exp(-self.sharpness * dt)
        self.offset += (goal - self.offset) * t

    @property
    def view_center(self) -> pygame.Vector2:
        """畫面正中央對應的世界座標（平滑鏡頭時會稍微落後玩家）。"""
        return self.offset + self.half_size

    def world_to_screen(self, world_pos) -> pygame.Vector2:
        return pygame.Vector2(world_pos) - self.offset

    def screen_to_world(self, screen_pos) -> pygame.Vector2:
        return pygame.Vector2(screen_pos) + self.offset
