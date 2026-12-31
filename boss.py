#Boss sprite loader and class

import pygame
import math
from pathlib import Path
from settings import BOSS_WAVE_INTERVAL

BOSS_DIR = Path(__file__).parent / "assets" / "sprites" / "corebreaker"
SCALE = 2

def load_boss_sprites(name):
    img = pygame.image.load(BOSS_DIR / name).convert_alpha()
    return pygame.transform.scale(img, (img.get_width() * SCALE, img.get_height() * SCALE))

class Corebreaker:
    def __init__(self, center, wave):
        self.pos = pygame.Vector2(center)
        boss_hp_scaling = wave // BOSS_WAVE_INTERVAL
        self.max_hp = 45 + (boss_hp_scaling - 1) * 30
        self.hp = self.max_hp
        self.spread = 0.0
        self.target_spread = 0.0
        self.ring_angle = 0.0
        self.state = "idle"
        self.state_timer  = 3.0
        self.hit_flash_timer = 0.0
        self.core_level = 0
        self.orbit_center = pygame.Vector2(center)
        self.orbit_angle = 0.0
        self.orbit_radius_x = 440
        self.orbit_radius_y = 310
        self.orbit_speed = 25
        self.rock_radius = 29 * SCALE
        self.core_radius = 9 * SCALE
        self.attack_ready = False

        self.pos = self.orbit_center +  pygame.Vector2(self.orbit_radius_x, 0)

        self.rocks = [
            load_boss_sprites("rock_normal.png"),
            load_boss_sprites("rock_chipped.png"),
            load_boss_sprites("rock_damaged.png"),
        ]

        self.cores = [
            load_boss_sprites("core_idle.png"),
            load_boss_sprites("core_charge.png"),
            load_boss_sprites("core_flash.png")
        ]

        self.plates = [
            (-90, load_boss_sprites("plate_top.png")),
            (30, load_boss_sprites("plate_right.png")),
            (150, load_boss_sprites("plate_left.png")),
        ]

        self.right_plate_damaged = load_boss_sprites("plate_right_damaged.png")

        self.ring = load_boss_sprites("ring.png")

    def update(self, dt):
        self.hit_flash_timer = max(0, self.hit_flash_timer - dt)
        self.state_timer -= dt
        if self.state_timer <= 0:
            if self.state == "idle":
                self.state = "charge"
                self.state_timer = 1.0
                self.target_spread = 1.0
                self.core_level = 1

            elif self.state == "charge":
                self.state = "telegraph"
                self.state_timer = 1.5
                self.core_level = 2

            elif self.state == "telegraph":
                self.state = "recover"
                self.state_timer = 1.0
                self.target_spread = 0.0
                self.core_level = 0

                self.attack_ready = True

            elif self.state == "recover":
                self.state = "idle"
                self.state_timer = 3.0

        self.spread += (self.target_spread - self.spread) * min(1.0, 8 * dt)
        self.ring_angle = (self.ring_angle + 15 * dt) % 360

        self.orbit_angle = (self.orbit_angle + self.orbit_speed * dt) % 360
        radians = math.radians(self.orbit_angle)

        self.pos.x = self.orbit_center.x + math.cos(radians) * self.orbit_radius_x
        self.pos.y = self.orbit_center.y + math.sin(radians) * self.orbit_radius_y

    def damage_state(self):
        ratio = self.hp / self.max_hp

        if ratio > 0.67:
            return 0
        elif ratio > 0.33:
            return 1
        return 2

    def draw(self, surface):
        stage = self.damage_state()
        rock = self.rocks[stage]
        if self.hit_flash_timer > 0:
            rock = rock.copy()
            rock.fill((100, 100, 100, 0), special_flags=pygame.BLEND_RGBA_ADD)
        surface.blit(rock, rock.get_rect(center=self.pos))
        core = self.cores[self.core_level]
        surface.blit(core, core.get_rect(center=self.pos))
        for angle, image in self.plates:
            if stage == 2 and angle ==30:
                image = self.right_plate_damaged
            offset = pygame.Vector2(math.cos(math.radians(angle)), math.sin(math.radians(angle))) * self.spread * 9 * SCALE
            surface.blit(image, image.get_rect(center=self.pos + offset))
        spun = pygame.transform.rotate(self.ring, -self.ring_angle)
        surface.blit(spun, spun.get_rect(center=self.pos))

    def hit_test(self, bullet_pos, bullet_radius):
        distance = (pygame.Vector2(bullet_pos) - self.pos).length()

        if self.state == "telegraph":
            if distance < self.core_radius + bullet_radius:
                return "damage"
            return None
        if distance < self.rock_radius + bullet_radius:
            return "blocked"
        return None

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)
        self.hit_flash_timer = 0.10
