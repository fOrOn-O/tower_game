import pygame
from . import patch_method

MAX_LEVEL = 3
UPGRADE_COST_MULT = 0.75
DAMAGE_MULT = 1.4
RANGE_MULT = 1.1


def install(game, settings):
    game._selected_tower_for_upgrade = None

    def enhanced_place_tower(self, original, pos):
        before_count = len(self.towers)
        original(pos)
        if len(self.towers) > before_count:
            tower = self.towers[-1]
            if not hasattr(tower, 'level'):
                tower.level = 1
                tower.total_invested = self._tower_base_cost(self.selected_tower)
            self._selected_tower_for_upgrade = tower

    patch_method(game, 'place_tower', enhanced_place_tower)

    for tower in game.towers:
        if not hasattr(tower, 'level'):
            tower.level = 1

    def enhanced_handle_game_click(self, original, pos):
        import main
        if pos[0] >= main.GAME_WIDTH:
            original(pos)
            return
        for tower in reversed(self.towers):
            if main.distance(tower.pos, pos) <= 34:
                self._selected_tower_for_upgrade = tower
                return
        self._selected_tower_for_upgrade = None
        original(pos)

    patch_method(game, 'handle_game_click', enhanced_handle_game_click)

    def enhanced_handle_key(self, original, key):
        if key == pygame.K_u and self.state == "playing" and self._selected_tower_for_upgrade and not getattr(self, "_paused", False):
            tower = self._selected_tower_for_upgrade
            if not hasattr(tower, 'level'):
                tower.level = 1
            if tower.level < MAX_LEVEL:
                base_cost = self._tower_base_cost(tower.kind)
                upgrade_cost = int(base_cost * UPGRADE_COST_MULT * tower.level)
                if self.money >= upgrade_cost:
                    self.money -= upgrade_cost
                    tower.level += 1
                    tower.damage = int(tower.damage * DAMAGE_MULT)
                    tower.range = int(tower.range * RANGE_MULT)
                    tower.total_invested = getattr(tower, 'total_invested', base_cost) + upgrade_cost
                    self.status_text = f"升级到 {tower.level} 级！"
                else:
                    self.status_text = "金币不足"
            else:
                self.status_text = "已达最大等级"
            return
        original(key)

    patch_method(game, 'handle_key', enhanced_handle_key)

    def enhanced_draw_game(self, original):
        original()
        if self._selected_tower_for_upgrade and self._selected_tower_for_upgrade in self.towers:
            tower = self._selected_tower_for_upgrade
            level = getattr(tower, 'level', 1)
            for i in range(level):
                star_x = tower.pos.x - 12 + i * 12
                star_y = tower.pos.y - 30
                pygame.draw.circle(self.screen, (255, 215, 0), (int(star_x), int(star_y)), 4)
            if level < MAX_LEVEL:
                base_cost = self._tower_base_cost(tower.kind)
                upgrade_cost = int(base_cost * UPGRADE_COST_MULT * level)
                hint = self.assets.tiny_font.render(f"U 升级 ({upgrade_cost}金)", True, (255, 238, 175))
                self.screen.blit(hint, hint.get_rect(center=(int(tower.pos.x), int(tower.pos.y) + 30)))

    patch_method(game, 'draw_game', enhanced_draw_game)

    def _tower_base_cost(self, kind):
        import main
        return main.TOWER_TYPES.get(kind, {}).get("cost", 60)

    game._tower_base_cost = lambda kind: _tower_base_cost(game, kind)
