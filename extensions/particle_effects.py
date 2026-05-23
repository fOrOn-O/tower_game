import pygame
import random
import math
from . import patch_method

MAX_PARTICLES = 200


class Particle:
    __slots__ = ['x', 'y', 'vx', 'vy', 'color', 'lifetime', 'age', 'size']

    def __init__(self, x, y, vx, vy, color, lifetime, size=3):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.age = 0
        self.size = size


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, x, y, color, count=8, speed=80, lifetime=0.6, size=3):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            spd = random.uniform(speed * 0.3, speed)
            vx = math.cos(angle) * spd
            vy = math.sin(angle) * spd
            self.particles.append(Particle(x, y, vx, vy, color, lifetime, size))
        if len(self.particles) > MAX_PARTICLES:
            self.particles = self.particles[-MAX_PARTICLES:]

    def update(self, dt):
        alive = []
        for p in self.particles:
            p.age += dt
            if p.age < p.lifetime:
                p.x += p.vx * dt
                p.y += p.vy * dt
                p.vy += 60 * dt
                alive.append(p)
        self.particles = alive

    def draw(self, surface):
        for p in self.particles:
            r, g, b = p.color[:3]
            size = max(1, int(p.size * (1 - p.age / p.lifetime)))
            pygame.draw.circle(surface, (int(r), int(g), int(b)), (int(p.x), int(p.y)), size)


def install(game, settings):
    if not settings.particle_effects:
        return

    game._particles = ParticleSystem()

    def enhanced_update(self, original, dt):
        original(dt)
        if not getattr(self, "_paused", False):
            self._particles.update(dt)

    patch_method(game, 'update', enhanced_update)

    def enhanced_draw_game(self, original):
        original()
        self._particles.draw(self.screen)

    patch_method(game, 'draw_game', enhanced_draw_game)

    def enhanced_place_tower(self, original, pos):
        before_count = len(self.towers)
        original(pos)
        if len(self.towers) > before_count:
            tower = self.towers[-1]
            self._particles.emit(tower.pos.x, tower.pos.y, (255, 238, 120), 18, 120, 0.55, 4)
            self._particles.emit(tower.pos.x, tower.pos.y, (120, 210, 255), 10, 80, 0.45, 3)

    patch_method(game, 'place_tower', enhanced_place_tower)

    def enhanced_collect(self, original):
        kept = []
        for enemy in self.enemies:
            if enemy.reached:
                self.lives -= enemy.leak
                self._particles.emit(enemy.pos.x, enemy.pos.y, (255, 80, 80), 6, 60, 0.5)
            elif enemy.dead:
                self.money += enemy.reward
                self._particles.emit(enemy.pos.x, enemy.pos.y, (255, 215, 0), 6, 60, 0.4)
            else:
                kept.append(enemy)
        self.enemies = kept

    patch_method(game, 'collect_removed_enemies', enhanced_collect)
