import pygame
import math
import random
import time

pygame.init()

WIDTH, HEIGHT = 800, 600
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("✨ Neon Brick Breaker ✨")

FPS = 60
PADDLE_WIDTH = 120
PADDLE_HEIGHT = 20
BALL_RADIUS = 12

# Enhanced fonts
LIVES_FONT = pygame.font.SysFont("arial", 32, bold=True)
TITLE_FONT = pygame.font.SysFont("arial", 48, bold=True)
SCORE_FONT = pygame.font.SysFont("arial", 24, bold=True)

# Color scheme - Neon/Cyberpunk theme
COLORS = {
    'bg_dark': (15, 15, 35),
    'bg_light': (25, 25, 55),
    'neon_blue': (0, 200, 255),
    'neon_pink': (255, 20, 147),
    'neon_green': (57, 255, 20),
    'neon_yellow': (255, 255, 0),
    'neon_purple': (138, 43, 226),
    'neon_orange': (255, 165, 0),
    'white': (255, 255, 255),
    'black': (0, 0, 0),
    'red': (255, 50, 50)
}

# Particle system
class Particle:
    def __init__(self, x, y, color, vel_x=None, vel_y=None):
        self.x = x
        self.y = y
        self.color = color
        self.vel_x = vel_x or random.uniform(-3, 3)
        self.vel_y = vel_y or random.uniform(-5, -1)
        self.life = 60
        self.max_life = 60
        self.size = random.uniform(2, 5)
    
    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.1  # gravity
        self.life -= 1
        
    def draw(self, win):
        alpha = int(255 * (self.life / self.max_life))
        size = int(self.size * (self.life / self.max_life))
        if size > 0:
            # Create a surface with per-pixel alpha
            particle_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            color_with_alpha = (*self.color, alpha)
            pygame.draw.circle(particle_surf, color_with_alpha, (size, size), size)
            win.blit(particle_surf, (self.x - size, self.y - size))
    
    def is_alive(self):
        return self.life > 0

particles = []


