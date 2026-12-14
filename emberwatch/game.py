"""遊戲主迴圈：處理輸入 → 更新 → 繪製，一直重複。"""
import pygame

from . import settings
from .camera import Camera
from .controls import move_direction
from .player import Player
from .spawner import Spawner
from .weapon import BoltWeapon, resolve_hits


class Game:
    def __init__(self, screen: pygame.Surface | None = None, rng=None):
        if screen is None:
            screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
            pygame.display.set_caption(settings.TITLE)
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 22)  # None = pygame 內建字型
        self.running = True

        self.player = Player(0, 0)
        w, h = self.screen.get_size()
        self.camera = Camera(w, h, settings.CAMERA_FOLLOW_SHARPNESS)
        self.camera.snap_to(self.player.pos)

        self.enemies = []
        self.spawner = Spawner((w, h), rng=rng)

        self.weapon = BoltWeapon()
        self.projectiles = []
        self.kills = 0

    # ---- 1. 輸入 ----
    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False

    # ---- 2. 更新 ----
    def update(self, dt: float, keys) -> None:
        self.player.update(dt, move_direction(keys))
        self.camera.update(dt, self.player.pos)
        # 以「鏡頭看到的中心」為準生成，才能保證生在畫面外
        self.spawner.update(dt, self.camera.view_center, self.enemies)
        for enemy in self.enemies:
            enemy.update(dt, self.player.pos)

        # 自動攻擊：開火 → 火球飛行 → 判定命中 → 清掉死掉的東西
        self.projectiles += self.weapon.update(dt, self.player.pos, self.enemies)
        for proj in self.projectiles:
            proj.update(dt)
        self.kills += resolve_hits(self.projectiles, self.enemies)
        # 用 list comprehension 重建 list，比在迴圈中邊跑邊刪安全
        self.enemies = [e for e in self.enemies if e.alive]
        self.projectiles = [p for p in self.projectiles if p.alive]

    # ---- 3. 繪製 ----
    def draw_ground(self) -> None:
        """畫無限延伸的格線。只畫畫面看得到的那幾條，不管世界多大都很省。"""
        tile = settings.GROUND_TILE
        w, h = self.screen.get_size()
        ox, oy = self.camera.offset
        # 第一條線的世界座標 = 不超過 offset 的最大 tile 倍數
        start_x = int(ox // tile) * tile
        start_y = int(oy // tile) * tile
        for wx in range(start_x, int(ox + w) + tile, tile):
            sx = round(wx - ox)
            color = settings.COLOR_GRID_ORIGIN if wx == 0 else settings.COLOR_GRID
            pygame.draw.line(self.screen, color, (sx, 0), (sx, h))
        for wy in range(start_y, int(oy + h) + tile, tile):
            sy = round(wy - oy)
            color = settings.COLOR_GRID_ORIGIN if wy == 0 else settings.COLOR_GRID
            pygame.draw.line(self.screen, color, (0, sy), (w, sy))

    def draw(self) -> None:
        self.screen.fill(settings.COLOR_BG)
        self.draw_ground()
        for enemy in self.enemies:
            enemy.draw(self.screen, self.camera, self.player.pos)
        self.player.draw(self.screen, self.camera)
        for proj in self.projectiles:
            proj.draw(self.screen, self.camera)
        info = (f"pos ({self.player.pos.x:7.1f}, {self.player.pos.y:7.1f})   "
                f"enemies {len(self.enemies):3d}   kills {self.kills:4d}   "
                f"FPS {self.clock.get_fps():4.0f}   WASD / arrows to move, Esc to quit")
        self.screen.blit(self.font.render(info, True, settings.COLOR_TEXT), (10, 10))

    def step(self, dt: float, keys) -> None:
        """跑一幀（測試也會直接呼叫這個）。"""
        self.update(min(dt, settings.MAX_DT), keys)
        self.draw()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000.0  # 毫秒 → 秒
            self.handle_events()
            self.step(dt, pygame.key.get_pressed())
            pygame.display.flip()
