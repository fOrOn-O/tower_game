from pathlib import Path

ICON_DIR = Path(__file__).resolve().parent.parent / "icon"

NEW_TOWER_TYPES = {
    "sniper": {
        "title": "狙击塔",
        "cost": 170,
        "range": 255,
        "damage": 120,
        "cooldown": 2.4,
        "target_mode": "strong",
        "armor_pierce": 999,
        "execute_threshold": 0.16,
        "bullet_speed": 820,
        "image": "sniper_tower.png",
        "bullet": "normal_bullet.png",
        "color": (200, 200, 255),
    },
    "tesla": {
        "title": "电塔",
        "cost": 145,
        "range": 135,
        "damage": 20,
        "cooldown": 0.85,
        "target_mode": "cluster",
        "chain_jumps": 4,
        "chain_radius": 90,
        "chain_damage_factor": 0.62,
        "slow_factor": 0.72,
        "slow_time": 0.45,
        "bullet_speed": 650,
        "image": "tesla_tower.png",
        "bullet": "freeze_bullet.png",
        "color": (180, 120, 255),
    },
    "poison": {
        "title": "毒塔",
        "cost": 105,
        "range": 145,
        "damage": 4,
        "cooldown": 0.65,
        "target_mode": "unpoisoned",
        "poison_dps": 13,
        "poison_time": 4.0,
        "slow_factor": 0.88,
        "slow_time": 1.0,
        "bullet_speed": 360,
        "image": "poison_tower.png",
        "bullet": "fast_bullet.png",
        "color": (80, 220, 80),
    },
}

NEW_ENEMY_TYPES = {
    "tank": {
        "hp": 900,
        "speed": 26,
        "reward": 120,
        "leak": 5,
        "armor": 14,
        "slow_resist": 0.55,
        "image": "tank_enemy.png",
        "size": (60, 60),
        "gap": 1.4,
    },
    "healer": {
        "hp": 150,
        "speed": 46,
        "reward": 30,
        "leak": 2,
        "heal_radius": 95,
        "heal_amount": 22,
        "heal_cooldown": 1.2,
        "image": "healer_enemy.png",
        "size": (42, 42),
        "gap": 0.8,
    },
    "swarm": {
        "hp": 34,
        "speed": 118,
        "reward": 8,
        "leak": 1,
        "evasion": 0.28,
        "image": "swarm_enemy.png",
        "size": (28, 28),
        "gap": 0.3,
    },
}

NEW_WAVES = [
    ["normal"] * 8,
    ["normal"] * 10 + ["fast"] * 5,
    ["fast"] * 10 + ["normal"] * 8,
    ["boss"] + ["normal"] * 12 + ["fast"] * 8,
    ["boss"] * 2 + ["fast"] * 14 + ["normal"] * 10,
    ["swarm"] * 20 + ["fast"] * 8,
    ["tank"] * 3 + ["normal"] * 15 + ["healer"] * 2,
    ["boss"] * 2 + ["tank"] * 2 + ["fast"] * 12 + ["healer"] * 3,
    ["swarm"] * 25 + ["tank"] * 4 + ["healer"] * 4,
    ["boss"] * 3 + ["tank"] * 5 + ["fast"] * 15 + ["healer"] * 5 + ["swarm"] * 10,
    ["tank"] * 8 + ["boss"] * 4 + ["healer"] * 6 + ["swarm"] * 20,
    ["boss"] * 5 + ["tank"] * 6 + ["fast"] * 20 + ["healer"] * 8,
]


def _create_placeholder_images():
    """为新类型创建占位图片（如果不存在）"""
    import pygame
    pygame.init()

    tower_configs = [
        ("sniper_tower.png", (200, 200, 255), "狙击"),
        ("tesla_tower.png", (180, 120, 255), "电塔"),
        ("poison_tower.png", (80, 220, 80), "毒塔"),
    ]
    enemy_configs = [
        ("tank_enemy.png", (180, 80, 80), "坦克"),
        ("healer_enemy.png", (80, 180, 80), "治疗"),
        ("swarm_enemy.png", (180, 180, 80), "蜂群"),
    ]

    for filename, color, label in tower_configs + enemy_configs:
        path = ICON_DIR / filename
        if not path.exists():
            surface = pygame.Surface((54, 54), pygame.SRCALPHA)
            surface.fill(color)
            pygame.draw.rect(surface, (255, 255, 255), surface.get_rect(), 2)
            font = pygame.font.Font(None, 24)
            text = font.render(label, True, (255, 255, 255))
            surface.blit(text, text.get_rect(center=surface.get_rect().center))
            pygame.image.save(surface, str(path))


def apply_game_data(main_module):
    _create_placeholder_images()
    main_module.TOWER_TYPES.update(NEW_TOWER_TYPES)
    main_module.ENEMY_TYPES.update(NEW_ENEMY_TYPES)
    main_module.WAVES[:] = NEW_WAVES
