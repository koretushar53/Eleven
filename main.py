# main.py - Web-ready (pygbag) version with music trigger
import pygame as pg
import random
import asyncio
from pygame import mixer

pg.init()
screen = pg.display.set_mode((800, 600))
pg.display.set_caption("Eleven vs Vecna")

# Use relative asset paths (files must be in same folder as main.py)
try:
    icon = pg.image.load("image.png")
    pg.display.set_icon(icon)
except Exception:
    icon = None

# background image (relative)
try:
    background = pg.image.load("backgroung.jpg")
except Exception:
    background = None

# Initialize audio system
mixer.init()
music_started = False  # Required for browser autoplay rules

# player image
try:
    players_img = pg.image.load("eleven2.jpg")
except Exception:
    players_img = pg.Surface((64, 64))
    players_img.fill((200, 50, 50))

# enemies setup
enemy_img_single_path = "enemy1.png"
enemy_img = []
enemyX = []
enemyY = []
enemyX_change = []
enemyY_change = []
num_enemies = 6
for i in range(num_enemies):
    try:
        enemy_img.append(pg.image.load(enemy_img_single_path))
    except Exception:
        s = pg.Surface((48, 48))
        s.fill((0, 128, 0))
        enemy_img.append(s)
    enemyX.append(random.randint(0, 736))
    enemyY.append(random.randint(50, 150))
    enemyX_change.append(1.2)
    enemyY_change.append(40)

# bullet
try:
    bullet_img = pg.image.load("bullet.png")
except Exception:
    bullet_img = pg.Surface((8, 16))
    bullet_img.fill((255, 255, 0))

bulletX = 0
bulletY = 480
bulletY_change = 8
bullet_state = "ready"

# game variables
waffle = 0
font = pg.font.Font('freesansbold.ttf', 32)
title_font = pg.font.Font('freesansbold.ttf', 48)
textX = 10
textY = 10
clock = pg.time.Clock()
FPS = 60
TOTAL_TIME = 60
timer_start = pg.time.get_ticks()
HINT_DURATION = 4  # seconds to show the 'Press M' hint at start

# Stars decoration
stars = [[random.randint(0, 800), random.randint(0, 300), random.randint(2, 5)] for _ in range(15)]

def show_wafffle(x, y):
    shadow_value = font.render("Waffles: " + str(waffle), True, (100, 100, 100))
    screen.blit(shadow_value, (x+2, y+2))
    waffle_value = font.render("Waffles: " + str(waffle), True, (255, 215, 0))
    screen.blit(waffle_value, (x, y))

def draw_stars():
    for star in stars:
        pg.draw.circle(screen, (0, 0, 0), (int(star[0]), int(star[1])), 2)
        star[1] += star[2]
        if star[1] > 600:
            star[1] = 0
            star[0] = random.randint(0, 800)

def draw_timer(x, y, time_left):
    mins = time_left // 60
    secs = time_left % 60
    timer_text = f"Time: {mins:02d}:{secs:02d}"
    shadow = font.render(timer_text, True, (100, 100, 100))
    screen.blit(shadow, (x+2, y+2))
    txt = font.render(timer_text, True, (220, 20, 60))
    screen.blit(txt, (x, y))

def draw_decorations():
    pg.draw.rect(screen, (100, 149, 237), (0, 0, 800, 5))
    pg.draw.rect(screen, (100, 149, 237), (0, 595, 800, 5))
    pg.draw.rect(screen, (100, 149, 237), (0, 0, 5, 600))
    pg.draw.rect(screen, (100, 149, 237), (795, 0, 5, 600))
    pg.draw.line(screen, (135, 206, 250), (0, 400), (800, 400), 2)

def fire_bullet(x, y):
    global bullet_state
    bullet_state = "fire"
    screen.blit(bullet_img, (x + 16, y + 10))

def isCollision(enemyXv, enemyYv, bulletXv, bulletYv):
    return (enemyXv - 20 <= bulletXv <= enemyXv + 64) and (enemyYv - 20 <= bulletYv <= enemyYv + 64)

