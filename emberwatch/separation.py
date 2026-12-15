"""敵人互相推開：讓牠們圍成一圈，而不是全部疊成一顆。

兩個圓重疊了多少，就沿著兩個圓心的連線把它們各推開一半。
用空間分格只檢查相鄰格子裡的敵人，所以 1000 隻也跑得動。
"""
import pygame

from . import settings

GOLDEN_ANGLE = 137.508   # 黃金角：連續幾個整數乘上它，方向會很平均地散開


def separate(enemies, grid, strength: float = settings.SEPARATION_STRENGTH) -> None:
    """grid 必須已經用 enemies 的目前位置 rebuild 過。"""
    max_reach = max((e.radius for e in enemies), default=0) * 2
    # candidate_pairs 只看相鄰格子，所以格子不能比「最遠會碰到的距離」小
    assert grid.cell_size >= max_reach, "格子太小，會漏掉重疊的敵人"

    stacked = 0
    for a, b in grid.candidate_pairs():
        delta = a.pos - b.pos
        reach = a.radius + b.radius
        d2 = delta.length_squared()
        if d2 >= reach * reach:
            continue
        if d2 == 0:
            # 完全疊在同一點：沒有方向可推，就依序轉黃金角，每一對方向都不同
            stacked += 1
            delta = pygame.Vector2(1, 0).rotate(stacked * GOLDEN_ANGLE)
            dist = 0.0
        else:
            dist = d2 ** 0.5
            delta /= dist
        push = (reach - dist) * 0.5 * strength
        a.pos += delta * push
        b.pos -= delta * push
