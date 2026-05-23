import pygame
from . import patch_method


def install(game, settings):
    game._paused = False

    def enhanced_handle_key(self, original, key):
        if key == pygame.K_p and self.state == "playing":
            self._paused = not self._paused
            if self._paused:
                self.status_text = "游戏暂停"
            else:
                self.status_text = "游戏继续"
            return
        if not self._paused:
            original(key)

    patch_method(game, 'handle_key', enhanced_handle_key)

    def enhanced_handle_click(self, original, pos):
        if not self._paused:
            original(pos)

    patch_method(game, 'handle_click', enhanced_handle_click)

    def enhanced_update(self, original, dt):
        if self._paused:
            return
        original(dt)

    patch_method(game, 'update', enhanced_update)

    def enhanced_draw_game(self, original):
        original()
        if self._paused:
            overlay = pygame.Surface((self.screen.get_width(), self.screen.get_height()), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            self.screen.blit(overlay, (0, 0))
            text = self.assets.big_font.render("暂停", True, (255, 255, 255))
            self.screen.blit(text, text.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2)))
            hint = self.assets.small_font.render("按 P 继续游戏", True, (200, 200, 200))
            self.screen.blit(hint, hint.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2 + 60)))

    patch_method(game, 'draw_game', enhanced_draw_game)
