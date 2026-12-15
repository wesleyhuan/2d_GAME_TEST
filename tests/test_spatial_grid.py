import random

import pygame
import pytest

from emberwatch.enemy import Enemy
from emberwatch.separation import separate
from emberwatch.spatial_grid import SpatialGrid
from emberwatch.weapon import Projectile, find_nearest, resolve_hits


def scatter(n, rng, spread=2000):
    return [Enemy(rng.uniform(-spread, spread), rng.uniform(-spread, spread)) for _ in range(n)]


# ---- 基本：登記到正確的格子 ----
def test_cell_of_handles_negative_coordinates():
    g = SpatialGrid(64)
    assert g.cell_of((0, 0)) == (0, 0)
    assert g.cell_of((63.9, 64)) == (0, 1)
    assert g.cell_of((-0.5, -64)) == (-1, -1)      # int() 會錯算成 0，所以要用 floor


def test_ring_lists_each_cell_once():
    for k in range(4):
        cells = list(SpatialGrid._ring(0, 0, k))
        assert len(cells) == len(set(cells)) == (1 if k == 0 else 8 * k)
        assert all(max(abs(x), abs(y)) == k for x, y in cells)


# ---- 正確性：和「一個一個比」的標準答案完全一致 ----
@pytest.mark.parametrize("seed", range(20))
def test_query_radius_never_misses_anything(seed):
    rng = random.Random(seed)
    enemies = scatter(300, rng)
    g = SpatialGrid(64)
    g.rebuild(enemies)
    center = pygame.Vector2(rng.uniform(-2000, 2000), rng.uniform(-2000, 2000))
    r = rng.uniform(10, 400)
    truth = {id(e) for e in enemies if e.pos.distance_to(center) <= r}
    found = {id(e) for e in g.query_radius(center, r) if e.pos.distance_to(center) <= r}
    assert found == truth


@pytest.mark.parametrize("seed", range(30))
@pytest.mark.parametrize("max_range", [None, 150, 600])
def test_nearest_matches_brute_force(seed, max_range):
    rng = random.Random(seed)
    enemies = scatter(rng.randint(0, 200), rng)
    for e in rng.sample(enemies, len(enemies) // 4):
        e.hp = 0                                     # 一些死掉的，要被跳過
    g = SpatialGrid(64)
    g.rebuild(enemies)
    origin = (rng.uniform(-2500, 2500), rng.uniform(-2500, 2500))
    expected = find_nearest(origin, enemies, max_range)
    got = g.nearest(origin, max_range, predicate=lambda e: e.alive)
    if expected is None:
        assert got is None
    else:
        # 距離一樣就算對（兩隻剛好等距時，挑哪隻都可以）
        assert got.pos.distance_to(origin) == pytest.approx(expected.pos.distance_to(origin))


def test_resolve_hits_same_result_with_or_without_grid():
    rng = random.Random(3)
    results = []
    for use_grid in (False, True):
        r = random.Random(3)
        enemies = scatter(400, r, spread=500)
        bolts = [Projectile((r.uniform(-500, 500), r.uniform(-500, 500)), (1, 0)) for _ in range(80)]
        g = SpatialGrid(64)
        g.rebuild(enemies)
        kills = resolve_hits(bolts, enemies, g if use_grid else None)
        results.append((kills, [e.hp for e in enemies], [b.alive for b in bolts]))
    assert results[0] == results[1]


# ---- 效能：用「比了幾次距離」來量，不用計時（計時在不同電腦上會不穩） ----
def test_grid_does_far_fewer_checks_than_brute_force():
    rng = random.Random(0)
    enemies = scatter(2000, rng)
    g = SpatialGrid(64)
    g.rebuild(enemies)
    bolts = [Projectile((rng.uniform(-2000, 2000), rng.uniform(-2000, 2000)), (1, 0))
             for _ in range(100)]
    resolve_hits(bolts, enemies, g)
    brute = len(bolts) * len(enemies)               # 200,000
    assert g.checks < brute / 50


def test_nearest_stops_early_when_target_is_close():
    rng = random.Random(1)
    enemies = scatter(2000, rng) + [Enemy(5, 5)]
    g = SpatialGrid(64)
    g.rebuild(enemies)
    g.checks = 0
    assert g.nearest((0, 0)) is enemies[-1]
    assert g.checks < 30                             # 只翻了中心附近幾格


# ---- 敵人互相推開 ----
def test_overlapping_enemies_are_pushed_apart():
    a, b = Enemy(0, 0), Enemy(10, 0)                # 半徑各 12，重疊 14
    g = SpatialGrid(64)
    g.rebuild([a, b])
    before = a.pos.distance_to(b.pos)
    separate([a, b], g, strength=1.0)
    assert a.pos.distance_to(b.pos) == pytest.approx(a.radius + b.radius)
    assert a.pos.distance_to(b.pos) > before
    assert (a.pos + b.pos) / 2 == pygame.Vector2(5, 0)   # 各推一半，中點不變


def test_far_apart_enemies_are_untouched():
    a, b = Enemy(0, 0), Enemy(100, 0)
    g = SpatialGrid(64)
    g.rebuild([a, b])
    separate([a, b], g)
    assert a.pos == pygame.Vector2(0, 0) and b.pos == pygame.Vector2(100, 0)


def test_exactly_stacked_enemies_still_separate():
    a, b = Enemy(50, 50), Enemy(50, 50)
    g = SpatialGrid(64)
    g.rebuild([a, b])
    separate([a, b], g, strength=1.0)
    assert a.pos.distance_to(b.pos) > 0


def test_separation_is_deterministic():
    """同樣的起始狀態，推完的結果每次都要一模一樣（遊戲才能重現、測試才穩定）。"""
    def run():
        rng = random.Random(9)
        enemies = [Enemy(rng.uniform(-40, 40), rng.uniform(-40, 40)) for _ in range(60)]
        enemies += [Enemy(0, 0) for _ in range(5)]    # 幾隻完全疊在一起
        g = SpatialGrid(64)
        for _ in range(20):
            g.rebuild(enemies)
            separate(enemies, g)
        return [tuple(e.pos) for e in enemies]
    assert run() == run()


@pytest.mark.parametrize("seed", range(10))
def test_candidate_pairs_find_every_close_pair_exactly_once(seed):
    rng = random.Random(seed)
    enemies = scatter(300, rng, spread=300)
    g = SpatialGrid(64)
    g.rebuild(enemies)
    pairs = [frozenset((id(a), id(b))) for a, b in g.candidate_pairs()]
    assert len(pairs) == len(set(pairs))                       # 沒有重複
    close = {frozenset((id(a), id(b)))
             for i, a in enumerate(enemies) for b in enemies[i + 1:]
             if a.pos.distance_to(b.pos) < 64}
    assert close <= set(pairs)                                 # 沒有漏掉
