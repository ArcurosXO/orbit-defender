#Orbit defender game loop
import random
import math
import pygame

from settings import (
    W, H, BG, BULLET_COLOR, CENTER, ORBIT_RADIUS, ROTATE_SPEED, START_ANGLE,
    BULLET_SPEED, BULLET_RADIUS, BULLET_SPAWN_OFFSET, BULLET_MAX_DISTANCE,
    FIRE_COOLDOWN, SHAKE_DURATION, SHAKE_STRENGTH, GAME_OVER_SOUND_DELAY,
    SPAWN_INTERVAL, WAVE_BREAK, FIRST_SPAWN_DELAY, ASTEROID_MAX_DISTANCE,
    SPLIT_ANGLE, SPLIT_SPEED_MULT, START_HP, UPGRADES, RAPID_FIRE_FACTOR, FAST_ORBIT_BONUS,
    SHOT_SPACING, REPAIR_AMOUNT, MIN_SPAWN_INTERVAL, SPEED_RAMP, SPAWN_RAMP, FONT_PATH,
    FONT_SIZE, TITLE_SIZE, MAIN_MUSIC_FILE, SHOP_MUSIC_FILE, MAIN_MUSIC_VOLUME, SHOP_MUSIC_VOLUME,
    MUSIC_FADE_MS, SHIP_IMMUNE_TIME, SHIP_FIRE_PAUSE, SHIP_STUN_TIME, BOSS_WAVE_INTERVAL,
    BOSS_SCORE_REWARD, BOSS_SCRAP_REWARD, BOSS_DEATH_DURATION, BOSS_MUSIC_FILE, BOSS_MUSIC_VOLUME,
    MENU_MUSIC_FILE, MENU_MUSIC_VOLUME, VOLATILE_BLAST_RADIUS, VOLATILE_DAMAGE, VOLATILE_PLANET_DAMAGE,
    VOLATILE_STUN, DEBUG

)

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption('Orbit Defender')
clock = pygame.time.Clock()

from assets import (
    KINDS, PLANET_RADIUS, SHIP_RADIUS, planet, planet_rect, ship, background, bullet_img, upgrade_icons,
    shoot_sounds, hit_sound, planet_hit_sound,game_over_sound, start_sound, plates_open_sound,
    boss_charge_sound, boss_attack_sound, boss_blocked_sound, boss_crack_sound, boss_death_sound
)

from entities import Asteroid, spawn_asteroid, build_wave

from boss import Corebreaker

def play_music(path, volume):
    pygame.mixer.music.load(path)
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play(-1, fade_ms=MUSIC_FADE_MS)

UPGRADE_NAMES = {up["id"]: up["name"] for up in UPGRADES}

def is_locked(up):
    required = up.get("requires")
    return required is not None and upgrade_levels[required] == 0

def upgrade_cost(up):
    return up["cost"] + upgrade_levels[up["id"]] * up["growth"]

def buy_upgrade(index):
    global scrap, planet_hp, shop_message
    up = UPGRADES[index]
    level = upgrade_levels[up["id"]]
    if is_locked(up):
        shop_message = f"Requires {UPGRADE_NAMES[up['requires']]} first"
    elif up["max"] is not None and level >= up["max"]:
        shop_message = "Already at max level"
    elif up["id"] == "repair" and planet_hp >= START_HP:
        shop_message = "Planet is already at full health"
    elif scrap < upgrade_cost(up):
        shop_message = "Not enough scrap"
    else:
        scrap -= upgrade_cost(up)
        upgrade_levels[up["id"]] += 1
        if up["id"] == "repair":
            planet_hp = min(START_HP, planet_hp + REPAIR_AMOUNT)
        shop_message = f"Bought {up['name']}!"
        start_sound.play()

def add_scrap(amount):
    global scrap, scrap_bank
    if upgrade_levels["salvage"] > 0:
        scrap_bank += amount * 0.25
        bonus = int(scrap_bank)
        scrap_bank -= bonus
        amount += bonus
    scrap += amount

def damage_planet(amount):
    global planet_hp, shield_ready, shake_timer
    if shield_ready:
        shield_ready = False
    else:
        planet_hp -= amount
        shake_timer = SHAKE_DURATION
    planet_hit_sound.play()

