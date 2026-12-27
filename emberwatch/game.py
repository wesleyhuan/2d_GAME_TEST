"""遊戲主迴圈：處理輸入 → 更新 → 繪製，一直重複。

遊戲有三種狀態：
    遊玩中     —— 正常更新世界
    選升級中   —— self.choices 不是空的：世界暫停，等玩家三選一
    遊戲結束   —— self.game_over 為 True：世界暫停，顯示成績，可以按 R 重來
"""
import random

import pygame

from . import settings, ui
from .audio import Audio
from .camera import Camera
from .controls import move_direction
from .enemy_types import MAX_ENEMY_RADIUS
from .fonts import Fonts
from .gems import Gem
from .highscore import load_best, save_best
from .orbit import OrbitWeapon
from .particles import ParticleSystem
from .player import Player
from .progression import Experience
from .separation import separate
from .spatial_grid import SpatialGrid
from .spawner import Spawner
from .upgrades import roll_choices
from .weapon import BoltWeapon, resolve_hits

CHOICE_KEYS = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2,
               pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2}
RESTART_KEYS = (pygame.K_r, pygame.K_RETURN, pygame.K_KP_ENTER)
PAUSE_KEYS = (pygame.K_p, pygame.K_PAUSE)


class Game:
    def __init__(self, screen: pygame.Surface | None = None, rng=None,
                 audio: Audio | None = None, save_path: str | None = None):
        if screen is None:
            screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
            pygame.display.set_caption(settings.TITLE)
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.fonts = Fonts()
        self.running = True
        self.rng = rng or random.Random()
        # 測試時不傳 audio → 靜音；main.py 會傳入真的 Audio()
        self.audio = audio or Audio(enabled=False)
        self.save_path = save_path
        self.best_score = load_best(save_path)
        self.reset()

    def reset(self) -> None:
        """把「這一局」的所有狀態歸零。開局和按 R 重來都呼叫這個。"""
        self.player = Player(0, 0)
        w, h = self.screen.get_size()
        self.camera = Camera(w, h, settings.CAMERA_FOLLOW_SHARPNESS)
        self.camera.snap_to(self.player.pos)

        self.enemies = []
        self.grid = SpatialGrid(settings.GRID_CELL_SIZE)
        self.spawner = Spawner((w, h), rng=self.rng)

        self.weapon = BoltWeapon()
        self.orbit = OrbitWeapon()
        self.projectiles = []
        self.particles = ParticleSystem()

        self.gems = []
        self.pickup_range = settings.PICKUP_RANGE
        self.exp = Experience()
        self.pending_levelups = 0     # 還沒選的升級次數（連升好幾級時會 >1）
        self.choices = []             # 目前畫面上的三張卡；空 list = 沒在選
        self.upgrade_levels = {}      # {升級 key: 拿了幾次}

        self.elapsed = 0.0            # 這一局存活了幾秒
        self.kills = 0
        self.kill_score = 0           # 打倒敵人得到的分數
        self.game_over = False
        self.new_record = False
        self.user_paused = False      # 玩家按 P 暫停
        self._sounds = set()          # 這一幀要播的音效（同一種一幀只播一次）

    # ---- 分數 ----
    @property
    def score(self) -> int:
        return self.kill_score + int(self.elapsed) * settings.SCORE_PER_SECOND

    @property
    def choosing(self) -> bool:
        return bool(self.choices)

    @property
    def paused(self) -> bool:
        return self.choosing or self.game_over or self.user_paused

    def toggle_pause(self) -> None:
        # 選升級或遊戲結束時本來就停著，按 P 不做事
        if not (self.choosing or self.game_over):
            self.user_paused = not self.user_paused

    # ---- 1. 輸入 ----
    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_m:
                    self.audio.toggle_mute()
                elif event.key in PAUSE_KEYS:
                    self.toggle_pause()
                elif self.game_over and event.key in RESTART_KEYS:
                    self.reset()
                elif self.choosing and event.key in CHOICE_KEYS:
                    self.choose(CHOICE_KEYS[event.key])
            elif event.type == pygame.WINDOWFOCUSLOST:
                # 切到別的視窗時自動暫停，回來不會發現自己已經被圍死
                if not (self.choosing or self.game_over):
                    self.user_paused = True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.choosing:
                for i, rect in enumerate(self.card_rects()):
                    if rect.collidepoint(event.pos):
                        self.choose(i)

    # ---- 升級 ----
    def card_rects(self) -> list:
        return ui.card_rects(self)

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
    def sound(self, name: str) -> None:
        self._sounds.add(name)

    def update(self, dt: float, keys) -> None:
        if self.paused:
            return                            # 選升級或遊戲結束時，整個世界暫停
        self.elapsed += dt

        direction = move_direction(keys)
        self.player.update(dt, direction)
        self.camera.update(dt, self.player.pos)
        # 以「鏡頭看到的中心」為準生成，才能保證生在畫面外；
        # 傳入前進方向，讓一部分敵人從前方堵過來
        self.spawner.update(dt, self.camera.view_center, self.enemies, ahead=direction)
        for enemy in self.enemies:
            enemy.update(dt, self.player.pos)

        # 空間分格：每幀依敵人新位置重建 → 推開重疊的 → 再重建一次（位置剛被推動過）
        self.grid.rebuild(self.enemies)
        separate(self.enemies, self.grid)
        self.grid.rebuild(self.enemies)

        # 武器一：燼火彈（自動射最近的敵人）
        shots = self.weapon.update(dt, self.player.pos, self.enemies, self.grid)
        if shots:
            self.projectiles += shots
            self.sound("shoot")
        for proj in self.projectiles:
            proj.update(dt)
        alive_before = sum(p.alive for p in self.projectiles)
        resolve_hits(self.projectiles, self.enemies, self.grid)
        hits = alive_before - sum(p.alive for p in self.projectiles)
        # 武器二：守燈螢（繞身灼燒）
        hits += self.orbit.update(dt, self.player.pos, self.grid)
        if hits:
            self.sound("hit")

        # 結算死掉的敵人：計分、掉寶石（不管被哪種武器打死都走這裡）
        for enemy in self.enemies:
            if not enemy.alive:
                self.kills += 1
                self.kill_score += enemy.kind.score
                self.gems.append(Gem(enemy.pos, value=enemy.kind.xp))
                self.particles.burst(enemy.pos, enemy.kind.color,
                                     count=settings.KILL_PARTICLES * (2 if enemy.radius >= 16 else 1))
                self.sound("kill")

        # 敵人碰到玩家：扣血（無敵時間內不重複扣）
        self.check_contact_damage()

        # 寶石：吸過來 → 撿起 → 加經驗
        gained_xp = 0
        for gem in self.gems:
            gained_xp += gem.update(dt, self.player.pos, self.pickup_range, self.player.radius)
        if gained_xp:
            self.sound("pickup")
            levels = self.exp.add(gained_xp)
            if levels:
                self.pending_levelups += levels
                self.sound("levelup")
                self.open_next_choice()

        self.particles.update(dt)

        # 用 list comprehension 重建 list，比在迴圈中邊跑邊刪安全
        self.enemies = [e for e in self.enemies if e.alive]
        self.projectiles = [p for p in self.projectiles if p.alive]
        self.gems = [g for g in self.gems if not g.collected]

        if not self.player.alive:
            self.end_game()

    def check_contact_damage(self) -> None:
        p = self.player
        worst = 0
        for enemy in self.grid.query_radius(p.pos, p.radius + MAX_ENEMY_RADIUS):
            reach = p.radius + enemy.radius
            if enemy.alive and p.pos.distance_squared_to(enemy.pos) < reach * reach:
                worst = max(worst, enemy.damage)   # 被好幾隻同時碰到：只算傷害最高的那一下
        if worst and p.take_damage(worst):
            self.sound("hurt")

    def end_game(self) -> None:
        self.game_over = True
        self.choices = []
        self.pending_levelups = 0
        if self.score > self.best_score:
            self.best_score = self.score
            self.new_record = True
            save_best(self.save_path, self.score)
        self.sound("gameover")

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
        for gem in self.gems:
            gem.draw(self.screen, self.camera)
        for enemy in self.enemies:
            enemy.draw(self.screen, self.camera, self.player.pos)
        self.player.draw(self.screen, self.camera)
        self.player.draw_health_bar(self.screen, self.camera)
        self.orbit.draw(self.screen, self.camera, self.player.pos)
        for proj in self.projectiles:
            proj.draw(self.screen, self.camera)
        self.particles.draw(self.screen, self.camera)
        ui.draw_hurt_flash(self)
        ui.draw_hud(self)
        if self.game_over:
            ui.draw_game_over(self)
        elif self.choosing:
            ui.draw_level_up(self)
        elif self.user_paused:
            ui.draw_pause(self)

    def step(self, dt: float, keys) -> None:
        """跑一幀（測試也會直接呼叫這個）。"""
        self.update(min(dt, settings.MAX_DT), keys)
        self.draw()
        for name in self._sounds:
            self.audio.play(name)
        self._sounds.clear()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000.0  # 毫秒 → 秒
            self.handle_events()
            self.step(dt, pygame.key.get_pressed())
            pygame.display.flip()
