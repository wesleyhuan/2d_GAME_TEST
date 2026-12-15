"""遊戲主迴圈：處理輸入 → 更新 → 繪製，一直重複。

第 4 步多了一個「狀態」：
    playing  —— 正常遊玩
    升級選擇 —— self.choices 不是空的時候，世界暫停，等玩家三選一
"""
import random

import pygame

from . import settings
from .camera import Camera
from .controls import move_direction
from .fonts import Fonts
from .gems import Gem
from .player import Player
from .progression import Experience
from .separation import separate
from .spatial_grid import SpatialGrid
from .spawner import Spawner
from .upgrades import roll_choices
from .weapon import BoltWeapon, resolve_hits

CHOICE_KEYS = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2,
               pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2}


class Game:
    def __init__(self, screen: pygame.Surface | None = None, rng=None):
        if screen is None:
            screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
            pygame.display.set_caption(settings.TITLE)
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.fonts = Fonts()
        self.running = True
        self.rng = rng or random.Random()

        self.player = Player(0, 0)
        w, h = self.screen.get_size()
        self.camera = Camera(w, h, settings.CAMERA_FOLLOW_SHARPNESS)
        self.camera.snap_to(self.player.pos)

        self.enemies = []
        self.grid = SpatialGrid(settings.GRID_CELL_SIZE)
        self.spawner = Spawner((w, h), rng=self.rng)

        self.weapon = BoltWeapon()
        self.projectiles = []
        self.kills = 0

        self.gems = []
        self.pickup_range = settings.PICKUP_RANGE
        self.exp = Experience()
        self.pending_levelups = 0     # 還沒選的升級次數（連升好幾級時會 >1）
        self.choices = []             # 目前畫面上的三張卡；空 list = 沒在選
        self.upgrade_levels = {}      # {升級 key: 拿了幾次}

    @property
    def choosing(self) -> bool:
        return bool(self.choices)

    # ---- 1. 輸入 ----
    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif self.choosing and event.key in CHOICE_KEYS:
                    self.choose(CHOICE_KEYS[event.key])
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.choosing:
                for i, rect in enumerate(self.card_rects()):
                    if rect.collidepoint(event.pos):
                        self.choose(i)

    # ---- 升級 ----
    def open_next_choice(self) -> None:
        if self.pending_levelups > 0 and not self.choosing:
            self.choices = roll_choices(self.upgrade_levels, self.rng)
            if not self.choices:              # 全部滿級：沒得選，直接略過
                self.pending_levelups = 0

    def choose(self, index: int) -> None:
        if not (0 <= index < len(self.choices)):
            return
        upgrade = self.choices[index]
        upgrade.apply(self)
        self.upgrade_levels[upgrade.key] = self.upgrade_levels.get(upgrade.key, 0) + 1
        self.choices = []
        self.pending_levelups -= 1
        self.open_next_choice()               # 連升多級：馬上跳下一組

    # ---- 2. 更新 ----
    def update(self, dt: float, keys) -> None:
        if self.choosing:
            return                            # 選升級時整個世界暫停

        self.player.update(dt, move_direction(keys))
        self.camera.update(dt, self.player.pos)
        # 以「鏡頭看到的中心」為準生成，才能保證生在畫面外
        self.spawner.update(dt, self.camera.view_center, self.enemies)
        for enemy in self.enemies:
            enemy.update(dt, self.player.pos)

        # 空間分格：每幀依敵人新位置重建 → 推開重疊的 → 再重建一次（位置剛被推動過）
        self.grid.rebuild(self.enemies)
        separate(self.enemies, self.grid)
        self.grid.rebuild(self.enemies)

        # 自動攻擊：開火 → 火球飛行 → 判定命中（都只查附近的格子）
        self.projectiles += self.weapon.update(dt, self.player.pos, self.enemies, self.grid)
        for proj in self.projectiles:
            proj.update(dt)
        self.kills += resolve_hits(self.projectiles, self.enemies, self.grid)

        # 死掉的敵人留下寶石
        for enemy in self.enemies:
            if not enemy.alive:
                self.gems.append(Gem(enemy.pos))

        # 寶石：吸過來 → 撿起 → 加經驗
        gained_xp = 0
        for gem in self.gems:
            gained_xp += gem.update(dt, self.player.pos, self.pickup_range, self.player.radius)
        if gained_xp:
            self.pending_levelups += self.exp.add(gained_xp)
            self.open_next_choice()

        # 用 list comprehension 重建 list，比在迴圈中邊跑邊刪安全
        self.enemies = [e for e in self.enemies if e.alive]
        self.projectiles = [p for p in self.projectiles if p.alive]
        self.gems = [g for g in self.gems if not g.collected]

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

    def draw_hud(self) -> None:
        w = self.screen.get_width()
        # 經驗條：最上面一整條
        bar = pygame.Rect(0, 0, w, 8)
        pygame.draw.rect(self.screen, settings.COLOR_XP_BAR_BG, bar)
        pygame.draw.rect(self.screen, settings.COLOR_XP_BAR,
                         (0, 0, round(w * self.exp.progress), 8))
        f = self.fonts
        info = (f"{f.pick('等級', 'Lv')} {self.exp.level}   "
                f"XP {self.exp.xp}/{self.exp.needed}   "
                f"{f.pick('擊殺', 'kills')} {self.kills}   "
                f"{f.pick('敵人', 'enemies')} {len(self.enemies)}   "
                f"FPS {self.clock.get_fps():3.0f}")
        self.screen.blit(f.small.render(info, True, settings.COLOR_TEXT), (10, 14))

    def card_rects(self) -> list:
        w, h = self.screen.get_size()
        card_w, card_h, gap = 220, 200, 24
        total = len(self.choices) * card_w + (len(self.choices) - 1) * gap
        left = (w - total) // 2
        top = h // 2 - card_h // 2 + 30
        return [pygame.Rect(left + i * (card_w + gap), top, card_w, card_h)
                for i in range(len(self.choices))]

    def draw_level_up(self) -> None:
        f = self.fonts
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill(settings.COLOR_OVERLAY)
        self.screen.blit(overlay, (0, 0))

        title = f.title.render(f.pick("燈火更旺了！選一項強化", "Level up! Pick one"),
                               True, settings.COLOR_LANTERN)
        cx = self.screen.get_width() // 2
        first = self.card_rects()[0]
        self.screen.blit(title, title.get_rect(midbottom=(cx, first.top - 24)))

        for i, (rect, up) in enumerate(zip(self.card_rects(), self.choices)):
            pygame.draw.rect(self.screen, settings.COLOR_CARD, rect, border_radius=12)
            pygame.draw.rect(self.screen, settings.COLOR_CARD_BORDER, rect, 2, border_radius=12)
            owned = self.upgrade_levels.get(up.key, 0)
            lines = [
                (f.body, f"[{i + 1}] {f.pick(up.name_zh, up.name_en)}", settings.COLOR_LANTERN),
                (f.small, f.pick(up.desc_zh, up.desc_en), settings.COLOR_TEXT),
                (f.small, f"Lv {owned} → {owned + 1} / {up.max_level}", settings.COLOR_GEM),
            ]
            y = rect.top + 28
            for font, text, color in lines:
                surf = font.render(text, True, color)
                self.screen.blit(surf, surf.get_rect(midtop=(rect.centerx, y)))
                y += surf.get_height() + 22

    def draw(self) -> None:
        self.screen.fill(settings.COLOR_BG)
        self.draw_ground()
        for gem in self.gems:
            gem.draw(self.screen, self.camera)
        for enemy in self.enemies:
            enemy.draw(self.screen, self.camera, self.player.pos)
        self.player.draw(self.screen, self.camera)
        for proj in self.projectiles:
            proj.draw(self.screen, self.camera)
        self.draw_hud()
        if self.choosing:
            self.draw_level_up()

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
