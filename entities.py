#game objects: asteroids and the wave builder
import random
import pygame
import math
from settings import (
    W, H, SPAWN_MARGIN, CENTER, SPAWN_AIM_JITTER, ASTEROID_HITBOX, WAVES,
    RANDOM_START_WAVE, RANDOM_BASE_COUNT, RANDOM_PER_WAVE, RANDOM_MAX_COUNT, RANDOM_WEIGHTS,
    STREAK_CURVE, STREAK_RADIUS
    )
from assets import KINDS

class Asteroid:
    def __init__(self, kind, pos, vel):
        data = KINDS[kind]
        self.kind = kind
        self.image = random.choice(data["imgs"])
        self.hp = data["hp"]
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.radius = self.image.get_width() * ASTEROID_HITBOX
        self.turn = 0
        if kind == "streak":
            self.radius = STREAK_RADIUS

    def sprite(self):
        if self.kind == "armored":
             max_hp = KINDS["armored"]["hp"]
             stage = (max_hp - self.hp) * 3 // max_hp
             return KINDS["armored"]["stages"][stage]
        if self.kind == "streak":
            heading = math.degrees(math.atan2(self.vel.y, self.vel.x))
            return pygame.transform.rotate(self.image, -heading)
        return self.image

def spawn_asteroid(kind, speed_multi = 1.0):
    side = random.choice(["top", "bottom", "left", "right"])
    if side == "top":
        pos = (random.uniform(0, W), -SPAWN_MARGIN)
    elif side == "bottom":
        pos = (random.uniform(0, W), H + SPAWN_MARGIN)
    elif side == "left":
        pos = (-SPAWN_MARGIN, random.uniform(0, H))
    else:
        pos = (W + SPAWN_MARGIN, random.uniform(0, H))

    direction = (CENTER - pygame.Vector2(pos)).normalize().rotate(random.uniform(-SPAWN_AIM_JITTER, SPAWN_AIM_JITTER))
    vel = direction * random.uniform(*KINDS[kind]["speed"]) * speed_multi
    turn = 0
    if kind == "streak":
        turn = random.choice((1, -1)) * STREAK_CURVE
        dist = (CENTER - pygame.Vector2(pos)).length()
        ratio = dist * math.radians(STREAK_CURVE) / (2 * vel.length())
        half = math.degrees(math.asin(min(1, ratio)))
        vel.rotate_ip(-half if turn > 0 else half)
    asteroid = Asteroid(kind, pos, vel)
    asteroid.turn = turn
    return asteroid

def build_wave(n):
    if n <= len(WAVES):
        counts = dict(WAVES[n - 1])
    else:
        extra = n - len(WAVES)
        counts = dict(WAVES[-1])
        counts["small"] = counts.get("small", 0) + 2 * extra
        counts["medium"] = counts.get("medium", 0) + extra
        counts["large"] = counts.get("large", 0) + extra // 2
    kinds = []
    for kind, count in counts.items():
        kinds += [kind] * count
    if n >= RANDOM_START_WAVE:
        amount = min(RANDOM_MAX_COUNT, RANDOM_BASE_COUNT + (n - RANDOM_START_WAVE) * RANDOM_PER_WAVE)
        kinds += random.choices(list(RANDOM_WEIGHTS), weights=list(RANDOM_WEIGHTS.values()), k=amount)
    random.shuffle(kinds)
    return kinds