"""測試共用設定：用「假的」顯示驅動，不開真視窗也能跑（CI、雲端都可以）。"""
import os
import sys
from collections import defaultdict

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402
import pytest  # noqa: E402


def make_keys(*pressed):
    """模擬 pygame.key.get_pressed()：沒列出的鍵都是 False。"""
    keys = defaultdict(bool)
    for k in pressed:
        keys[k] = True
    return keys


@pytest.fixture
def pygame_ready():
    pygame.init()
    yield
    pygame.quit()