class Paddle:
    VEL = 6

    def __init__(self, x, y, width, height, color):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.glow_radius = 0

    def draw(self, win):
        # Draw glow effect
        glow_surf = pygame.Surface((self.width + 20, self.height + 20), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (*COLORS['neon_blue'], 30), 
                        (10, 10, self.width, self.height), border_radius=self.height//2)
        win.blit(glow_surf, (self.x - 10, self.y - 10))
        
        # Draw main paddle with gradient effect
        pygame.draw.rect(win, COLORS['neon_blue'], 
                        (self.x, self.y, self.width, self.height), border_radius=self.height//2)
        
        # Add highlight
        highlight_rect = (self.x + 2, self.y + 2, self.width - 4, self.height//3)
        pygame.draw.rect(win, COLORS['white'], highlight_rect, border_radius=self.height//4)

    def move(self, direction=1):
        self.x = self.x + self.VEL * direction


class Ball:
    VEL = 5

    def __init__(self, x, y, radius, color):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.x_vel = 0
        self.y_vel = -self.VEL
        self.trail = []
        self.glow_pulse = 0

    def move(self):
        # Add current position to trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > 8:
            self.trail.pop(0)
            
        self.x += self.x_vel
        self.y += self.y_vel
        self.glow_pulse += 0.2

    def set_vel(self, x_vel, y_vel):
        self.x_vel = x_vel
        self.y_vel = y_vel

    def draw(self, win):
        # Draw trail
        for i, (trail_x, trail_y) in enumerate(self.trail):
            alpha = int(255 * (i / len(self.trail)) * 0.3)
            trail_radius = int(self.radius * (i / len(self.trail)) * 0.8)
            if trail_radius > 0:
                trail_surf = pygame.Surface((trail_radius * 4, trail_radius * 4), pygame.SRCALPHA)
                pygame.draw.circle(trail_surf, (*COLORS['neon_pink'], alpha), 
                                 (trail_radius * 2, trail_radius * 2), trail_radius)
                win.blit(trail_surf, (trail_x - trail_radius * 2, trail_y - trail_radius * 2))
        
        # Draw glow effect
        glow_intensity = int(30 + 20 * math.sin(self.glow_pulse))
        glow_surf = pygame.Surface((self.radius * 6, self.radius * 6), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*COLORS['neon_pink'], glow_intensity), 
                          (self.radius * 3, self.radius * 3), self.radius * 2)
        win.blit(glow_surf, (self.x - self.radius * 3, self.y - self.radius * 3))
        
        # Draw main ball
        pygame.draw.circle(win, COLORS['neon_pink'], (int(self.x), int(self.y)), self.radius)
        
        # Add core highlight
        pygame.draw.circle(win, COLORS['white'], 
                          (int(self.x - self.radius//3), int(self.y - self.radius//3)), 
                          self.radius//3)


class Brick:
    def __init__(self, x, y, width, height, health, colors, brick_type="normal"):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.health = health
        self.max_health = health
        self.colors = colors
        self.color = colors[0]
        self.brick_type = brick_type
        self.shimmer_offset = random.uniform(0, math.pi * 2)

    def draw(self, win):
        # Add subtle shimmer effect
        shimmer = int(20 * math.sin(time.time() * 3 + self.shimmer_offset))
        adjusted_color = tuple(max(0, min(255, c + shimmer)) for c in self.color)
        
        # Draw shadow/glow
        shadow_surf = pygame.Surface((self.width + 4, self.height + 4), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (*self.color, 80), (2, 2, self.width, self.height), 
                        border_radius=5)
        win.blit(shadow_surf, (self.x - 2, self.y - 2))
        
        # Draw main brick
        pygame.draw.rect(win, adjusted_color, (self.x, self.y, self.width, self.height), 
                        border_radius=5)
        
        # Add border
        pygame.draw.rect(win, COLORS['white'], (self.x, self.y, self.width, self.height), 
                        width=2, border_radius=5)
        
        # Add highlight based on health
        if self.health > 0:
            highlight_height = max(2, (self.height * self.health) // self.max_health // 2)
            pygame.draw.rect(win, COLORS['white'], 
                           (self.x + 2, self.y + 2, self.width - 4, highlight_height), 
                           border_radius=3)

    def collide(self, ball):
        if not (ball.x <= self.x + self.width and ball.x >= self.x):
            return False
        if not (ball.y - ball.radius <= self.y + self.height):
            return False

        # Create particles on hit
        for _ in range(8):
            particles.append(Particle(
                self.x + self.width // 2,
                self.y + self.height // 2,
                self.color
            ))

        self.hit()
        ball.set_vel(ball.x_vel, ball.y_vel * -1)
        return True

    def hit(self):
        self.health -= 1
        self.color = self.interpolate(
            *self.colors, self.health/self.max_health)

    @staticmethod
    def interpolate(color_a, color_b, t):
        # 'color_a' and 'color_b' are RGB tuples
        # 't' is a value between 0.0 and 1.0
        # this is a naive interpolation
        return tuple(int(a + (b - a) * t) for a, b in zip(color_a, color_b))


def draw_background(win):
    # Gradient background
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        color = tuple(int(COLORS['bg_dark'][i] + (COLORS['bg_light'][i] - COLORS['bg_dark'][i]) * ratio) 
                     for i in range(3))
        pygame.draw.line(win, color, (0, y), (WIDTH, y))
    
    # Add animated stars
    for i in range(50):
        x = (i * 137 + int(time.time() * 20)) % WIDTH
        y = (i * 197 + int(time.time() * 10)) % HEIGHT
        brightness = int(100 + 100 * math.sin(time.time() * 2 + i))
        color = (brightness, brightness, brightness)
        pygame.draw.circle(win, color, (x, y), 1)

def draw(win, paddle, ball, bricks, lives, score):
    draw_background(win)
    
    # Update and draw particles
    global particles
    for particle in particles[:]:
        particle.update()
        if particle.is_alive():
            particle.draw(win)
        else:
            particles.remove(particle)
    
    # Draw game objects
    paddle.draw(win)
    ball.draw(win)

    for brick in bricks:
        brick.draw(win)

    # Enhanced UI
    lives_text = LIVES_FONT.render(f"Lives {lives}", 1, COLORS['neon_pink'])
    win.blit(lives_text, (10, HEIGHT - lives_text.get_height() - 10))
    
    score_text = SCORE_FONT.render(f"SCORE: {score}", 1, COLORS['neon_green'])
    win.blit(score_text, (WIDTH - score_text.get_width() - 10, 10))
    
    # Game title
    title_text = TITLE_FONT.render("NEON BREAKER", 1, COLORS['neon_blue'])
    win.blit(title_text, (WIDTH//2 - title_text.get_width()//2, 10))

    pygame.display.update()


def ball_collision(ball):
    if ball.x - BALL_RADIUS <= 0 or ball.x + BALL_RADIUS >= WIDTH:
        ball.set_vel(ball.x_vel * -1, ball.y_vel)
        # Create particles on wall collision
        for _ in range(5):
            particles.append(Particle(
                ball.x, ball.y,
                COLORS['neon_blue'],
                random.uniform(-2, 2),
                random.uniform(-3, 3)
            ))
    if ball.y + BALL_RADIUS >= HEIGHT or ball.y - BALL_RADIUS <= 0:
        ball.set_vel(ball.x_vel, ball.y_vel * -1)
        # Create particles on top wall collision
        if ball.y - BALL_RADIUS <= 0:
            for _ in range(5):
                particles.append(Particle(
                    ball.x, ball.y,
                    COLORS['neon_yellow'],
                    random.uniform(-2, 2),
                    random.uniform(1, 4)
                ))


def ball_paddle_collision(ball, paddle):
    if not (ball.x <= paddle.x + paddle.width and ball.x >= paddle.x):
        return
    if not (ball.y + ball.radius >= paddle.y):
        return

    # Create particles on paddle collision
    for _ in range(8):
        particles.append(Particle(
            ball.x, paddle.y,
            COLORS['neon_blue'],
            random.uniform(-3, 3),
            random.uniform(-5, -1)
        ))

    paddle_center = paddle.x + paddle.width/2
    distance_to_center = ball.x - paddle_center

    percent_width = distance_to_center / paddle.width
    angle = percent_width * 90
    angle_radians = math.radians(angle)

    x_vel = math.sin(angle_radians) * ball.VEL
    y_vel = math.cos(angle_radians) * ball.VEL * -1

    ball.set_vel(x_vel, y_vel)


def generate_bricks(rows, cols):
    gap = 3
    brick_width = WIDTH // cols - gap
    brick_height = 25

    bricks = []
    color_sets = [
        [COLORS['neon_green'], COLORS['neon_yellow']],
        [COLORS['neon_blue'], COLORS['neon_purple']],
        [COLORS['neon_pink'], COLORS['neon_orange']],
        [COLORS['neon_purple'], COLORS['neon_blue']],
        [COLORS['neon_orange'], COLORS['red']]
    ]
    
    for row in range(rows):
        for col in range(cols):
            # Use different colors for different rows
            color_set = color_sets[row % len(color_sets)]
            health = random.choice([1, 2, 3]) if row > 0 else 1
            
            brick = Brick(
                col * (brick_width + gap) + gap, 
                row * (brick_height + gap) + gap + 60,  # Offset for title
                brick_width, 
                brick_height, 
                health, 
                color_set
            )
            bricks.append(brick)

    return bricks


def main():
    clock = pygame.time.Clock()

    paddle_x = WIDTH/2 - PADDLE_WIDTH/2
    paddle_y = HEIGHT - PADDLE_HEIGHT - 15
    paddle = Paddle(paddle_x, paddle_y, PADDLE_WIDTH, PADDLE_HEIGHT, COLORS['neon_blue'])
    ball = Ball(WIDTH/2, paddle_y - BALL_RADIUS, BALL_RADIUS, COLORS['neon_pink'])

    bricks = generate_bricks(5, 12)
    lives = 3
    score = 0

    def reset():
        paddle.x = paddle_x
        paddle.y = paddle_y
        ball.x = WIDTH/2
        ball.y = paddle_y - BALL_RADIUS
        ball.set_vel(0, -ball.VEL)

    def display_text(text, color=COLORS['neon_pink']):
        # Create a semi-transparent overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        win.blit(overlay, (0, 0))
        
        # Handle multi-line text
        lines = text.split('\n')
        y_offset = 0
        
        for line in lines:
            text_render = TITLE_FONT.render(line, 1, color)
            text_y = HEIGHT/2 - (len(lines) * text_render.get_height())/2 + y_offset
            win.blit(text_render, (WIDTH/2 - text_render.get_width()/2, text_y))
            
            # Add glow effect to text
            glow_surf = pygame.Surface((text_render.get_width() + 20, text_render.get_height() + 20), pygame.SRCALPHA)
            glow_color = tuple(list(color) + [100]) if len(color) == 3 else color
            glow_text = TITLE_FONT.render(line, 1, glow_color)
            glow_surf.blit(glow_text, (10, 10))
            win.blit(glow_surf, (WIDTH/2 - text_render.get_width()/2 - 10, text_y - 10))
            
            y_offset += text_render.get_height() + 10
        
        pygame.display.update()
        pygame.time.delay(2000)

    # Display initial game state with "Press Enter to Begin" prompt
    draw(win, paddle, ball, bricks, lives, score)
    
    # Add overlay for start prompt
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    win.blit(overlay, (0, 0))
    
    prompt_text = TITLE_FONT.render("PRESS ENTER TO BEGIN", 1, COLORS['neon_yellow'])
    prompt_y = HEIGHT/2 - prompt_text.get_height()/2
    win.blit(prompt_text, (WIDTH/2 - prompt_text.get_width()/2, prompt_y))
    
    # Add glow effect to prompt text
    glow_surf = pygame.Surface((prompt_text.get_width() + 20, prompt_text.get_height() + 20), pygame.SRCALPHA)
    glow_color = (*COLORS['neon_yellow'], 100)
    pygame.draw.rect(glow_surf, glow_color, (0, 0, prompt_text.get_width() + 20, prompt_text.get_height() + 20))
    win.blit(glow_surf, (WIDTH/2 - prompt_text.get_width()/2 - 10, prompt_y - 10))
    
    pygame.display.update()
    
    # Wait for Enter key press
    waiting_for_start = True
    while waiting_for_start:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    waiting_for_start = False
    
    run = True
    while run:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] and paddle.x - paddle.VEL >= 0:
            paddle.move(-1)
        if keys[pygame.K_RIGHT] and paddle.x + paddle.width + paddle.VEL <= WIDTH:
            paddle.move(1)

        ball.move()
        ball_collision(ball)
        ball_paddle_collision(ball, paddle)

        for brick in bricks[:]:
            if brick.collide(ball):
                # Add score based on brick health
                score += brick.max_health * 10
                
                # Create explosion particles when brick is destroyed
                if brick.health <= 0:
                    for _ in range(15):
                        particles.append(Particle(
                            brick.x + brick.width // 2,
                            brick.y + brick.height // 2,
                            brick.color,
                            random.uniform(-5, 5),
                            random.uniform(-8, -2)
                        ))
                    bricks.remove(brick)

        # lives check
        if ball.y + ball.radius >= HEIGHT:
            lives -= 1
            
            # Create particles when ball is lost
            for _ in range(20):
                particles.append(Particle(
                    ball.x, ball.y,
                    COLORS['red'],
                    random.uniform(-4, 4),
                    random.uniform(-6, -1)
                ))
            
            ball.x = paddle.x + paddle.width/2
            ball.y = paddle.y - BALL_RADIUS
            ball.set_vel(0, ball.VEL * -1)
            ball.trail = []  # Clear trail

        if lives <= 0:
            bricks = generate_bricks(5, 12)
            lives = 3
            score = 0
            reset()
            display_text("💀 GAME OVER! 💀", COLORS['red'])

        if len(bricks) == 0:
            bonus_score = lives * 500
            score += bonus_score
            bricks = generate_bricks(5, 12)
            lives += 1  # Bonus life for completing level
            reset()
            display_text(f"🎉 LEVEL COMPLETE! +{bonus_score} Bonus! 🎉", COLORS['neon_green'])

        draw(win, paddle, ball, bricks, lives, score)

    pygame.quit()
    quit()


if __name__ == "__main__":
    main()