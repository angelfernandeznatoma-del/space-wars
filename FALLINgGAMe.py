import pygame
import random
import sys

# ----------------------------
# Initialize Pygame
# ----------------------------
pygame.init()
WIDTH, HEIGHT = 600, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Wars")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 48)

# ----------------------------
# Colors
# ----------------------------
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
RED = (255, 0, 0)
LIME = (0, 255, 0)
YELLOW = (255, 255, 0)
BLACK = (0, 0, 0)

# ----------------------------
# Player
# ----------------------------
player_width, player_height = 50, 40
player_x = WIDTH // 2
player_y = HEIGHT - 70
player_speed = 7
player_health = 100

# ----------------------------
# Bullets
# ----------------------------
bullets = []
bullet_speed = 12
fire_delay = 0

# ----------------------------
# Enemies
# ----------------------------
aliens = []
alien_speed = 2
enemy_bullets = []
enemy_bullet_speed = 6
boss = None
boss_spawned_scores = set()

# ----------------------------
# Score & Level
# ----------------------------
score = 0
level = 1

# ----------------------------
# Game State
# ----------------------------
game_running = True
game_over = False

# ----------------------------
# Starfield
# ----------------------------
stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT)] for _ in range(100)]

# ----------------------------
# Functions
# ----------------------------
def draw_player():
    pygame.draw.polygon(screen, CYAN, [(player_x, player_y),
                                       (player_x - player_width//2, player_y + player_height//2),
                                       (player_x + player_width//2, player_y + player_height//2)])

def draw_bullets():
    for b in bullets:
        pygame.draw.rect(screen, RED, (b[0], b[1], 4, 10))

def draw_enemy_bullets():
    for eb in enemy_bullets:
        pygame.draw.rect(screen, YELLOW, (eb[0], eb[1], 4, 10))

def draw_aliens():
    for a in aliens:
        pygame.draw.rect(screen, LIME, (a[0], a[1], 40, 30))

def draw_boss():
    if boss:
        pygame.draw.rect(screen, RED, (boss['x'], boss['y'], 120, 60))
        # Draw boss health bar
        health_bar_width = int(120 * (boss['health']/40))
        pygame.draw.rect(screen, YELLOW, (boss['x'], boss['y'] - 10, health_bar_width, 5))

def draw_ui():
    health_bar = pygame.Rect(10, 10, player_health * 2, 20)
    pygame.draw.rect(screen, RED, health_bar)
    score_text = font.render(f"Score: {score}  Level: {level}", True, WHITE)
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 10))

def spawn_alien():
    aliens.append([random.randint(20, WIDTH-60), random.randint(-150, -40)])

def spawn_boss():
    global boss
    boss = {'x': WIDTH//2 - 60, 'y': 50, 'health': 40, 'dir': 1}

def collision(rect1, rect2):
    return pygame.Rect(rect1).colliderect(pygame.Rect(rect2))

def reset_game():
    global bullets, aliens, enemy_bullets, boss, score, level, player_health, game_running, game_over, boss_spawned_scores
    bullets.clear()
    aliens.clear()
    enemy_bullets.clear()
    boss = None
    boss_spawned_scores.clear()
    score = 0
    level = 1
    player_health = 100
    game_running = True
    game_over = False

# ----------------------------
# Main Loop
# ----------------------------
spawn_timer = 0
firing = False

while True:
    clock.tick(60)
    screen.fill(BLACK)

    # Stars
    for s in stars:
        pygame.draw.circle(screen, WHITE, s, 2)
        s[1] += 2
        if s[1] > HEIGHT:
            s[0] = random.randint(0, WIDTH)
            s[1] = 0

    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                firing = True
            if event.key == pygame.K_r and game_over:
                reset_game()
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                firing = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        player_x = max(player_x - player_speed, 25)
    if keys[pygame.K_RIGHT]:
        player_x = min(player_x + player_speed, WIDTH - 25)

    # Shooting
    if firing and game_running:
        if fire_delay == 0:
            bullets.append([player_x, player_y - 20])
            fire_delay = 10  # control bullet rate
    if fire_delay > 0:
        fire_delay -= 1

    # Update bullets
    for b in bullets[:]:
        b[1] -= bullet_speed
        if b[1] < 0:
            bullets.remove(b)

    # Spawn aliens
    spawn_timer += 1
    if spawn_timer % max(20, 60 - level*3) == 0 and game_running:
        spawn_alien()

    # Move aliens
    for a in aliens[:]:
        a[1] += alien_speed
        if a[1] > HEIGHT:
            aliens.remove(a)
            player_health -= 10
        # Alien shoots
        if random.randint(0, 100) < 2:
            enemy_bullets.append([a[0] + 20, a[1] + 30])

    # Update enemy bullets
    for eb in enemy_bullets[:]:
        eb[1] += enemy_bullet_speed
        if eb[1] > HEIGHT:
            enemy_bullets.remove(eb)
        elif collision((player_x-25, player_y, 50, 40), (eb[0], eb[1], 4, 10)):
            player_health -= 10
            enemy_bullets.remove(eb)

    # Check bullet collisions
    for a in aliens[:]:
        for b in bullets[:]:
            if collision((a[0], a[1], 40, 30), (b[0], b[1], 4, 10)):
                score += 5
                bullets.remove(b)
                aliens.remove(a)
                break

    # Boss logic
    if score > 0 and score % 40 == 0 and score not in boss_spawned_scores:
        spawn_boss()
        boss_spawned_scores.add(score)

    if boss:
        boss['x'] += boss['dir']*3
        if boss['x'] < 0 or boss['x'] > WIDTH-120:
            boss['dir'] *= -1
        if random.randint(0,100) < 3:
            enemy_bullets.append([boss['x'] + 60, boss['y'] + 60])
        for b in bullets[:]:
            if collision((boss['x'], boss['y'], 120, 60), (b[0], b[1], 4, 10)):
                boss['health'] -= 1
                bullets.remove(b)
                if boss['health'] <= 0:
                    score += 50
                    boss = None
                    level += 1

    # Draw everything
    draw_player()
    draw_bullets()
    draw_enemy_bullets()
    draw_aliens()
    draw_boss()
    draw_ui()

    # Game Over
    if player_health <= 0:
        game_running = False
        game_over = True
        over_text = big_font.render("GAME OVER", True, RED)
        restart_text = font.render("Press R to Restart", True, WHITE)
        screen.blit(over_text, (WIDTH//2 - over_text.get_width()//2, HEIGHT//2 - 50))
        screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 20))

    pygame.display.update()