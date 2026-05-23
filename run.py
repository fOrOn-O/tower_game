import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import main
import pygame
from config.game_data import apply_game_data
from config.settings import load_settings
from extensions import install_all


def enhanced_main():
    settings = load_settings()
    apply_game_data(main)
    pygame.init()
    pygame.display.set_caption("塔防守卫战 - 增强版")
    screen = pygame.display.set_mode((main.WIDTH, main.HEIGHT))
    assets = main.Assets()
    game = main.Game(screen, assets)
    install_all(game, settings)
    game.run()


if __name__ == "__main__":
    enhanced_main()
