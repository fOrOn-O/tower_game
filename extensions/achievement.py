import pygame
import json
from pathlib import Path
from . import patch_method

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ACHIEVEMENTS_FILE = DATA_DIR / "achievements.json"
SAVES_DIR = Path(__file__).resolve().parent.parent / "saves"


class AchievementManager:
    def __init__(self):
        self.definitions = {}
        self.unlocked = set()
        self.stats = {
            "kills": 0,
            "boss_kills": 0,
            "towers_placed": 0,
            "tower_kinds_used": set(),
            "money_earned": 0,
        }
        self.popup_text = None
        self.popup_timer = 0
        self._load_definitions()
        self._load_unlocked()

    def _load_definitions(self):
        if ACHIEVEMENTS_FILE.exists():
            try:
                with open(ACHIEVEMENTS_FILE, "r", encoding="utf-8") as f:
                    self.definitions = json.load(f)
            except json.JSONDecodeError:
                pass

    def _load_unlocked(self):
        save_file = SAVES_DIR / "achievements_save.json"
        if save_file.exists():
            try:
                with open(save_file, "r", encoding="utf-8") as f:
                    self.unlocked = set(json.load(f))
            except (json.JSONDecodeError, TypeError):
                pass

    def _save_unlocked(self):
        SAVES_DIR.mkdir(parents=True, exist_ok=True)
        save_file = SAVES_DIR / "achievements_save.json"
        with open(save_file, "w", encoding="utf-8") as f:
            json.dump(list(self.unlocked), f)

    def check(self, game):
        newly_unlocked = []
        checks = {
            "first_blood": lambda: self.stats["kills"] >= 1,
            "wave_master": lambda: game.state == "win",
            "tower_collector": lambda: len(self.stats["tower_kinds_used"]) >= 3,
            "economist": lambda: game.state == "win" and game.money >= 500,
            "speed_run": lambda: game.state == "win" and (pygame.time.get_ticks() / 1000 - game.state_started) < 180,
            "upgrade_master": lambda: any(getattr(t, 'level', 1) >= 3 for t in game.towers),
            "boss_slayer": lambda: self.stats["boss_kills"] >= 10,
            "no_leak": lambda: game.state == "win" and game.lives >= 12,
        }
        for ach_id, check_fn in checks.items():
            if ach_id not in self.unlocked and ach_id in self.definitions:
                try:
                    if check_fn():
                        self.unlocked.add(ach_id)
                        newly_unlocked.append(ach_id)
                        self.popup_text = self.definitions[ach_id]["name"]
                        self.popup_timer = 3.0
                except Exception:
                    pass
        if newly_unlocked:
            self._save_unlocked()
        return newly_unlocked

    def update_popup(self, dt):
        if self.popup_timer > 0:
            self.popup_timer -= dt
            if self.popup_timer <= 0:
                self.popup_text = None

    def draw_popup(self, surface, font):
        if self.popup_text:
            text = font.render(f"成就解锁：{self.popup_text}", True, (255, 215, 0))
            rect = text.get_rect(center=(surface.get_width() // 2, 100))
            bg_rect = rect.inflate(20, 10)
            pygame.draw.rect(surface, (20, 20, 40), bg_rect, border_radius=8)
            pygame.draw.rect(surface, (255, 215, 0), bg_rect, 2, border_radius=8)
            surface.blit(text, rect)


def install(game, settings):
    game._achievements = AchievementManager()

    def enhanced_collect(self, original):
        kept = []
        for enemy in self.enemies:
            if enemy.reached:
                self.lives -= enemy.leak
            elif enemy.dead:
                self.money += enemy.reward
                self._achievements.stats["kills"] += 1
                if enemy.kind == "boss":
                    self._achievements.stats["boss_kills"] += 1
            else:
                kept.append(enemy)
        self.enemies = kept

    patch_method(game, 'collect_removed_enemies', enhanced_collect)

    def enhanced_place_tower(self, original, pos):
        original(pos)
        self._achievements.stats["towers_placed"] += 1
        self._achievements.stats["tower_kinds_used"].add(self.selected_tower)

    patch_method(game, 'place_tower', enhanced_place_tower)

    def enhanced_update(self, original, dt):
        original(dt)
        self._achievements.update_popup(dt)
        self._achievements.check(self)

    patch_method(game, 'update', enhanced_update)

    def enhanced_draw_game(self, original):
        original()
        self._achievements.draw_popup(self.screen, self.assets.font)

    patch_method(game, 'draw_game', enhanced_draw_game)
