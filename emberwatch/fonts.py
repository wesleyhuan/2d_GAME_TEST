"""字型：pygame 內建字型沒有中文字，直接寫中文會變成一堆方框。

這裡依序找電腦上常見的中文字型（Windows / macOS / Linux 都列了），
找到就用；都找不到就退回內建字型，畫面改顯示英文。
"""
import pygame

CJK_CANDIDATES = [
    "microsoftjhenghei", "microsoftjhengheiui",   # Windows 微軟正黑體
    "microsoftyahei",                              # Windows 微軟雅黑
    "pingfangtc", "pingfang", "heitisc", "stheitimedium",  # macOS
    "notosanscjktc", "notosanscjk", "notosanstc",  # Linux / Google Noto
    "wenquanyizenhei", "wenquanyizenheimono",      # Linux 文泉驛
]


def find_cjk_font_path() -> str | None:
    for name in CJK_CANDIDATES:
        path = pygame.font.match_font(name)
        if path:
            return path
    return None


class Fonts:
    def __init__(self):
        path = find_cjk_font_path()
        self.has_cjk = path is not None
        self.small = pygame.font.Font(path, 18 if path else 22)
        self.body = pygame.font.Font(path, 22 if path else 26)
        self.title = pygame.font.Font(path, 34 if path else 40)

    def pick(self, zh: str, en: str) -> str:
        return zh if self.has_cjk else en
