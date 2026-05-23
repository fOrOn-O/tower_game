from dataclasses import dataclass
from pathlib import Path
import math
import random
import sys

import pygame


BASE_DIR = Path(__file__).resolve().parent
ICON_DIR = BASE_DIR / "icon"
SOUND_DIR = BASE_DIR / "sound"

WIDTH = 960
HEIGHT = 640
GAME_WIDTH = 740
PANEL_WIDTH = WIDTH - GAME_WIDTH
FPS = 60
BG_WIDTH = 960
BG_TO_GAME_X = GAME_WIDTH / BG_WIDTH
FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/msyh.ttc"),
    Path("C:/Windows/Fonts/msyhbd.ttc"),
    Path("C:/Windows/Fonts/simhei.ttf"),
    Path("C:/Windows/Fonts/simsun.ttc"),
]

def path_point(x, y):
    return round(x * BG_TO_GAME_X), y


START_NODE = "start"
END_NODE = "exit"

PATH_NODES = {
    "start": path_point(-50, 389),
    "left_fork": path_point(226, 389),
    "left_upper": path_point(226, 236),
    "upper_left_join": path_point(320, 236),
    "lower_left_join": path_point(320, 389),
    "mid_upper": path_point(444, 244),
    "mid_lower_join": path_point(444, 394),
    "right_fork": path_point(585, 394),
    "right_upper_left": path_point(585, 124),
    "right_lower": path_point(721, 394),
    "right_top_join": path_point(721, 124),
    "exit": path_point(936, 129),
}

PATH_GRAPH = {
    "start": ("left_fork",),
    "left_fork": ("left_upper", "lower_left_join"),
    "left_upper": ("upper_left_join",),
    "upper_left_join": ("mid_upper",),
    "lower_left_join": ("upper_left_join",),
    "mid_upper": ("mid_lower_join",),
    "mid_lower_join": ("right_fork",),
    "right_fork": ("right_upper_left", "right_lower"),
    "right_upper_left": ("right_top_join",),
    "right_lower": ("right_top_join",),
    "right_top_join": ("exit",),
    "exit": (),
}

PATH_SEGMENTS = tuple(
    (PATH_NODES[start], PATH_NODES[end])
    for start, next_nodes in PATH_GRAPH.items()
    for end in next_nodes
)


def build_enemy_path():
    node = START_NODE
    path = [PATH_NODES[node]]
    while node != END_NODE:
        node = random.choice(PATH_GRAPH[node])
        path.append(PATH_NODES[node])
    return path

TOWER_TYPES = {
    "normal": {
        "title": "箭塔",
        "cost": 60,
        "range": 150,
        "damage": 24,
        "cooldown": 0.72,
        "image": "normal_tower.png",
        "bullet": "normal_bullet.png",
        "color": (88, 160, 255),
    },
    "freeze": {
        "title": "冰塔",
        "cost": 90,
        "range": 135,
        "damage": 11,
        "cooldown": 1.05,
        "slow_factor": 0.45,
        "slow_time": 1.8,
        "image": "freeze_tower.png",
        "bullet": "freeze_bullet.png",
        "color": (105, 220, 255),
    },
    "flame": {
        "title": "火塔",
        "cost": 115,
        "range": 118,
        "damage": 9,
        "cooldown": 0.28,
        "burn_dps": 14,
        "burn_time": 1.6,
        "image": "flame_tower.png",
        "bullet": "fast_bullet.png",
        "color": (255, 120, 56),
    },
}

ENEMY_TYPES = {
    "normal": {
        "hp": 95,
        "speed": 56,
        "reward": 14,
        "leak": 1,
        "image": "normal_enemy.png",
        "size": (42, 42),
        "gap": 0.72,
    },
    "fast": {
        "hp": 62,
        "speed": 94,
        "reward": 16,
        "leak": 1,
        "image": "fast_enemy.png",
        "size": (38, 38),
        "gap": 0.5,
    },
    "boss": {
        "hp": 460,
        "speed": 34,
        "reward": 75,
        "leak": 3,
        "image": "boss_enemy.png",
        "size": (68, 68),
        "gap": 1.6,
    },
}

WAVES = [
    ["normal"] * 8,
    ["normal"] * 10 + ["fast"] * 5,
    ["fast"] * 10 + ["normal"] * 8,
    ["boss"] + ["normal"] * 12 + ["fast"] * 8,
    ["boss"] * 2 + ["fast"] * 14 + ["normal"] * 10,
]


def center(rect):
    return rect.x + rect.w // 2, rect.y + rect.h // 2


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def point_segment_distance(point, start, end):
    px, py = point
    sx, sy = start
    ex, ey = end
    dx = ex - sx
    dy = ey - sy
    if dx == 0 and dy == 0:
        return distance(point, start)
    t = max(0, min(1, ((px - sx) * dx + (py - sy) * dy) / (dx * dx + dy * dy)))
    closest = sx + t * dx, sy + t * dy
    return distance(point, closest)


