"""執行方式：python main.py"""
import pygame

from emberwatch.game import Game


def main() -> None:
    pygame.init()
    try:
        Game().run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