def explode(pos, planet_damage):
    global shake_timer, ship_immune_timer, ship_fire_pause_timer, ship_stun_timer
    explosions.append([pos.copy(), 0.35])
    shake_timer = SHAKE_DURATION
    if ship_immune_timer <= 0 and (ship_pos - pos).length() < VOLATILE_BLAST_RADIUS + SHIP_RADIUS:
        multiplier = VOLATILE_STUN
        if upgrade_levels["stabilizer"] > 0:
            multiplier *= 0.5
        ship_immune_timer = SHIP_IMMUNE_TIME
        ship_fire_pause_timer = SHIP_FIRE_PAUSE * multiplier
        ship_stun_timer = SHIP_STUN_TIME * multiplier
    if (pos - CENTER).length() < VOLATILE_BLAST_RADIUS + PLANET_RADIUS:
        damage_planet(planet_damage)
    for other in asteroids[:]:
        if other in asteroids and (other.pos - pos).length() < VOLATILE_BLAST_RADIUS:
            other.hp - VOLATILE_DAMAGE
            if other.hp <= 0:
                asteroids.remove(other)

def destroy_asteroid(a):
    global score
    if a not in asteroids:
        return
    asteroids.remove(a)
    data = KINDS[a.kind]
    data["sound"].play()
    score += data["pts"]
    add_scrap(data["scrap"])
    if data["split"]:
        for turn in (SPLIT_ANGLE, -SPLIT_ANGLE):
            asteroids.append(Asteroid(data["split"], a.pos, a.vel.rotate(turn) * SPLIT_SPEED_MULT))
    if a.kind == "volatile":
        explode(a.pos, VOLATILE_PLANET_DAMAGE)

def reset_game():
    global bullets, asteroids, cooldown, spawn_timer, score, planet_hp, angle, shake_timer, game_over_timer
    global wave, to_spawn, scrap, upgrade_levels, shop_message, shield_ready, scrap_bank, explosions
    global ship_immune_timer, ship_fire_pause_timer, ship_stun_timer
    global boss, boss_death_timer, boss_death_pos
    boss_charge_sound.stop()
    bullets = []
    asteroids = []
    explosions = []
    cooldown = 0
    spawn_timer = FIRST_SPAWN_DELAY
    score = 0
    planet_hp = START_HP
    angle = START_ANGLE
    shake_timer = 0
    game_over_timer = 0
    ship_immune_timer = 0
    ship_fire_pause_timer = 0
    ship_stun_timer = 0
    wave = 50
    to_spawn = build_wave(1)
    scrap = 10000
    scrap_bank = 0
    shield_ready = False
    upgrade_levels = {up["id"]: 0 for up in UPGRADES}
    shop_message = ""
    boss = None
    boss_death_timer = 0.0
    boss_death_pos = None

