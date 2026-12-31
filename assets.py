#Loads every art assets and sound effects used in the game.

import pygame
from settings import (
    ASSETS, W, H, SPRITE_SCALE, PLANET_HITBOX, SHIP_HITBOX, SHOOT_VOLUME,
    HIT_VOLUME, EXPLODE_SMALL_VOLUME, EXPLODE_LARGE_VOLUME,
    PLANET_HIT_VOLUME, GAME_OVER_VOLUME, START_VOLUME, BOSS_PLATES_VOLUME,
    BOSS_CHARGE_VOLUME, BOSS_ATTACK_VOLUME, BOSS_BLOCKED_VOLUME,
    BOSS_CRACKED_VOLUME, BOSS_DEATH_VOLUME
)
SPRITES = ASSETS / "sprites"
#image assets
background = pygame.image.load(SPRITES / "bg/background.png").convert()
background = pygame.transform.scale(background, (W, H))

planet = pygame.image.load(SPRITES / 'player/planet.png').convert_alpha()
planet_rect = planet.get_rect(center = (W//2, H//2))
PLANET_RADIUS = planet.get_width() * PLANET_HITBOX


def load_scaled(name, scale=SPRITE_SCALE):
    img = pygame.image.load(SPRITES / name).convert_alpha()
    return pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))

ship = load_scaled('player/ship.png')
SHIP_RADIUS = ship.get_width() * SHIP_HITBOX
bullet_img = load_scaled('player/bullet.png')

upgrade_icons = {
    "rapid": load_scaled("shopicons/rapid_fire.png"),
    "orbit": load_scaled("shopicons/fast_orbit.png"),
    "repair": load_scaled("shopicons/repair.png"),
    "shield": load_scaled("shopicons/planet_shield.png"),
    "salvage": load_scaled("shopicons/salvage_bonus.png"),
    "pierce": load_scaled("shopicons/piercing_shot.png"),
    "double": load_scaled("shopicons/double_shot.png"),
    "triple": load_scaled("shopicons/triple_shot.png"),
    "stabilizer": load_scaled("shopicons/stabilizer.png"),

}

KINDS = {
    "large": {"imgs": [load_scaled("asteroids/wave/asteroidlarge.png")], "hp": 5, "dmg": 25, "pts": 30, "scrap": 4, "speed": (35, 55), "split": "medium"},
    "medium": {"imgs": [load_scaled("asteroids/wave/asteroidmedium.png")], "hp": 2, "dmg": 15, "pts": 20, "scrap": 2, "speed": (55, 90), "split": "small"},
    "small": {"imgs": [load_scaled("asteroids/wave/asteroidsmall1.png"), load_scaled("asteroids/wave/asteroidsmall2.png")], "hp": 1, "dmg": 5, "pts": 10, "scrap": 1, "speed": (65, 105), "split": None},
}

#sound assets

SOUNDS = ASSETS / "sounds"
def load_sound(name, volume):
    snd = pygame.mixer.Sound(SOUNDS / name)
    snd.set_volume(volume)
    return snd

shoot_sounds = [load_sound("shoot1.wav", SHOOT_VOLUME), load_sound("shoot2.wav", SHOOT_VOLUME)]
hit_sound = load_sound("hit.wav", HIT_VOLUME)
explode_small = load_sound("explode_small.wav", EXPLODE_SMALL_VOLUME)
explode_large = load_sound("explode_large.wav", EXPLODE_LARGE_VOLUME)
planet_hit_sound =  load_sound("planet_hit.wav", PLANET_HIT_VOLUME)
game_over_sound = load_sound("game_over.wav", GAME_OVER_VOLUME)
start_sound = load_sound("start.wav", START_VOLUME)

#boss sfx
plates_open_sound = load_sound("plates_open.wav", BOSS_PLATES_VOLUME)
boss_charge_sound = load_sound("boss_charge.wav", BOSS_CHARGE_VOLUME)
boss_attack_sound = load_sound("boss_attack.wav", BOSS_ATTACK_VOLUME)
boss_blocked_sound = load_sound("boss_blocked.wav", BOSS_BLOCKED_VOLUME)
boss_crack_sound = load_sound("boss_crack.wav", BOSS_CRACKED_VOLUME)
boss_death_sound = load_sound("boss_death.wav", BOSS_DEATH_VOLUME)

KINDS["large"]["sound"] = explode_large
KINDS["medium"]["sound"] = explode_small
KINDS["small"]["sound"] = explode_small

KINDS["streak"] = {"imgs": [load_scaled("asteroids/random/streakasteroid.png")], "hp": 4, "dmg": 10, "pts": 40, "scrap": 3, "speed": (110, 140), "split": None}
armor_stages = [load_scaled(n) for n in ("asteroids/random/armoredasteroid_normal.png", "asteroids/random/armoredasteroid_chipped.png", "asteroids/random/armoredasteroid_damaged.png")]
KINDS["armored"] = {"imgs": [armor_stages[0]], "stages": armor_stages, "hp": 9, "dmg": 20, "pts": 40, "scrap": 6, "speed": (40, 60), "split": None}
KINDS["volatile"] = {"imgs": [load_scaled("asteroids/random/volatileasteroid.png")], "hp": 3, "dmg": 20, "pts": 40, "scrap": 4, "speed": (50, 75), "split": None}
KINDS["scrap"] = {"imgs": [load_scaled("asteroids/random/scrapasteroid.png")], "hp": 3, "dmg": 15, "pts": 40, "scrap": 10, "speed": (60, 90), "split": None}

KINDS["streak"]["sound"] = explode_small
KINDS["armored"]["sound"] = explode_large
KINDS["volatile"]["sound"] = explode_large
KINDS["scrap"]["sound"] = explode_small