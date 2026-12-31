#all constants and tunable numbers used for balancing.
from pathlib import Path
import pygame

#assets path and background constants
W, H = 1280, 720
BG =  (65, 49, 100)
ASSETS = Path(__file__).parent / "assets"
BULLET_COLOR = (204, 220, 201)
CENTER = pygame.Vector2(W // 2, H // 2)
DEBUG = False #toggle True or False to turn hitboxes on or off
SPRITE_SCALE = 2

#Ship constants
ORBIT_RADIUS = 180
ROTATE_SPEED = 180
START_ANGLE = -90
SHIP_HITBOX = 0.4
SHIP_IMMUNE_TIME = 1.5
SHIP_FIRE_PAUSE = 0.75
SHIP_STUN_TIME = 0.75

#Bullet constants
BULLET_SPEED = 650
BULLET_SPAWN_OFFSET = 30
BULLET_RADIUS = 6
BULLET_MAX_DISTANCE = 800
FIRE_COOLDOWN = 0.25

#Asteroid constants
SPAWN_INTERVAL = 1.5
FIRST_SPAWN_DELAY = 1.0
SPAWN_MARGIN = 80
SPAWN_AIM_JITTER = 12
ASTEROID_MAX_DISTANCE = 1000
ASTEROID_HITBOX = 0.4
SPLIT_ANGLE =  35
SPLIT_SPEED_MULT = 1.2
MIN_SPAWN_INTERVAL = 0.7
SPAWN_RAMP = 0.06
SPEED_RAMP = 0.03

#Planet constants
START_HP = 100
PLANET_HITBOX = 0.45

#shake constants
SHAKE_DURATION = 0.3
SHAKE_STRENGTH = 12

#sfx and music volume constants
SHOOT_VOLUME = 0.5
HIT_VOLUME = 0.5
EXPLODE_LARGE_VOLUME = 0.8
EXPLODE_SMALL_VOLUME = 0.7
PLANET_HIT_VOLUME = 1.0
GAME_OVER_VOLUME = 1.0
GAME_OVER_SOUND_DELAY = 0.4
START_VOLUME = 1.0


#Wave constants
WAVE_BREAK = 3.0
WAVES = [
    {"small": 6},
    {"small": 8, "medium": 2},
    {"small": 8, "medium": 4},
    {"small": 6, "medium": 4, "large": 2},
]

#upgrade constants
UPGRADES = [
    {"id": "rapid", "name": "Rapid Fire", "cost": 6, "growth": 12, "max": 10, "desc": "Your ship shoots faster"},
    {"id": "orbit", "name": "Fast Orbit", "cost": 8, "growth": 10, "max": 10, "desc": "Your ship orbits faster"},
    {"id": "repair", "name": "Repair", "cost": 15, "growth": 10, "max": None, "desc": "Restore 25 HP to your planet"},
    {"id": "shield", "name": "Planet Shield", "cost": 100, "growth": 0, "max": 1, "desc": "Blocks a hit once per wave"},
    {"id": "salvage", "name": "Salvage Bonus", "cost": 75, "growth": 0, "max": 1, "desc": "Earn 25% more scrap"},
    {"id": "pierce", "name": "Piercing Shot", "cost": 60, "growth": 0, "max": 1, "desc": "Shots pierce through 1 asteroid"},
    {"id": "double", "name": "Double Shot", "cost": 40, "growth": 0, "max": 1, "desc": "Shoot 2 bullets at once"},
    {"id": "triple", "name": "Triple Shot", "cost": 80, "growth": 0, "max": 1, "desc": "Shoot 3 bullets at once", "requires": "double"},
    {"id": "stabilizer", "name": "Stabilizer", "cost": 100, "growth": 0, "max": 1, "desc": "Halves ship stun time"}
]

#Shop upgrade constants
RAPID_FIRE_FACTOR = 0.918
FAST_ORBIT_BONUS = 10
REPAIR_AMOUNT = 25
SHOT_SPACING = 16

#Font constants
FONT_PATH = ASSETS / "fonts" / "PressStart2P-Regular.ttf"
FONT_SIZE = 16
TITLE_SIZE = 48

#music constants
MAIN_MUSIC_FILE = ASSETS / "music" / "TRHPixelWar1.ogg"
SHOP_MUSIC_FILE = ASSETS / "music" / "TRHSanctuary.ogg"
BOSS_MUSIC_FILE = ASSETS / "music" / "TRHRumbleAtTheGates.ogg"
MENU_MUSIC_FILE = ASSETS / "music" / "TRHThreeRedHearts.ogg"
SHOP_MUSIC_VOLUME = 0.35
MAIN_MUSIC_VOLUME = 0.35
BOSS_MUSIC_VOLUME = 0.35
MENU_MUSIC_VOLUME = 0.30
MUSIC_FADE_MS = 800

#Boss Constants
BOSS_WAVE_INTERVAL = 5
BOSS_SCRAP_REWARD = 30
BOSS_SCORE_REWARD = 500
BOSS_DEATH_DURATION = 1.85
BOSS_PLATES_VOLUME = 0.7
BOSS_CHARGE_VOLUME = 0.6
BOSS_ATTACK_VOLUME = 0.9
BOSS_BLOCKED_VOLUME = 0.5
BOSS_CRACKED_VOLUME = 0.8
BOSS_DEATH_VOLUME = 1.0

#random spawning asteroids constants
RANDOM_START_WAVE = 6
RANDOM_BASE_COUNT = 2
RANDOM_PER_WAVE = 1
RANDOM_MAX_COUNT = 20
RANDOM_WEIGHTS = {"scrap": 20, "volatile": 30, "armored": 25, "streak": 25}
STREAK_CURVE = 12
STREAK_RADIUS = 20
VOLATILE_BLAST_RADIUS = 120
VOLATILE_DAMAGE = 3
VOLATILE_PLANET_DAMAGE = 20
VOLATILE_STUN = 3.0