def draw_centered(text, font, y):
    img = font.render(text, False, BULLET_COLOR)
    return screen.blit(img, img.get_rect(center = (W // 2, y)))

font = pygame.font.Font(FONT_PATH, FONT_SIZE)
big_font = pygame.font.Font(FONT_PATH, TITLE_SIZE)
world = pygame.Surface((W, H))
overlay = pygame.Surface((W, H), pygame.SRCALPHA)
overlay.fill((0, 0, 0, 150))

state = "menu"
last_state = state
reset_game()
play_music(MENU_MUSIC_FILE, MENU_MUSIC_VOLUME)
current_music = MENU_MUSIC_FILE

running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and state == "playing":
                state = "paused"
                pygame.mixer.music.pause()
                pygame.mixer.pause()
            elif event.key == pygame.K_ESCAPE and state == "paused":
                state = "playing"
                pygame.mixer.music.unpause()
                pygame.mixer.unpause()
            elif state == "paused" and event.key == pygame.K_m:
                pygame.mixer.unpause()
                boss_charge_sound.stop()
                pygame.mixer.stop()
                pygame.mixer.music.unpause()
                reset_game()
                state = "menu"
            elif state == "menu" and event.key == pygame.K_RETURN:
                reset_game()
                start_sound.play()
                state = "playing"
            elif state == "shop":
                if event.key == pygame.K_RETURN:
                    state = "playing"
                    shield_ready = upgrade_levels["shield"] > 0
                    spawn_timer = WAVE_BREAK
                    if wave % BOSS_WAVE_INTERVAL == 0:
                        boss = Corebreaker(CENTER, wave)
                elif pygame.K_1 <= event.key < pygame.K_1 + len(UPGRADES):
                    buy_upgrade(event.key - pygame.K_1)
            elif state == "game_over" and event.key == pygame.K_r:
                reset_game()
                start_sound.play()
                state = "playing"

    if state != "paused":
        shake_timer = max(0, shake_timer - dt)
        for e in explosions:
            e[1] -= dt
        explosions = [e for e in explosions if e[1] > 0]

    if game_over_timer > 0:
        game_over_timer -= dt
        if game_over_timer <= 0:
            game_over_sound.play()

    if state == "playing":
        boss_death_timer = max(0, boss_death_timer - dt)
        if boss is not None:
            previus_state = boss.state
            boss.update(dt)
            if boss.state != previus_state:
                if boss.state == "charge":
                    plates_open_sound.play()
                    boss_charge_sound.play(loops=-1)
                elif boss.state == "recover":
                    boss_charge_sound.stop()

        keys = pygame.key.get_pressed()
        rotate_speed = ROTATE_SPEED + FAST_ORBIT_BONUS * upgrade_levels["orbit"]
        fire_cooldown = FIRE_COOLDOWN *  RAPID_FIRE_FACTOR ** upgrade_levels["rapid"]
        if ship_stun_timer <= 0:
            angle += (keys[pygame.K_d] - keys[pygame.K_a]) * rotate_speed * dt
        ship_x = W // 2 + ORBIT_RADIUS * math.cos(math.radians(angle))
        ship_y = H // 2 + ORBIT_RADIUS * math.sin(math.radians(angle))

        ship_pos = pygame.Vector2(ship_x, ship_y)
        direction = pygame.Vector2(math.cos(math.radians(angle)), math.sin(math.radians(angle)))

        if boss is not None and boss.attack_ready:
            aim_direction = ship_pos - boss.pos
            if aim_direction.length_squared() > 0:
                aim_direction = aim_direction.normalize()
                for angle_offset in (-20, 0, 20):
                    rock_direction = aim_direction.rotate(angle_offset)
                    velocity = rock_direction * 250
                    spawn_pos = boss.pos + rock_direction * 90
                    asteroids.append(Asteroid("small", spawn_pos, velocity))
                boss_attack_sound.play()
                shake_timer = SHAKE_DURATION * 0.5
            boss.attack_ready = False

        cooldown = max(0, cooldown - dt)
        ship_immune_timer = max(0, ship_immune_timer - dt)
        ship_fire_pause_timer = max(0, ship_fire_pause_timer - dt)
        ship_stun_timer = max(0, ship_stun_timer - dt)

        #ship firing mechanism with cooldown
        if keys[pygame.K_SPACE] and cooldown <= 0 and ship_fire_pause_timer <= 0 and ship_stun_timer <= 0:
            cooldown = fire_cooldown
            random.choice(shoot_sounds).play()
            muzzle = ship_pos + direction * BULLET_SPAWN_OFFSET
            bullet_image = pygame.transform.rotate(bullet_img, -(angle +90))
            side = pygame.Vector2(-direction.y, direction.x)
            shots = 1 + upgrade_levels["double"] + upgrade_levels["triple"]
            for k in range(shots):
                offset_px = (k - (shots - 1) / 2) * SHOT_SPACING
                bullets.append([muzzle + side * offset_px, direction * BULLET_SPEED, bullet_image, upgrade_levels["pierce"], []])

        for bullet in bullets:
            bullet[0] += bullet[1] * dt

        bullets = [b for b in bullets if (b[0] - CENTER).length() < BULLET_MAX_DISTANCE]

        spawn_timer -= dt
        if spawn_timer <= 0:
            spawn_timer = max(MIN_SPAWN_INTERVAL, SPAWN_INTERVAL - SPAWN_RAMP * (wave - 1))
            if to_spawn:
                asteroids.append(spawn_asteroid(to_spawn.pop(), 1 +SPEED_RAMP * (wave - 1)))

        for a in asteroids:
            a.pos += a.vel * dt
            if a.turn:
                a.vel.rotate_ip(a.turn * dt)

        asteroids = [a for a in asteroids if (a.pos - CENTER).length() < ASTEROID_MAX_DISTANCE]

        for b in bullets[:]:
            for a in asteroids[:]:
                if a not in b[4] and (b[0] - a.pos).length() < a.radius + BULLET_RADIUS:
                    a.hp -= 1
                    if a.hp <= 0:
                        before = asteroids[:]
                        destroy_asteroid(a)
                        b[4].extend(x for x in asteroids if x not in before)
                    else:
                        hit_sound.play()
                    if b[3] > 0:
                        b[3] -= 1
                        b[4].append(a)
                    else:
                        bullets.remove(b)
                    break

        if boss is not None:
            for b in bullets[:]:
                hit = boss.hit_test(b[0], BULLET_RADIUS)
                if hit == "damage":
                    previous_stage = boss.damage_state()
                    boss.take_damage(2)
                    if boss.hp > 0 and boss.damage_state() != previous_stage:
                        boss_crack_sound.play()
                    bullets.remove(b)
                    hit_sound.play()
                elif hit == "blocked":
                    bullets.remove(b)
                    boss_blocked_sound.play()
            if boss.hp <= 0:
                boss_death_pos = boss.pos.copy()
                boss_death_timer = BOSS_DEATH_DURATION
                boss_number = wave // BOSS_WAVE_INTERVAL
                add_scrap(BOSS_SCRAP_REWARD + (boss_number - 1) * 10)
                score += BOSS_SCORE_REWARD
                boss_charge_sound.stop()
                boss_death_sound.play()
                shake_timer = SHAKE_DURATION
                boss = None

        if ship_immune_timer <= 0:
            for a in asteroids[:]:
                if (ship_pos - a.pos).length() < SHIP_RADIUS + a.radius:
                    asteroids.remove(a)
                    if a.kind == "volatile":
                        KINDS[a.kind]["sound"].play()
                        explode(a.pos, VOLATILE_PLANET_DAMAGE)
                    else:
                        stun_multiplier = {"small": 1.0, "medium": 1.5, "large": 2.5,
                                       "streak": 1.5,  "armored": 2.0, "scrap": 1.5}
                        planet_hit_sound.play()
                        ship_immune_timer = SHIP_IMMUNE_TIME
                        ship_fire_pause_timer = SHIP_FIRE_PAUSE * stun_multiplier[a.kind]
                        ship_stun_timer = SHIP_STUN_TIME * stun_multiplier[a.kind]
                        if upgrade_levels["stabilizer"] > 0:
                            ship_stun_timer *= 0.5
                            ship_fire_pause_timer *= 0.5
                    break

        for a in asteroids[:]:
            if a not in asteroids:
                continue
            if (a.pos - CENTER).length() < a.radius + PLANET_RADIUS:
                asteroids.remove(a)
                if a.kind == "volatile":
                    KINDS[a.kind]["sound"].play()
                    explode(a.pos, KINDS[a.kind]["dmg"])
                else:
                    damage_planet(KINDS[a.kind]["dmg"])

        if not to_spawn and not asteroids and boss is None and boss_death_timer <= 0:
            wave += 1
            if wave % BOSS_WAVE_INTERVAL == 0:
                to_spawn = []
            else:
                to_spawn = build_wave(wave)
            bullets = []
            shop_message = ""
            state = "shop"

        if planet_hp <= 0:
            boss_charge_sound.stop()
            state ="game_over"
            game_over_timer = GAME_OVER_SOUND_DELAY

    if state != "paused":
        if state == "menu":
            desired_music = MENU_MUSIC_FILE
            volume = MENU_MUSIC_VOLUME
        elif state == "shop":
            desired_music = SHOP_MUSIC_FILE
            volume = SHOP_MUSIC_VOLUME
        elif state == "playing" and boss is not None:
            desired_music = BOSS_MUSIC_FILE
            volume = BOSS_MUSIC_VOLUME
        else:
            desired_music = MAIN_MUSIC_FILE
            volume = MAIN_MUSIC_VOLUME
        if desired_music != current_music:
            play_music(desired_music, volume)
            current_music = desired_music

    last_state = state

    offset = (0,0)
    if shake_timer > 0:
        strength = SHAKE_STRENGTH * (shake_timer / SHAKE_DURATION)
        offset = (round(random.uniform(-strength, strength)),
                  round(random.uniform(-strength, strength)))
    world.blit(background, (0, 0))
    world.blit(planet, planet_rect)

    if shield_ready and state != "menu":
        pulse = math.sin(pygame.time.get_ticks() / 200) * 3
        radius = planet.get_width() // 2 + 10 + pulse
        pygame.draw.circle(world, (147, 186, 173), CENTER, radius, 4)

    if state != "menu":
        for a in asteroids:
            image = a.sprite()
            world.blit(image, image.get_rect(center = a.pos))
        if boss is not None:
            boss.draw(world)
        for bullet in bullets:
            world.blit(bullet[2], bullet[2].get_rect(center = bullet[0]))
        ship_visible = (ship_immune_timer <= 0 or int(ship_immune_timer * 10) % 2 == 0)
        if ship_visible:
            rotated = pygame.transform.rotate(ship, -(angle + 90))
            ship_rect = rotated.get_rect(center=(ship_x, ship_y))
            world.blit(rotated, ship_rect)

    for pos, time_left in explosions:
        progress = 1 - time_left / 0.35
        radius = max(8, int(VOLATILE_BLAST_RADIUS * progress))
        pygame.draw.circle(world, (232, 163, 61), pos, radius, 6)
        pygame.draw.circle(world, (255, 241, 193       ), pos, radius // 3)

    if boss_death_timer > 0 and boss_death_pos is not None:
        progress = 1 - boss_death_timer / BOSS_DEATH_DURATION
        radius = max(1, int(80 * progress))
        pygame.draw.circle(world, (255, 200, 87), boss_death_pos, radius, 4)

    screen.fill(BG)
    screen.blit(world, offset)

    if state == "paused":
        screen.blit(overlay, (0, 0))

    if boss is not None and state == "playing":
        hp_ratio = boss.hp / boss.max_hp
        bar_width = 400
        bar_height = 18
        bar_x = (W - bar_width) // 2
        bar_y = H - 40
        pygame.draw.rect(screen, (65, 49, 100), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(screen, (232, 163, 61), (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))
        pygame.draw.rect(screen, (204, 220, 201), (bar_x, bar_y, bar_width, bar_height), 2)
        boss_name = font.render("COREBREAKER", False, BULLET_COLOR)
        name_rect = boss_name.get_rect(midbottom = (W // 2, bar_y - 5))
        screen.blit(boss_name, name_rect)

    if state == "shop":
        screen.blit(overlay, (0, 0))

    if DEBUG and state != "menu":
        pygame.draw.circle(screen, (255, 0, 0), CENTER, PLANET_RADIUS, 1)
        pygame.draw.circle(screen, (255, 0, 0 ), (ship_x, ship_y), SHIP_RADIUS, 1)
        for a in asteroids:
            pygame.draw.circle(screen, (255, 0, 0), a.pos, a.radius, 1)
        if boss is not None:
            debug_pos = boss.pos + pygame.Vector2(offset)
            if boss.state == "telegraph":
                pygame.draw.circle(screen, (0, 255, 0), debug_pos, boss.core_radius, 1)
            else:
                pygame.draw.circle(screen, (255, 0, 0), debug_pos, boss.core_radius, 1)


    if state != "menu":
        text = font.render(f"Planet HP: {max(planet_hp, 0)}    Score: {score}    Wave: {wave}    Scrap: {scrap}", False, BULLET_COLOR)
        screen.blit(text, (20,16))
    if state == "menu":
        draw_centered("ORBIT DEFENDER", big_font, 150)
        draw_centered("Press ENTER to start game", font, 520)
        draw_centered("A/D to move, SPACE to shoot", font, 580)
    elif state == "shop":
        draw_centered(f"WAVE {wave - 1} CLEARED!", big_font, 150)
        draw_centered(f"Scrap: {scrap}", font, 215)
        for i, up in enumerate(UPGRADES):
            level = upgrade_levels[up["id"]]
            maxed = up["max"] is not None and level >= up["max"]
            if maxed:
                price = "MAXED"
            elif is_locked(up):
                price = "LOCKED"
            else:
                price = f"{upgrade_cost(up)} scrap"
            if up["id"] == "repair":
                upgrade_label = f"{up['name']} - {price} - {up['desc']}"
            else:
                upgrade_label = f"{up['name']} (Level {level}) - {price} - {up['desc']}"
            label_rect =  draw_centered(upgrade_label, font, 250 + i * 33)
            icon = upgrade_icons[up["id"]]
            icon_rect = icon.get_rect(midright = (label_rect.left - 12, label_rect.centery))
            screen.blit(icon, icon_rect)
        draw_centered(shop_message, font, 560)
        draw_centered("Press ENTER to start next wave", font, 620)
    elif state == "paused":
        draw_centered("PAUSED", big_font, 280)
        draw_centered("Press ESC to resume", font, 360)
        draw_centered("Press M to return to main menu", font, 420)
    elif state == "game_over":
        draw_centered("GAME OVER", big_font, 280)
        draw_centered(f"Final Score: {score}", font, 360)
        draw_centered("Press R to restart", font, 420)
    pygame.display.flip()
pygame.quit()