#Orbit defender
import random
import math
import pygame
from pathlib import Path

#Constants to be used for balancing
W, H = 1280, 720
BG =  (65, 49, 100)
ASSETS = Path(__file__).parent / "assets"
SOUNDS = ASSETS / "sounds"
BULLET_COLOR = (204, 220, 201)
CENTER = pygame.Vector2(W // 2, H // 2)
DEBUG = False #toggle True or False to turn hitboxes on or off
SPRITE_SCALE = 2

#Ship constants
ORBIT_RADIUS = 230
ROTATE_SPEED = 180
START_ANGLE = -90

#Bullet constants
BULLET_SPEED = 650
BULLET_SPAWN_OFFSET = 30
BULLET_RADIUS = 4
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
SPAWN_WEIGHTS = [2, 3 ,5]

#Planet constants
START_HP = 100
PLANET_HITBOX = 0.45

#shake constants
SHAKE_DURATION = 0.3
SHAKE_STRENGTH = 12

#sfx volume constants
SHOOT_VOLUME = 0.5
HIT_VOLUME = 1.0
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
    {"name": "Rapid Fire", "cost": 10, "desc": "Your ship shoots faster"},
    {"name": "Fast Orbit", "cost": 10, "desc": "Your ship orbits faster"},
    {"name": "Repair", "cost": 15, "desc": "Restore 25 HP to your planet"},
    {"name": "Double Shot", "cost": 30, "desc": "Shoot 2 bullets at the same time"},
]
pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption('Orbit Defender')
clock = pygame.time.Clock()

#Planet code
planet = pygame.image.load(ASSETS / 'planet.png').convert_alpha()
planet_rect = planet.get_rect(center = (W//2, H//2))
PLANET_RADIUS = planet.get_width() * PLANET_HITBOX

#asset loaders and asteroid class and functions

def load_scaled(name, scale=SPRITE_SCALE):
    img = pygame.image.load(ASSETS / name).convert_alpha()
    return pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))

ship = load_scaled('ship.png')

KINDS = {
    "large": {"imgs": [load_scaled("asteroidlarge.png")], "hp": 3, "dmg": 30, "pts": 30, "scrap": 4, "speed": (40, 70), "split": "medium"},
    "medium": {"imgs": [load_scaled("asteroidmedium.png")], "hp": 2, "dmg": 15, "pts": 20, "scrap": 2, "speed": (60, 100), "split": "small"},
    "small": {"imgs": [load_scaled("asteroidsmall1.png"), load_scaled("asteroidsmall2.png")], "hp": 1, "dmg": 5, "pts": 10, "scrap": 1, "speed": (80, 130), "split": None},
}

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

KINDS["large"]["sound"] = explode_large
KINDS["medium"]["sound"] = explode_small
KINDS["small"]["sound"] = explode_small

class Asteroid:
    def __init__(self, kind, pos, vel):
        data = KINDS[kind]
        self.kind = kind
        self.image = random.choice(data["imgs"])
        self.hp = data["hp"]
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.radius = self.image.get_width() * ASTEROID_HITBOX

def spawn_asteroid(kind):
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
    vel = direction * random.uniform(*KINDS[kind]["speed"])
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


def reset_game():
    global bullets, asteroids, cooldown, spawn_timer, score, planet_hp, angle, shake_timer, game_over_timer, wave, to_spawn, scrap
    bullets = []
    asteroids = []
    cooldown = 0
    spawn_timer = FIRST_SPAWN_DELAY
    score = 0
    planet_hp = START_HP
    angle = START_ANGLE
    shake_timer = 0
    game_over_timer = 0
    wave = 1
    to_spawn = build_wave(1)
    scrap = 0

