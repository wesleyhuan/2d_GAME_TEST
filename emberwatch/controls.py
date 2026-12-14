"""把「按了哪些鍵」轉成「要往哪個方向走」。

這裡刻意寫成純函式（不需要開視窗），所以很好寫測試。
"""
import pygame

# 每個方向對應的按鍵；同時支援 WASD 與方向鍵
KEYS_UP = (pygame.K_w, pygame.K_UP)
KEYS_DOWN = (pygame.K_s, pygame.K_DOWN)
KEYS_LEFT = (pygame.K_a, pygame.K_LEFT)
KEYS_RIGHT = (pygame.K_d, pygame.K_RIGHT)


def _any_pressed(keys, key_group):
    return any(keys[k] for k in key_group)


def move_direction(keys) -> pygame.Vector2:
    """回傳長度為 0 或 1 的方向向量。

    keys：任何可以用 keys[按鍵常數] 取得 True/False 的物件，
    例如 pygame.key.get_pressed() 的回傳值，或測試裡的 dict。

    注意：pygame 的螢幕座標 y 軸是「往下為正」，所以「上」是 y = -1。
    """
    x = _any_pressed(keys, KEYS_RIGHT) - _any_pressed(keys, KEYS_LEFT)
    y = _any_pressed(keys, KEYS_DOWN) - _any_pressed(keys, KEYS_UP)
    direction = pygame.Vector2(x, y)
    # 斜著走時向量長度是 √2 ≈ 1.414，不正規化的話斜走會比直走快 41%
    if direction.length_squared() > 0:
        direction = direction.normalize()
    return direction
