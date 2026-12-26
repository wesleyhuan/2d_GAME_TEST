"""執行方式：python main.py"""
import os

import pygame

from emberwatch.audio import Audio
from emberwatch.game import Game

# 最高分存在 main.py 旁邊的 highscore.json（已加進 .gitignore，不會被上傳）
SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.json")


def main() -> None:
    # 在 pygame.init() 之前設定音效：單聲道 16-bit、小緩衝區 → 音效延遲比較短
    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    try:
        Game(audio=Audio(), save_path=SAVE_PATH).run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