def is_near_path(point, margin=26):
    return any(
        point_segment_distance(point, start, end) < margin
        for start, end in PATH_SEGMENTS
    )


def draw_transparent_circle(surface, center_point, radius, color, alpha=90, width=2):
    size = radius * 2 + 6
    overlay = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(overlay, (*color[:3], alpha), (radius + 3, radius + 3), radius, width)
    surface.blit(overlay, (round(center_point[0]) - radius - 3, round(center_point[1]) - radius - 3))


def draw_transparent_rect(surface, rect, color, alpha=220, border_radius=0):
    overlay = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    pygame.draw.rect(overlay, (*color[:3], alpha), overlay.get_rect(), border_radius=border_radius)
    surface.blit(overlay, rect.topleft)


def interpolate_path(points, step=34):
    samples = []
    for index in range(len(points) - 1):
        start = pygame.Vector2(points[index])
        end = pygame.Vector2(points[index + 1])
        length = max(1, (end - start).length())
        count = max(1, int(length // step))
        for sample_index in range(count):
            samples.append(start.lerp(end, sample_index / count))
    samples.append(pygame.Vector2(points[-1]))
    return samples


class Assets:
    def __init__(self):
        self.font = self.load_font(26)
        self.big_font = self.load_font(70, True)
        self.mid_font = self.load_font(40, True)
        self.small_font = self.load_font(21)
        self.tiny_font = self.load_font(18)
        self.mixer_ready = False
        self.images = {}
        self.sounds = {}
        self.load_images()
        self.load_audio()

    def load_font(self, size, bold=False):
        for path in FONT_CANDIDATES:
            if path.exists():
                try:
                    font = pygame.font.Font(str(path), size)
                    font.set_bold(bold)
                    return font
                except pygame.error:
                    pass
        font = pygame.font.Font(None, size)
        font.set_bold(bold)
        return font

    def fallback_image(self, size, color, label):
        surface = pygame.Surface(size, pygame.SRCALPHA)
        surface.fill(color)
        pygame.draw.rect(surface, (255, 255, 255), surface.get_rect(), 2)
        text = self.small_font.render(label[:10], True, (255, 255, 255))
        surface.blit(text, text.get_rect(center=surface.get_rect().center))
        return surface

    def remove_light_background(self, image):
        corner = image.get_at((0, 0))
        if corner[3] == 0 or min(corner[:3]) < 235:
            return image
        cleaned = image.copy()
        width, height = cleaned.get_size()
        for y in range(height):
            for x in range(width):
                pixel = cleaned.get_at((x, y))
                if pixel[0] > 238 and pixel[1] > 238 and pixel[2] > 238:
                    cleaned.set_at((x, y), (pixel[0], pixel[1], pixel[2], 0))
        return cleaned

    def load_image(self, filename, size, alpha=True, color=(90, 90, 90)):
        path = ICON_DIR / filename
        try:
            image = pygame.image.load(str(path))
            image = image.convert_alpha() if alpha else image.convert()
            if alpha and filename.endswith(("_tower.png", "_enemy.png")):
                image = self.remove_light_background(image)
            return pygame.transform.smoothscale(image, size)
        except pygame.error:
            return self.fallback_image(size, color, path.stem)

    def load_images(self):
        self.images["background"] = self.load_image("background.jpg", (GAME_WIDTH, HEIGHT), False)
        self.images["menu_background"] = self.load_image("menu_background.jpg", (WIDTH, HEIGHT), False)
        self.images["game_over"] = self.load_image("game_over.png", (360, 190), True, (120, 40, 40))
        self.images["win"] = self.load_image("win.png", (360, 190), True, (40, 120, 60))
        for key, config in TOWER_TYPES.items():
            self.images[f"{key}_tower"] = self.load_image(config["image"], (54, 54), True, config["color"])
            self.images[f"{key}_bullet"] = self.load_image(config["bullet"], (18, 18), True, config["color"])
        for key, config in ENEMY_TYPES.items():
            self.images[f"{key}_enemy"] = self.load_image(config["image"], config["size"], True, (150, 60, 60))

    def load_audio(self):
        try:
            pygame.mixer.init()
            self.mixer_ready = True
        except pygame.error:
            self.mixer_ready = False
        if not self.mixer_ready:
            return
        for name, filename in {
            "shoot": "shoot.ogg",
            "win": "win.ogg",
            "game_over": "game_over.wav",
        }.items():
            path = SOUND_DIR / filename
            if path.exists():
                try:
                    self.sounds[name] = pygame.mixer.Sound(str(path))
                except pygame.error:
                    pass

    def play_sound(self, name):
        if self.mixer_ready and name in self.sounds:
            try:
                self.sounds[name].play()
            except pygame.error:
                pass

    def play_music(self, filename):
        if not self.mixer_ready:
            return
        path = SOUND_DIR / filename
        if not path.exists():
            path = ICON_DIR / filename
        if not path.exists():
            return
        try:
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.play(-1)
        except pygame.error:
            pass

    def stop_music(self):
        if self.mixer_ready:
            pygame.mixer.music.stop()


@dataclass
class Enemy:
    kind: str
    image: pygame.Surface
    hp: float
    max_hp: float
    speed: float
    reward: int
    leak: int
    pos: pygame.Vector2
    path: list
    armor: int = 0
    slow_resist: float = 0
    evasion: float = 0
    heal_radius: int = 0
    heal_amount: float = 0
    heal_cooldown: float = 0
    waypoint: int = 1
    slow_until: float = 0
    slow_factor: float = 1
    burn_until: float = 0
    burn_dps: float = 0
    poison_until: float = 0
    poison_dps: float = 0
    last_heal: float = -99
    dead: bool = False
    reached: bool = False

    def progress(self):
        return self.waypoint + distance(self.pos, self.path[min(self.waypoint, len(self.path) - 1)]) / 1000

    def update(self, dt, now):
        if self.dead or self.reached:
            return
        if 0 < self.slow_until <= now:
            self.slow_until = 0
            self.slow_factor = 1
        if 0 < self.burn_until <= now:
            self.burn_until = 0
            self.burn_dps = 0
        if 0 < self.poison_until <= now:
            self.poison_until = 0
            self.poison_dps = 0
        if now < self.burn_until:
            self.hp -= self.burn_dps * dt
        if now < self.poison_until:
            self.hp -= self.poison_dps * dt
        if self.hp <= 0:
            self.dead = True
            return
        factor = self.slow_factor if now < self.slow_until else 1
        remaining = self.speed * factor * dt
        while remaining > 0 and not self.reached:
            target = pygame.Vector2(self.path[self.waypoint])
            vector = target - self.pos
            length = vector.length()
            if length == 0:
                self.waypoint += 1
                if self.waypoint >= len(self.path):
                    self.reached = True
                continue
            step = min(remaining, length)
            self.pos += vector.normalize() * step
            remaining -= step
            if step >= length - 0.001:
                self.waypoint += 1
                if self.waypoint >= len(self.path):
                    self.reached = True

    def draw(self, surface):
        rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))
        shadow = pygame.Surface((rect.w, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 90), shadow.get_rect())
        surface.blit(shadow, (rect.centerx - rect.w // 2, rect.bottom - 8))
        surface.blit(self.image, rect)
        bar_w = rect.w
        bar_h = 6
        x = rect.x
        y = rect.y - 10
        ratio = max(0, self.hp / self.max_hp)
        pygame.draw.rect(surface, (45, 35, 35), (x, y, bar_w, bar_h), border_radius=3)
        pygame.draw.rect(surface, (70, 220, 90), (x, y, int(bar_w * ratio), bar_h), border_radius=3)
        if self.slow_until > 0:
            pygame.draw.circle(surface, (105, 220, 255), rect.center, rect.w // 2, 2)
        if self.burn_until > 0:
            pygame.draw.circle(surface, (255, 120, 56), rect.center, rect.w // 2 + 4, 2)
        if self.poison_until > 0:
            pygame.draw.circle(surface, (80, 230, 90), rect.center, rect.w // 2 + 6, 2)
        if self.kind == "healer":
            pygame.draw.circle(surface, (120, 255, 150), rect.center, rect.w // 2 + 8, 1)
        elif self.kind == "tank":
            pygame.draw.circle(surface, (210, 190, 150), rect.center, rect.w // 2 + 8, 2)
        elif self.kind == "swarm":
            pygame.draw.circle(surface, (255, 245, 120), rect.center, rect.w // 2 + 4, 1)


@dataclass
class Bullet:
    image: pygame.Surface
    pos: pygame.Vector2
    target: Enemy
    speed: float
    damage: float
    slow_factor: float = 1
    slow_time: float = 0
    burn_dps: float = 0
    burn_time: float = 0
    poison_dps: float = 0
    poison_time: float = 0
    armor_pierce: int = 0
    execute_threshold: float = 0
    chain_jumps: int = 0
    chain_radius: int = 0
    chain_damage_factor: float = 0.5
    enemies: list = None
    done: bool = False

    def update(self, dt, now):
        if self.target.dead or self.target.reached:
            self.done = True
            return
        vector = self.target.pos - self.pos
        length = vector.length()
        if length <= max(8, self.speed * dt):
            self.hit_enemy(self.target, now, self.damage)
            if self.chain_jumps > 0 and self.enemies:
                self.chain_hit(self.target, now)
            self.done = True
            return
        self.pos += vector.normalize() * self.speed * dt

    def hit_enemy(self, enemy, now, damage):
        if enemy.dead or enemy.reached:
            return
        if enemy.evasion > 0 and random.random() < enemy.evasion:
            return
        final_damage = max(1, damage - max(0, enemy.armor - self.armor_pierce))
        if self.execute_threshold > 0 and enemy.hp / enemy.max_hp <= self.execute_threshold:
            final_damage = enemy.hp
        enemy.hp -= final_damage
        if self.slow_time > 0:
            resisted = self.slow_factor + (1 - self.slow_factor) * enemy.slow_resist
            enemy.slow_factor = min(enemy.slow_factor, resisted)
            enemy.slow_until = max(enemy.slow_until, now + self.slow_time * (1 - enemy.slow_resist * 0.5))
        if self.burn_time > 0:
            enemy.burn_dps = max(enemy.burn_dps, self.burn_dps)
            enemy.burn_until = max(enemy.burn_until, now + self.burn_time)
        if self.poison_time > 0:
            enemy.poison_dps = max(enemy.poison_dps, self.poison_dps)
            enemy.poison_until = max(enemy.poison_until, now + self.poison_time)
        if enemy.hp <= 0:
            enemy.dead = True

    def chain_hit(self, first_enemy, now):
        hit_enemy_ids = {id(first_enemy)}
        source = first_enemy
        damage = self.damage * self.chain_damage_factor
        for _ in range(self.chain_jumps):
            candidates = [
                enemy for enemy in self.enemies
                if id(enemy) not in hit_enemy_ids and not enemy.dead and not enemy.reached and distance(source.pos, enemy.pos) <= self.chain_radius
            ]
            if not candidates:
                return
            target = min(candidates, key=lambda enemy: distance(source.pos, enemy.pos))
            self.hit_enemy(target, now, damage)
            hit_enemy_ids.add(id(target))
            source = target
            damage *= self.chain_damage_factor

    def draw(self, surface):
        rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))
        surface.blit(self.image, rect)


@dataclass
class Tower:
    kind: str
    image: pygame.Surface
    bullet_image: pygame.Surface
    pos: pygame.Vector2
    range: int
    damage: int
    cooldown: float
    slow_factor: float = 1
    slow_time: float = 0
    burn_dps: float = 0
    burn_time: float = 0
    poison_dps: float = 0
    poison_time: float = 0
    armor_pierce: int = 0
    execute_threshold: float = 0
    chain_jumps: int = 0
    chain_radius: int = 0
    chain_damage_factor: float = 0.5
    bullet_speed: int = 410
    target_mode: str = "first"
    last_shot: float = -99

    def update(self, enemies, bullets, now, assets):
        if now - self.last_shot < self.cooldown:
            return
        target = self.find_target(enemies)
        if not target:
            return
        bullets.append(
            Bullet(
                image=self.bullet_image,
                pos=pygame.Vector2(self.pos),
                target=target,
                speed=self.bullet_speed,
                damage=self.damage,
                slow_factor=self.slow_factor,
                slow_time=self.slow_time,
                burn_dps=self.burn_dps,
                burn_time=self.burn_time,
                poison_dps=self.poison_dps,
                poison_time=self.poison_time,
                armor_pierce=self.armor_pierce,
                execute_threshold=self.execute_threshold,
                chain_jumps=self.chain_jumps,
                chain_radius=self.chain_radius,
                chain_damage_factor=self.chain_damage_factor,
                enemies=enemies,
            )
        )
        self.last_shot = now
        assets.play_sound("shoot")

    def find_target(self, enemies):
        candidates = [
            enemy
            for enemy in enemies
            if not enemy.dead and not enemy.reached and distance(self.pos, enemy.pos) <= self.range
        ]
        if not candidates:
            return None
        if self.target_mode == "strong":
            return max(candidates, key=lambda enemy: enemy.hp)
        if self.target_mode == "cluster":
            return max(candidates, key=lambda enemy: sum(1 for other in candidates if distance(enemy.pos, other.pos) <= max(70, self.chain_radius)))
        if self.target_mode == "unpoisoned":
            clean = [enemy for enemy in candidates if enemy.poison_until <= 0]
            if clean:
                return max(clean, key=lambda enemy: enemy.progress())
        return max(candidates, key=lambda enemy: enemy.progress())

    def draw(self, surface, selected=False):
        if selected:
            draw_transparent_circle(surface, self.pos, self.range, (255, 248, 210), 105, 2)
            draw_transparent_circle(surface, self.pos, 34, (255, 248, 210), 70, 1)
        shadow = pygame.Surface((48, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 85), shadow.get_rect())
        surface.blit(shadow, (round(self.pos.x) - 24, round(self.pos.y) + 16))
        rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))
        surface.blit(self.image, rect)


class Button:
    def __init__(self, rect, text, action):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.action = action

    def draw(self, surface, assets, active=False):
        mouse = pygame.mouse.get_pos()
        hover = self.rect.collidepoint(mouse)
        color = (245, 180, 70) if active else (52, 67, 92)
        if hover:
            color = (82, 100, 135)
        pygame.draw.rect(surface, color, self.rect, border_radius=12)
        pygame.draw.rect(surface, (235, 235, 235), self.rect, 2, border_radius=12)
        text = assets.font.render(self.text, True, (255, 255, 255))
        surface.blit(text, text.get_rect(center=self.rect.center))


class Game:
    def __init__(self, screen, assets):
        self.screen = screen
        self.assets = assets
        self.state = "menu"
        self.clock = pygame.time.Clock()
        self.menu_buttons = [
            Button((WIDTH // 2 - 115, 325, 230, 54), "开始游戏", "start"),
            Button((WIDTH // 2 - 115, 395, 230, 54), "退出游戏", "quit"),
        ]
        self.end_buttons = [
            Button((WIDTH // 2 - 240, 510, 200, 52), "再来一局", "restart"),
            Button((WIDTH // 2 + 40, 510, 200, 52), "主菜单", "menu"),
        ]
        self.tower_buttons = {}
        self.reset()
        self.assets.play_music("main_menu.ogg")

    def reset(self):
        self.money = 170
        self.lives = 12
        self.wave_index = 0
        self.enemies = []
        self.bullets = []
        self.towers = []
        self.spawn_queue = []
        self.spawn_timer = 0
        self.next_wave_at = 0
        self.wave_active = False
        self.selected_tower = "normal"
        self.status_text = "选择防御塔，在道路外建造"
        self.state_started = pygame.time.get_ticks() / 1000

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            self.handle_held_keys()
            if self.state == "playing":
                self.update(dt)
            self.draw()
            pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                self.handle_key(event.key)
            if event.type == pygame.KEYUP and self.state in {"win", "game_over"} and event.key == pygame.K_r:
                self.start_game()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.handle_click(event.pos)
                elif event.button == 3 and hasattr(self, "handle_right_click") and not getattr(self, "_paused", False):
                    self.handle_right_click(event.pos)

    def handle_held_keys(self):
        if self.state in {"win", "game_over"} and pygame.key.get_pressed()[pygame.K_r]:
            self.start_game()

    def handle_key(self, key):
        if key == pygame.K_ESCAPE:
            if self.state == "playing":
                self.state = "menu"
                self.assets.play_music("main_menu.ogg")
            elif self.state == "menu":
                pygame.quit()
                sys.exit()
        if self.state == "playing":
            number_keys = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9]
            if key in number_keys:
                tower_index = number_keys.index(key)
                tower_kinds = list(TOWER_TYPES.keys())
                if tower_index < len(tower_kinds):
                    self.selected_tower = tower_kinds[tower_index]
            elif key == pygame.K_SPACE:
                self.next_wave_at = 0
        elif self.state in {"win", "game_over"} and key in {pygame.K_r, pygame.K_RETURN}:
            self.start_game()

    def handle_click(self, pos):
        if self.state == "menu":
            self.handle_menu_click(pos)
        elif self.state == "playing":
            self.handle_game_click(pos)
        elif self.state in {"win", "game_over"}:
            self.handle_end_click(pos)

    def handle_menu_click(self, pos):
        for button in self.menu_buttons:
            if button.rect.collidepoint(pos):
                if button.action == "start":
                    self.start_game()
                elif button.action == "quit":
                    pygame.quit()
                    sys.exit()

    def handle_end_click(self, pos):
        for button in self.end_buttons:
            if button.rect.collidepoint(pos):
                if button.action == "restart":
                    self.start_game()
                elif button.action == "menu":
                    self.state = "menu"
                    self.assets.play_music("main_menu.ogg")

    def handle_game_click(self, pos):
        if pos[0] >= GAME_WIDTH:
            for kind, rect in self.tower_buttons.items():
                if rect.collidepoint(pos):
                    self.selected_tower = kind
                    return
            return
        self.place_tower(pos)

    def start_game(self):
        self.reset()
        self.state = "playing"
        self.assets.play_music("ingame.ogg")

    def place_tower(self, pos):
        config = TOWER_TYPES[self.selected_tower]
        if self.money < config["cost"]:
            self.status_text = "金币不足"
            return
        if is_near_path(pos):
            self.status_text = "不能建在道路上"
            return
        if any(distance(tower.pos, pos) < 58 for tower in self.towers):
            self.status_text = "离其他防御塔太近"
            return
        self.money -= config["cost"]
        self.towers.append(
            Tower(
                kind=self.selected_tower,
                image=self.assets.images[f"{self.selected_tower}_tower"],
                bullet_image=self.assets.images[f"{self.selected_tower}_bullet"],
                pos=pygame.Vector2(pos),
                range=config["range"],
                damage=config["damage"],
                cooldown=config["cooldown"],
                slow_factor=config.get("slow_factor", 1),
                slow_time=config.get("slow_time", 0),
                burn_dps=config.get("burn_dps", 0),
                burn_time=config.get("burn_time", 0),
                poison_dps=config.get("poison_dps", 0),
                poison_time=config.get("poison_time", 0),
                armor_pierce=config.get("armor_pierce", 0),
                execute_threshold=config.get("execute_threshold", 0),
                chain_jumps=config.get("chain_jumps", 0),
                chain_radius=config.get("chain_radius", 0),
                chain_damage_factor=config.get("chain_damage_factor", 0.5),
                bullet_speed=config.get("bullet_speed", 410),
                target_mode=config.get("target_mode", "first"),
            )
        )
        self.status_text = f"已建造{config['title']}"

    def update(self, dt):
        now = pygame.time.get_ticks() / 1000
        self.update_waves(dt, now)
        for enemy in self.enemies:
            enemy.update(dt, now)
        self.update_enemy_auras(now)
        self.collect_removed_enemies()
        for tower in self.towers:
            tower.update(self.enemies, self.bullets, now, self.assets)
        for bullet in self.bullets:
            bullet.update(dt, now)
        self.bullets = [bullet for bullet in self.bullets if not bullet.done]
        self.collect_removed_enemies()
        if self.lives <= 0:
            self.finish("game_over")
        elif self.wave_index >= len(WAVES) and not self.enemies and not self.spawn_queue and not self.wave_active:
            self.finish("win")

    def update_waves(self, dt, now):
        if not self.wave_active and not self.spawn_queue and not self.enemies and self.wave_index < len(WAVES):
            if self.next_wave_at == 0:
                self.next_wave_at = now + 1.6
            if now >= self.next_wave_at:
                self.spawn_queue = WAVES[self.wave_index].copy()
                self.wave_index += 1
                self.wave_active = True
                self.spawn_timer = 0
                self.status_text = f"第 {self.wave_index} 波敌人来袭"
        if self.wave_active:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0 and self.spawn_queue:
                kind = self.spawn_queue.pop(0)
                self.spawn_enemy(kind)
                self.spawn_timer = ENEMY_TYPES[kind]["gap"]
            if not self.spawn_queue:
                self.wave_active = False
                self.next_wave_at = now + 2.4

    def spawn_enemy(self, kind):
        config = ENEMY_TYPES[kind]
        path = build_enemy_path()
        self.enemies.append(
            Enemy(
                kind=kind,
                image=self.assets.images[f"{kind}_enemy"],
                hp=config["hp"],
                max_hp=config["hp"],
                speed=config["speed"],
                reward=config["reward"],
                leak=config["leak"],
                pos=pygame.Vector2(path[0]),
                path=path,
                armor=config.get("armor", 0),
                slow_resist=config.get("slow_resist", 0),
                evasion=config.get("evasion", 0),
                heal_radius=config.get("heal_radius", 0),
                heal_amount=config.get("heal_amount", 0),
                heal_cooldown=config.get("heal_cooldown", 0),
            )
        )

    def update_enemy_auras(self, now):
        for healer in self.enemies:
            if healer.dead or healer.reached or healer.heal_radius <= 0:
                continue
            if now - healer.last_heal < healer.heal_cooldown:
                continue
            targets = [
                enemy for enemy in self.enemies
                if enemy is not healer and not enemy.dead and not enemy.reached and enemy.hp < enemy.max_hp and distance(healer.pos, enemy.pos) <= healer.heal_radius
            ]
            if not targets:
                continue
            for enemy in targets[:3]:
                enemy.hp = min(enemy.max_hp, enemy.hp + healer.heal_amount)
            healer.last_heal = now

    def collect_removed_enemies(self):
        kept = []
        for enemy in self.enemies:
            if enemy.reached:
                self.lives -= enemy.leak
            elif enemy.dead:
                self.money += enemy.reward
            else:
                kept.append(enemy)
        self.enemies = kept

    def finish(self, state):
        self.state = state
        self.assets.stop_music()
        self.assets.play_sound("win" if state == "win" else "game_over")

    def draw(self):
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "playing":
            self.draw_game()
        elif self.state in {"win", "game_over"}:
            self.draw_end()

    def draw_menu(self):
        self.screen.blit(self.assets.images["menu_background"], (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 14, 24, 150))
        self.screen.blit(overlay, (0, 0))
        title = self.assets.big_font.render("塔防守卫战", True, (255, 238, 175))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 180)))
        subtitle = self.assets.font.render("合理建塔，击退敌人，守住大门", True, (235, 240, 255))
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 245)))
        for button in self.menu_buttons:
            button.draw(self.screen, self.assets)
        hint = self.assets.small_font.render("按键：1/2/3 选塔，空格提前开波，ESC 返回菜单", True, (230, 230, 230))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 585)))

    def draw_game(self):
        self.screen.blit(self.assets.images["background"], (0, 0))
        self.draw_path()
        hovered_tower = self.get_hovered_tower()
        for tower in self.towers:
            tower.draw(self.screen, tower is hovered_tower)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        for bullet in self.bullets:
            bullet.draw(self.screen)
        self.draw_placement_preview()
        self.draw_hud()
        self.draw_panel()

    def get_hovered_tower(self):
        pos = pygame.mouse.get_pos()
        if pos[0] >= GAME_WIDTH:
            return None
        for tower in reversed(self.towers):
            if distance(tower.pos, pos) <= 34:
                return tower
        return None

    def draw_path(self):
        route = pygame.Surface((GAME_WIDTH, HEIGHT), pygame.SRCALPHA)
        for start, end in PATH_SEGMENTS:
            for index, point in enumerate(interpolate_path([start, end], 32)):
                if index % 2 == 0:
                    pygame.draw.circle(route, (80, 145, 255, 86), (round(point.x), round(point.y)), 3)
        self.screen.blit(route, (0, 0))
        gate_pos = PATH_NODES[END_NODE]
        pygame.draw.circle(self.screen, (58, 48, 36), gate_pos, 30)
        pygame.draw.circle(self.screen, (255, 230, 160), gate_pos, 30, 2)
        gate = self.assets.small_font.render("大门", True, (255, 240, 180))
        self.screen.blit(gate, gate.get_rect(center=gate_pos))

    def draw_placement_preview(self):
        pos = pygame.mouse.get_pos()
        if self.state != "playing" or pos[0] >= GAME_WIDTH or self.get_hovered_tower():
            return
        config = TOWER_TYPES[self.selected_tower]
        valid = self.money >= config["cost"] and not is_near_path(pos) and not any(distance(tower.pos, pos) < 58 for tower in self.towers)
        color = (70, 220, 120) if valid else (230, 70, 70)
        draw_transparent_circle(self.screen, pos, config["range"], color, 105, 2)
        pygame.draw.circle(self.screen, color, pos, 5)
        image = self.assets.images[f"{self.selected_tower}_tower"].copy()
        image.set_alpha(165)
        self.screen.blit(image, image.get_rect(center=pos))

    def draw_hud(self):
        rect = pygame.Rect(14, 12, 500, 64)
        draw_transparent_rect(self.screen, rect, (11, 16, 28), 225, 12)
        pygame.draw.rect(self.screen, (255, 255, 255), rect, 1, border_radius=12)
        wave = min(self.wave_index + (0 if self.wave_active else 1), len(WAVES))
        text = f"金币：{self.money}    生命：{self.lives}    波次：{wave}/{len(WAVES)}"
        label = self.assets.font.render(text, True, (255, 255, 255))
        self.screen.blit(label, (30, 22))
        status = self.assets.small_font.render(self.status_text, True, (255, 238, 175))
        self.screen.blit(status, (30, 50))

    def draw_stat_cell(self, rect, label, value, active_color, compact=False):
        pygame.draw.rect(self.screen, (19, 27, 44), rect, border_radius=7)
        pygame.draw.rect(self.screen, active_color, rect, 1, border_radius=7)
        if compact:
            text = self.assets.tiny_font.render(f"{label}{value}", True, (238, 244, 255))
            self.screen.blit(text, text.get_rect(center=rect.center))
            return
        label_text = self.assets.tiny_font.render(label, True, (166, 178, 198))
        value_text = self.assets.tiny_font.render(str(value), True, (255, 255, 255))
        self.screen.blit(label_text, (rect.x + 8, rect.y + 4))
        self.screen.blit(value_text, (rect.right - value_text.get_width() - 8, rect.y + 4))

    def tower_feature_text(self, config):
        if config.get("execute_threshold", 0) > 0:
            return f"穿甲 斩杀{int(config['execute_threshold'] * 100)}%"
        if config.get("chain_jumps", 0) > 0:
            return f"连锁x{config['chain_jumps']} 群伤"
        if config.get("poison_time", 0) > 0:
            return f"中毒{config['poison_time']:.0f}s 持续伤害"
        if config.get("slow_time", 0) > 0:
            return "减速控制"
        if config.get("burn_time", 0) > 0:
            return "高频灼烧"
        return "稳定输出"

    def draw_panel(self):
        panel = pygame.Rect(GAME_WIDTH, 0, PANEL_WIDTH, HEIGHT)
        pygame.draw.rect(self.screen, (12, 17, 29), panel)
        pygame.draw.line(self.screen, (70, 86, 116), (GAME_WIDTH, 0), (GAME_WIDTH, HEIGHT), 2)
        title = self.assets.mid_font.render("防御塔", True, (255, 238, 175))
        self.screen.blit(title, title.get_rect(center=(GAME_WIDTH + PANEL_WIDTH // 2, 38)))
        self.tower_buttons.clear()
        tower_items = list(TOWER_TYPES.items())
        max_key = min(len(tower_items), 9)
        tips = [
            "点击卡片选择塔",
            "点击空地建造",
            f"1-{max_key} 快速选塔",
            "空格 提前开波",
            "ESC 返回菜单",
        ]
        tip_line_gap = 18
        tip_y = HEIGHT - len(tips) * tip_line_gap - 8
        list_top = 86
        gap = 5 if len(tower_items) >= 5 else 10
        available = max(1, tip_y - list_top - 8)
        card_h = min(108, max(62, (available - gap * max(0, len(tower_items) - 1)) // max(1, len(tower_items))))
        compact = card_h < 96
        y = list_top
        for index, (kind, config) in enumerate(tower_items, start=1):
            rect = pygame.Rect(GAME_WIDTH + 12, y, PANEL_WIDTH - 24, card_h)
            self.tower_buttons[kind] = rect
            active = kind == self.selected_tower
            border_color = config["color"]
            fill_color = (48, 67, 91) if active else (25, 34, 50)
            draw_transparent_rect(self.screen, pygame.Rect(rect.x + 3, rect.y + 5, rect.w, rect.h), (0, 0, 0), 65, 12)
            pygame.draw.rect(self.screen, fill_color, rect, border_radius=12)
            pygame.draw.rect(self.screen, border_color, rect, 2 if active else 1, border_radius=12)
            image = self.assets.images[f"{kind}_tower"]
            if compact:
                image = pygame.transform.smoothscale(image, (38, 38))
                self.screen.blit(image, image.get_rect(center=(rect.x + 34, rect.y + rect.h // 2)))
                name = self.assets.small_font.render(f"{index}. {config['title']}", True, (255, 255, 255))
                self.screen.blit(name, (rect.x + 64, rect.y + 7))
            else:
                self.screen.blit(image, image.get_rect(center=(rect.x + 36, rect.y + 38)))
                name = self.assets.font.render(f"{index}. {config['title']}", True, (255, 255, 255))
                self.screen.blit(name, (rect.x + 72, rect.y + 18))
            if active:
                tag_rect = pygame.Rect(rect.right - 44, rect.y + (6 if compact else 17), 32, 20 if compact else 24)
                pygame.draw.rect(self.screen, border_color, tag_rect, border_radius=8)
                tag = self.assets.tiny_font.render("已选", True, (11, 16, 28))
                self.screen.blit(tag, tag.get_rect(center=tag_rect.center))
            feature = self.assets.tiny_font.render(self.tower_feature_text(config), True, border_color)
            feature_x = rect.x + (64 if compact else 72)
            feature_y = rect.y + (28 if compact else 44)
            self.screen.blit(feature, (feature_x, feature_y))
            cells = [("金", config["cost"]), ("伤", config["damage"]), ("范", config["range"]), ("速", f"{1 / config['cooldown']:.1f}")] if compact else [
                ("金币", config["cost"]), ("伤害", config["damage"]), ("范围", config["range"]), ("射速", f"{1 / config['cooldown']:.1f}")
            ]
            cell_w = 60 if compact else 84
            cell_h = 17 if compact else 24
            start_x = rect.x + (64 if compact else 14)
            start_y = rect.bottom - (39 if compact else 50)
            gap_x = 4 if compact else 10
            gap_y = 3 if compact else 6
            for cell_index, (label, value) in enumerate(cells):
                cell_rect = pygame.Rect(
                    start_x + (cell_index % 2) * (cell_w + gap_x),
                    start_y + (cell_index // 2) * (cell_h + gap_y),
                    cell_w,
                    cell_h,
                )
                self.draw_stat_cell(cell_rect, label, value, border_color, compact)
            y += card_h + gap
        for line_index, line in enumerate(tips):
            text = self.assets.tiny_font.render(line, True, (214, 222, 235))
            self.screen.blit(text, (GAME_WIDTH + 22, tip_y + line_index * tip_line_gap))

    def draw_end(self):
        self.screen.blit(self.assets.images["menu_background"], (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 12, 20, 165))
        self.screen.blit(overlay, (0, 0))
        image = self.assets.images["win"] if self.state == "win" else self.assets.images["game_over"]
        self.screen.blit(image, image.get_rect(center=(WIDTH // 2, 185)))
        title_text = "守卫成功！" if self.state == "win" else "防线失守"
        title_color = (180, 255, 185) if self.state == "win" else (255, 160, 145)
        title = self.assets.big_font.render(title_text, True, title_color)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 345)))
        stats = self.assets.font.render(f"金币：{self.money}    防御塔：{len(self.towers)}    波次：{self.wave_index}/{len(WAVES)}", True, (240, 245, 255))
        self.screen.blit(stats, stats.get_rect(center=(WIDTH // 2, 420)))
        for button in self.end_buttons:
            button.draw(self.screen, self.assets)
        hint = self.assets.small_font.render("按 R 重新开始", True, (230, 230, 230))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 585)))


def main():
    pygame.init()
    pygame.display.set_caption("塔防守卫战")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    assets = Assets()
    Game(screen, assets).run()


if __name__ == "__main__":
    main()