def isPlayerHit(playerXv, playerYv, enemyXv, enemyYv):
    return (((playerXv - enemyXv)**2 + (playerYv - enemyYv)**2)**0.5) < 50

async def show_rotated_game_over(final_score=None, win=False, pause=3):
    surf = screen.copy()
    msg = "Hawkins Won" if win else "VECNA WON"
    color = (34,139,34) if win else (255,69,0)

    title_font_local = pg.font.Font('freesansbold.ttf', 64)
    title = title_font_local.render(msg, True, color)
    surf.blit(title, (200, 250))

    if final_score is not None:
        score_font = pg.font.Font('freesansbold.ttf', 32)
        score = score_font.render(f"Final Waffles: {final_score}", True, (255,215,0))
        surf.blit(score, (260, 330))

    duration_ms = 900
    start = pg.time.get_ticks()

    while True:
        t = pg.time.get_ticks() - start
        angle = 180 if t >= duration_ms else (t / duration_ms) * 180
        rotated = pg.transform.rotate(surf, angle)
        rect = rotated.get_rect(center=screen.get_rect().center)

        screen.fill((255, 255, 255))
        screen.blit(rotated, rect.topleft)
        pg.display.update()
        clock.tick(FPS)
        await asyncio.sleep(0)

        if t >= duration_ms:
            break

    wait = 0
    while wait < pause:
        await asyncio.sleep(0.1)
        wait += 0.1

async def main():
    global bulletX, bulletY, bullet_state, waffle
    playerX = 370
    playerY = 480
    running = True

    while running:
        clock.tick(FPS)
        screen.fill((255,255,255))

        draw_decorations()
        draw_stars()

        # Show intro hint centered for a short duration
        intro_elapsed = (pg.time.get_ticks() - timer_start) // 1000
        if intro_elapsed < HINT_DURATION:
            hint = font.render("Press M for Music", True, (0,0,0))
            hint_rect = hint.get_rect(center=(400, 300))
            screen.blit(hint, hint_rect)

        # Timer
        elapsed = (pg.time.get_ticks() - timer_start)//1000
        time_left = max(0, TOTAL_TIME - int(elapsed))
        draw_timer(600, 10, time_left)
        if time_left == 0 and waffle < 15:
            await show_rotated_game_over(waffle, False)
            running = False

        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_LEFT:  playerX -= 15
                if event.key == pg.K_RIGHT: playerX += 15
                if event.key == pg.K_SPACE and bullet_state=="ready":
                    bulletX = playerX
                    fire_bullet(bulletX, bulletY)

                if event.key == pg.K_m:
                    global music_started
                    if not music_started:
                        try:
                            mixer.music.load("song.ogg")
                            mixer.music.set_volume(0.5)
                            mixer.music.play(-1)
                            music_started = True
                        except Exception as e:
                            print("Music load error:", e)

        for i in range(num_enemies):
            enemyX[i] += enemyX_change[i]
            if enemyX[i] <= 0 or enemyX[i] >= 736:
                enemyX_change[i] *= -1
                enemyY[i] += enemyY_change[i]

        playerX = max(0, min(playerX, 736))

        if bulletY < 0:
            bulletY = 480
            bullet_state = "ready"
        if bullet_state == "fire":
            fire_bullet(bulletX, bulletY)
            bulletY -= bulletY_change

        for i in range(num_enemies):
            if isCollision(enemyX[i], enemyY[i], bulletX, bulletY):
                bulletY = 480
                bullet_state = "ready"
                waffle += 1
                enemyX[i] = random.randint(0,736)
                enemyY[i] = random.randint(50,150)
                if waffle >= 15:
                    await show_rotated_game_over(waffle, True)
                    running = False

            if isPlayerHit(playerX, playerY, enemyX[i], enemyY[i]):
                waffle = 0
                await show_rotated_game_over(waffle, False)
                running = False

        screen.blit(players_img, (playerX,playerY))
        for i in range(num_enemies):
            screen.blit(enemy_img[i], (enemyX[i], enemyY[i]))

        show_wafffle(textX,textY)
        pg.display.update()
        await asyncio.sleep(0)

if __name__ == "__main__":
    asyncio.run(main())
