import pygame
import math
import random
import sys

# --- Initialize Pygame ---
pygame.init()
pygame.mixer.init()

# --- Constants ---
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (150, 150, 150)

# Sounds
shoot_sound = pygame.mixer.Sound(pygame.mixer.Sound(file=None))  # Placeholder

# --- Screen ---
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Tower Defense")

# --- Clock ---
clock = pygame.time.Clock()

# --- Game variables ---
money = 100
health = 10
wave_number = 1
tower_cost = 50
enemies = []
towers = []
projectiles = []
game_over = False

# --- Path for enemies ---
path = [(0, 250), (150, 250), (150, 400), (650, 400), (650, 100), (800, 100)]

# --- Classes ---
class Enemy:
    def __init__(self):
        self.width = 30
        self.height = 30
        self.color = RED
        self.speed = 1 + wave_number*0.1
        self.path_index = 0
        self.x, self.y = path[0]
        self.max_health = 100
        self.health = self.max_health

    def move(self):
        if self.path_index < len(path)-1:
            target_x, target_y = path[self.path_index+1]
            dx = target_x - self.x
            dy = target_y - self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                dx, dy = dx/dist, dy/dist
            self.x += dx * self.speed
            self.y += dy * self.speed
            if dist < self.speed:
                self.path_index += 1
        else:
            global health
            health -= 1
            enemies.remove(self)

    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        # Health bar
        pygame.draw.rect(screen, RED, (self.x, self.y-10, self.width, 5))
        pygame.draw.rect(screen, GREEN, (self.x, self.y-10, self.width*(self.health/self.max_health), 5))

class Tower:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 100
        self.color = BLUE
        self.fire_rate = 60  # frames
        self.counter = 0

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), 20)
        # range circle
        pygame.draw.circle(screen, GRAY, (self.x, self.y), self.radius, 1)

    def shoot(self):
        self.counter += 1
        if self.counter >= self.fire_rate:
            for enemy in enemies:
                dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
                if dist <= self.radius:
                    projectiles.append(Projectile(self.x, self.y, enemy))
                    self.counter = 0
                    shoot_sound.play()
                    break

class Projectile:
    def __init__(self, x, y, target):
        self.x = x
        self.y = y
        self.target = target
        self.speed = 5
        self.color = YELLOW
        self.damage = 20

    def move(self):
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        dist = math.hypot(dx, dy)
        if dist == 0:
            dist = 1
        dx, dy = dx/dist, dy/dist
        self.x += dx * self.speed
        self.y += dy * self.speed

        if dist < self.speed:
            self.target.health -= self.damage
            if self.target.health <= 0 and self.target in enemies:
                enemies.remove(self.target)
                global money
                money += 10
            if self in projectiles:
                projectiles.remove(self)

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 5)

# --- Helper Functions ---
def draw_ui():
    font = pygame.font.SysFont(None, 30)
    money_text = font.render(f"Money: {money}", True, WHITE)
    health_text = font.render(f"Health: {health}", True, WHITE)
    wave_text = font.render(f"Wave: {wave_number}", True, WHITE)
    screen.blit(money_text, (10, 10))
    screen.blit(health_text, (10, 40))
    screen.blit(wave_text, (10, 70))

def spawn_wave():
    for _ in range(5 + wave_number*2):
        enemies.append(Enemy())

# --- Main Loop ---
spawn_wave()
while True:
    screen.fill(BLACK)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            if money >= tower_cost:
                towers.append(Tower(mx, my))
                money -= tower_cost

    if health <= 0:
        font = pygame.font.SysFont(None, 60)
        game_over_text = font.render("GAME OVER", True, RED)
        screen.blit(game_over_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2))
    else:
        for tower in towers:
            tower.draw()
            tower.shoot()
        for enemy in enemies:
            enemy.move()
            enemy.draw()
        for projectile in projectiles:
            projectile.move()
            projectile.draw()
        draw_ui()

    pygame.display.update()
    clock.tick(FPS)