def draw_centered(text, font, y):
    img = font.render(text, True, BULLET_COLOR)
    screen.blit(img, img.get_rect(center = (W // 2, y)))

font = pygame.font.Font(None, 40)
big_font = pygame.font.Font(None, 96)
world = pygame.Surface((W, H))
overlay = pygame.Surface((W, H), pygame.SRCALPHA)
overlay.fill((0, 0, 0, 150))

state = "menu"
reset_game()

running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if state == "menu" and event.key == pygame.K_RETURN:
                reset_game()
                start_sound.play()
                state = "playing"
            elif state == "shop" and event.key == pygame.K_RETURN:
                state = "playing"
                spawn_timer = WAVE_BREAK
            elif state == "game_over" and event.key == pygame.K_r:
                reset_game()
                start_sound.play()
                state = "playing"


    shake_timer = max(0, shake_timer - dt)

    if game_over_timer > 0:
        game_over_timer -= dt
        if game_over_timer <= 0:
            game_over_sound.play()

    if state == "playing":
        #Inputs that moves the ship
        keys = pygame.key.get_pressed()
        angle += (keys[pygame.K_d] - keys[pygame.K_a]) * ROTATE_SPEED * dt
        ship_x = W // 2 + ORBIT_RADIUS * math.cos(math.radians(angle))
        ship_y = H // 2 + ORBIT_RADIUS * math.sin(math.radians(angle))

        ship_pos = pygame.Vector2(ship_x, ship_y)
        direction = pygame.Vector2(math.cos(math.radians(angle)), math.sin(math.radians(angle)))

        cooldown -= dt

        #ship firing mechanism with cooldown
        if keys[pygame.K_SPACE] and cooldown <= 0:
            cooldown = FIRE_COOLDOWN
            random.choice(shoot_sounds).play()
            bullets.append([ship_pos + direction * BULLET_SPAWN_OFFSET, direction * BULLET_SPEED])

        for bullet in bullets:
            bullet[0] += bullet[1] * dt

        bullets = [b for b in bullets if (b[0] - CENTER).length() < BULLET_MAX_DISTANCE]

        #asteroid mechanisms

        spawn_timer -= dt
        if spawn_timer <= 0:
            spawn_timer = SPAWN_INTERVAL
            if to_spawn:
                asteroids.append(spawn_asteroid(to_spawn.pop()))

        for a in asteroids:
            a.pos += a.vel * dt

        asteroids = [a for a in asteroids if (a.pos - CENTER).length() < ASTEROID_MAX_DISTANCE]

        for b in bullets[:]:
            for a in asteroids[:]:
                if (b[0] - a.pos).length() < a.radius + BULLET_RADIUS:
                    bullets.remove(b)
                    a.hp -= 1
                    if a.hp <= 0:
                        KINDS[a.kind]["sound"].play()
                        asteroids.remove(a)
                        score += KINDS[a.kind]["pts"]
                        scrap += KINDS[a.kind]["scrap"]
                        child = KINDS[a.kind]["split"]
                        if child:
                            for turn in (SPLIT_ANGLE, -SPLIT_ANGLE):
                                asteroids.append(Asteroid(child, a.pos, a.vel.rotate(turn) * SPLIT_SPEED_MULT))
                    else:
                        hit_sound.play()
                    break

        for a in asteroids[:]:
            if (a.pos - CENTER).length() < a.radius + PLANET_RADIUS:
                planet_hp -= KINDS[a.kind]["dmg"]
                shake_timer = SHAKE_DURATION
                planet_hit_sound.play()
                asteroids.remove(a)

        if not to_spawn and not asteroids:
            wave += 1
            to_spawn = build_wave(wave)
            bullets = []
            state = "shop"

        if planet_hp <= 0:
            state ="game_over"
            game_over_timer = GAME_OVER_SOUND_DELAY

    offset = (0,0)
    if shake_timer > 0:
        strength = SHAKE_STRENGTH * (shake_timer - SHAKE_DURATION)
        offset = (round(random.uniform(-strength, strength)),
                  round(random.uniform(-strength, strength)))
    world.fill(BG)
    world.blit(planet, planet_rect)

    if state != "menu":
        for a  in asteroids:
            rect =  a.image.get_rect(center = a.pos)
            world.blit(a.image, rect)
        for bullet in bullets:
            pygame.draw.circle(world, BULLET_COLOR, bullet[0], BULLET_RADIUS)
        rotated = pygame.transform.rotate(ship, -(angle + 90))
        ship_rect = rotated.get_rect(center=(ship_x, ship_y))
        world.blit(rotated, ship_rect)

        if DEBUG:
            pygame.draw.circle(screen, (255, 0, 0), CENTER, PLANET_RADIUS, 1)
            for a in asteroids:
                pygame.draw.circle(screen, (255, 0, 0), a.pos, a.radius, 1)

    screen.fill(BG)
    screen.blit(world, offset)
    if state == "shop":
        screen.blit(overlay, (0, 0))

    if state != "menu":
        text = font.render(f"Planet HP: {max(planet_hp, 0)}    Score: {score}    Wave: {wave}    Scrap: {scrap}", True, BULLET_COLOR)
        screen.blit(text, (20,16))
    if state == "menu":
        draw_centered("ORBIT DEFENDER", big_font, 150)
        draw_centered("Press ENTER to start game", font, 520)
        draw_centered("A/D to move, SPACE to shoot", font, 580)
    elif state == "shop":
        draw_centered(f"WAVE {wave - 1} CLEARED!", big_font, 150)
        draw_centered(f"Scrap: {scrap}", font, 215)
        for i, up in enumerate(UPGRADES):
            draw_centered(f"{i + 1}. {up["name"]} - {up["cost"]} scrap - {up["desc"]}", font, 290 + i * 45)
        draw_centered(f"Press ENTER to start next wave", font, 560)
    elif state == "game_over":
        draw_centered("GAME OVER", big_font, 280)
        draw_centered(f"Final Score: {score}", font, 360)
        draw_centered("Press R to restart", font, 420)
    pygame.display.flip()
pygame.quit()