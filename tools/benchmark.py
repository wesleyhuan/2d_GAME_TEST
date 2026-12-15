"""比較「一個一個比」和「空間分格」的速度。

執行：python tools/benchmark.py
每種敵人數量都跑一樣的工作：找最近的敵人 + 100 顆火球判定命中 + 敵人互相推開。
"""
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from emberwatch import settings  # noqa: E402
from emberwatch.enemy import Enemy  # noqa: E402
from emberwatch.spatial_grid import SpatialGrid  # noqa: E402
from emberwatch.weapon import Projectile, find_nearest, resolve_hits  # noqa: E402


def make_world(n, seed=0):
    rng = random.Random(seed)
    spread = 400 + n ** 0.5 * 20          # 敵人越多，場地越大，密度差不多
    enemies = [Enemy(rng.uniform(-spread, spread), rng.uniform(-spread, spread)) for _ in range(n)]
    bolts = [Projectile((rng.uniform(-spread, spread), rng.uniform(-spread, spread)), (1, 0))
             for _ in range(100)]
    return enemies, bolts


def brute_separate(enemies):
    for i, a in enumerate(enemies):
        for b in enemies[i + 1:]:
            reach = a.radius + b.radius
            if a.pos.distance_squared_to(b.pos) < reach * reach:
                pass                      # 只量「找出重疊的對」要多久


def frame_brute(enemies, bolts):
    find_nearest((0, 0), enemies, settings.BOLT_RANGE)
    resolve_hits(bolts, enemies)
    brute_separate(enemies)


def frame_grid(enemies, bolts):
    from emberwatch.separation import separate
    grid = SpatialGrid(settings.GRID_CELL_SIZE)
    grid.rebuild(enemies)
    grid.nearest((0, 0), settings.BOLT_RANGE, predicate=lambda e: e.alive)
    resolve_hits(bolts, enemies, grid)
    separate(enemies, grid, strength=0.0)   # strength 0：只找、不推，和上面公平比較


def timed(fn, n, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        enemies, bolts = make_world(n)
        start = time.perf_counter()
        fn(enemies, bolts)
        best = min(best, time.perf_counter() - start)
    return best * 1000


if __name__ == "__main__":
    budget = 1000 / settings.FPS
    print(f"一幀的時間預算：{budget:.1f} ms（{settings.FPS} FPS）\n")
    print(f"{'敵人數':>6} | {'逐一比對':>10} | {'空間分格':>10} | {'加速':>6}")
    print("-" * 44)
    for n in (100, 300, 1000, 2000):
        brute = timed(frame_brute, n)
        grid = timed(frame_grid, n)
        print(f"{n:>6} | {brute:>8.1f}ms | {grid:>8.1f}ms | {brute / grid:>5.1f}x")
