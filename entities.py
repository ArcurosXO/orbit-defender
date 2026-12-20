#game objects: asteroids, ship and the wave builder
import random
import pygame
from settings import W, H, SPAWN_MARGIN, CENTER, SPAWN_AIM_JITTER, ASTEROID_HITBOX, WAVES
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
    return Asteroid(kind, pos, vel)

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
    random.shuffle(kinds)
    return kinds