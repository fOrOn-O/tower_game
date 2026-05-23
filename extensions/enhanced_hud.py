import pygame
from . import patch_method


def install(game, settings):
    game._show_fps = settings.show_fps
    game._fps_clock = game.clock

    def enhanced_draw_game(self, original):
        original()
        if self._show_fps:
            fps = self._fps_clock.get_fps()
            fps_text = self.assets.tiny_font.render(f"FPS: {fps:.0f}", True, (200, 200, 200))
            self.screen.blit(fps_text, (14, 80))
        import main
        if self.wave_index < len(main.WAVES) and not self.wave_active:
            next_wave = self.wave_index + 1
            preview_text = self.assets.tiny_font.render(f"下一波：第 {next_wave} 波", True, (255, 238, 175))
            self.screen.blit(preview_text, (14, 100))

    patch_method(game, 'draw_game', enhanced_draw_game)
