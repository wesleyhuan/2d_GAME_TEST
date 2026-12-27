"""用兩個「自動玩家」測試難度，調完數值後可以跑這個看看有沒有調過頭。

執行：python tools/balance.py            （預設每局最多 240 秒、3 個種子）
      python tools/balance.py 600 5      （每局最多 600 秒、5 個種子）

兩個機器人代表兩種極端，真人大概落在中間：
    wander —— 不看敵人，固定繞方框走（很笨，會撞進敵群）
    dodge  —— 只顧著躲：被附近每隻敵人「推開」，越近推越大力
"""
import os
import random
import sys
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from collections import defaultdict  # noqa: E402

import pygame  # noqa: E402

from emberwatch.game import Game  # noqa: E402

PREFER = ("wardfly", "rapid", "twin", "core", "hearth", "steps", "reach", "pull")
ARROWS = (pygame.K_d, pygame.K_s, pygame.K_a, pygame.K_w)


def keys_toward(direction: pygame.Vector2):
    """把一個方向向量轉成 WASD 按鍵（斜向時兩個鍵一起按）。"""
    k = defaultdict(bool)
    x, y = direction
    k[pygame.K_d], k[pygame.K_a] = x > abs(y) * 0.4, x < -abs(y) * 0.4
    k[pygame.K_s], k[pygame.K_w] = y > abs(x) * 0.4, y < -abs(x) * 0.4
    return k


def wander(game, frame):
    k = defaultdict(bool)
    k[ARROWS[(frame // 120) % 4]] = True          # 每 2 秒換一個方向，繞方框
    return k


def dodge(game, frame):
    p = game.player.pos
    push = pygame.Vector2()
    for e in game.grid.query_radius(p, 220):
        d = p - e.pos
        dist2 = d.length_squared()
        if 0 < dist2 < 220 * 220:
            push += d / dist2
    if push.length_squared() == 0:                 # 附近沒敵人：慢慢繞圈撿寶石
        push = pygame.Vector2(1, 0).rotate(game.elapsed * 40)
    return keys_toward(push)


def play(bot, seed, limit):
    game = Game(pygame.Surface((960, 540)), rng=random.Random(seed))
    frame = 0
    while not game.game_over and game.elapsed < limit:
        game.step(1 / 60, bot(game, frame))
        if game.choosing:
            offered = [c.key for c in game.choices]
            game.choose(next((offered.index(p) for p in PREFER if p in offered), 0))
        frame += 1
    return game


if __name__ == "__main__":
    limit = float(sys.argv[1]) if len(sys.argv) > 1 else 240
    seeds = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    pygame.init()
    for bot in (wander, dodge):
        start = time.perf_counter()
        results = [play(bot, seed, limit) for seed in range(1, seeds + 1)]
        times = ", ".join(f"{g.elapsed:5.0f}s" for g in results)
        levels = ", ".join(str(g.exp.level) for g in results)
        print(f"{bot.__name__:>6}: 存活 [{times}]  等級 [{levels}]  "
              f"(上限 {limit:.0f}s，跑了 {time.perf_counter() - start:.0f}s)")
