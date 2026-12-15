"""空間分格 (Spatial Hash Grid)。

問題：
    300 隻敵人、30 顆火球，每顆火球都和每隻敵人比一次 = 9,000 次距離計算。
    敵人互相推開更慘：300 × 300 = 90,000 次。而且數量加倍，計算量變 4 倍。

想法：
    把地圖切成一格一格（像棋盤），每隻敵人只登記在自己所在的那一格。
    要找「某個點附近的敵人」時，只翻那個點周圍幾格，遠處的格子根本不看。
    就像找人時先看「同一條街」，不必把整個城市的人都問一遍。

格子用 dict 存：key 是格子座標 (cx, cy)，value 是那格裡的東西。
沒有東西的格子不佔記憶體，所以地圖可以無限大。
"""
import math

import pygame


class SpatialGrid:
    def __init__(self, cell_size: float):
        self.cell_size = cell_size
        self.cells: dict[tuple[int, int], list] = {}
        # 統計：查詢時一共「拿出來比距離」的物件數。用來在測試裡證明真的有變快。
        self.checks = 0

    def cell_of(self, pos) -> tuple[int, int]:
        # floor 而不是 int()：int(-0.5) 是 0，但 -0.5 其實在第 -1 格
        return (math.floor(pos[0] / self.cell_size), math.floor(pos[1] / self.cell_size))

    def clear(self) -> None:
        self.cells.clear()

    def insert(self, obj) -> None:
        self.cells.setdefault(self.cell_of(obj.pos), []).append(obj)

    def rebuild(self, objects) -> None:
        """每幀敵人都在動，最簡單的作法是整個清掉重建（只要 O(n)，很便宜）。"""
        self.clear()
        for obj in objects:
            self.insert(obj)

    def query_radius(self, pos, radius: float):
        """回傳「可能」在 radius 內的物件（候選人）。

        只保證不漏掉，不保證每個都在範圍內——呼叫的人要自己再精確比一次距離。
        做法：算出圓的外接正方形蓋到哪些格子，把那些格子裡的東西都拿出來。
        """
        x0, y0 = self.cell_of((pos[0] - radius, pos[1] - radius))
        x1, y1 = self.cell_of((pos[0] + radius, pos[1] + radius))
        cells = self.cells
        for cx in range(x0, x1 + 1):
            for cy in range(y0, y1 + 1):
                bucket = cells.get((cx, cy))
                if bucket:
                    self.checks += len(bucket)
                    yield from bucket

    def nearest(self, pos, max_range: float | None = None, predicate=None):
        """找最近的物件：從自己這格開始，一圈一圈往外找。

        第 k 圈 = 和中心格子「橫或直相差 k 格」的那一圈格子。
        第 k+1 圈裡任何一點，離 pos 至少有 k 個格子寬。
        所以掃完第 k 圈後，如果目前最佳距離 ≤ k × 格寬，外面不可能更近，可以停了。
        """
        pos = pygame.Vector2(pos)
        if not self.cells:
            return None
        cx, cy = self.cell_of(pos)
        best = None
        best_d2 = math.inf if max_range is None else max_range * max_range

        if max_range is None:
            # 沒有射程限制：最多掃到能涵蓋所有非空格子的那一圈
            max_ring = max(max(abs(x - cx), abs(y - cy)) for x, y in self.cells)
        else:
            max_ring = math.ceil(max_range / self.cell_size) + 1

        for k in range(max_ring + 1):
            for cell in self._ring(cx, cy, k):
                bucket = self.cells.get(cell)
                if not bucket:
                    continue
                self.checks += len(bucket)
                for obj in bucket:
                    if predicate is not None and not predicate(obj):
                        continue
                    d2 = pos.distance_squared_to(obj.pos)
                    if d2 <= best_d2:
                        best, best_d2 = obj, d2
            if best is not None and best_d2 <= (k * self.cell_size) ** 2:
                break
        return best

    # 「往前」的四個鄰居：右、左下、下、右下。
    # 每一格只和這四格配對，加上格子自己內部，所有相鄰的格子對剛好各被看一次。
    FORWARD_NEIGHBORS = ((1, 0), (-1, 1), (0, 1), (1, 1))

    def candidate_pairs(self):
        """列出所有「可能」靠得很近的 (a, b) 配對，每一對只出現一次。

        前提：格子邊長 ≥ 想檢查的最大距離。這樣靠得夠近的兩個物件
        一定在同一格或相鄰格，不會漏掉。
        """
        cells = self.cells
        for (cx, cy), bucket in cells.items():
            n = len(bucket)
            for i in range(n):                    # 同一格裡兩兩配對
                a = bucket[i]
                for j in range(i + 1, n):
                    yield a, bucket[j]
            for dx, dy in self.FORWARD_NEIGHBORS:  # 和四個「往前」的鄰居配對
                other = cells.get((cx + dx, cy + dy))
                if other:
                    for a in bucket:
                        for b in other:
                            yield a, b

    @staticmethod
    def _ring(cx: int, cy: int, k: int):
        """列出第 k 圈的所有格子（k=0 就是中心那一格）。"""
        if k == 0:
            yield (cx, cy)
            return
        for x in range(cx - k, cx + k + 1):      # 上下兩條邊
            yield (x, cy - k)
            yield (x, cy + k)
        for y in range(cy - k + 1, cy + k):      # 左右兩條邊（扣掉角落，避免重複）
            yield (cx - k, y)
            yield (cx + k, y)
