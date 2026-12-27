"""碎片特效：敵人被打倒時噴出幾片小碎片，往外飛、慢慢變小、然後消失。

純裝飾，不影響遊戲結果，所以用自己的亂數產生器（不和生成敵人共用），
這樣加了特效之後，同一個種子生出來的敵人還是一模一樣。
"""
import math
import random

import pygame

from . import settings


class Particle:
    __slots__ = ("pos", "vel", "life", "max_life", "color", "size")

    def __init__(self, pos, vel, life, color, size):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.life = self.max_life = life
        self.color = color
        self.size = size

    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        self.vel *= 0.90 ** (dt * 60)       # 空氣阻力：每幀（以 60 FPS 計）速度剩 90%
        self.life -= dt

    @property
    def alive(self) -> bool:
        return self.life > 0


class ParticleSystem:
    def __init__(self, seed: int = 0, limit: int = settings.MAX_PARTICLES):
        self.rng = random.Random(seed)
        self.limit = limit
        self.particles: list[Particle] = []

    def burst(self, pos, color, count: int = settings.KILL_PARTICLES, speed: float = 160.0) -> None:
        room = self.limit - len(self.particles)
        for _ in range(min(count, room)):        # 滿了就少噴幾片，不要硬塞
            angle = self.rng.uniform(0, math.tau)
            v = pygame.Vector2(math.cos(angle), math.sin(angle)) * self.rng.uniform(0.4, 1.0) * speed
            life = self.rng.uniform(0.25, 0.5)
            self.particles.append(Particle(pos, v, life, color, self.rng.choice((2, 3, 4))))

    def update(self, dt: float) -> None:
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

    def draw(self, surface, camera) -> None:
        for p in self.particles:
            c = camera.world_to_screen(p.pos)
            size = max(1, round(p.size * p.life / p.max_life))   # 越接近消失越小
            pygame.draw.rect(surface, p.color, (round(c.x) - size // 2, round(c.y) - size // 2,
                                                size, size))
