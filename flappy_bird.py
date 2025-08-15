import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRAVITY = 0.5
FLAP_STRENGTH = -10
PIPE_SPEED = 3
PIPE_GAP = 200
PIPE_WIDTH = 80
BIRD_SIZE = 30

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
SKY_BLUE = (135, 206, 235)

class Bird:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocity = 0
        self.size = BIRD_SIZE
        
    def flap(self):
        self.velocity = FLAP_STRENGTH
        
    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity
        
    def draw(self, screen):
        pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), self.size // 2)
        # Draw bird's eye
        pygame.draw.circle(screen, BLACK, (int(self.x + 8), int(self.y - 5)), 3)
        # Draw bird's beak
        pygame.draw.polygon(screen, (255, 165, 0), [
            (int(self.x + 15), int(self.y)),
            (int(self.x + 25), int(self.y - 3)),
            (int(self.x + 25), int(self.y + 3))
        ])
        
    def get_rect(self):
        return pygame.Rect(self.x - self.size // 2, self.y - self.size // 2, 
                          self.size, self.size)

class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = PIPE_WIDTH
        self.gap_y = random.randint(150, SCREEN_HEIGHT - 150)
        self.gap_height = PIPE_GAP
        self.passed = False
        
    def update(self):
        self.x -= PIPE_SPEED
        
    def draw(self, screen):
        # Top pipe
        pygame.draw.rect(screen, GREEN, (self.x, 0, self.width, self.gap_y))
        # Bottom pipe
        pygame.draw.rect(screen, GREEN, (self.x, self.gap_y + self.gap_height, 
                                       self.width, SCREEN_HEIGHT - (self.gap_y + self.gap_height)))
        
        # Pipe caps
        pygame.draw.rect(screen, (0, 200, 0), (self.x - 5, self.gap_y - 20, self.width + 10, 20))
        pygame.draw.rect(screen, (0, 200, 0), (self.x - 5, self.gap_y + self.gap_height, 
                                              self.width + 10, 20))
        
    def get_rects(self):
        top_rect = pygame.Rect(self.x, 0, self.width, self.gap_y)
        bottom_rect = pygame.Rect(self.x, self.gap_y + self.gap_height, 
                                 self.width, SCREEN_HEIGHT - (self.gap_y + self.gap_height))
        return top_rect, bottom_rect

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 36)
        
        self.reset_game()
        
    def reset_game(self):
        self.bird = Bird(200, SCREEN_HEIGHT // 2)
        self.pipes = [Pipe(SCREEN_WIDTH + i * 300) for i in range(3)]
        self.score = 0
        self.game_over = False
        self.game_started = False
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not self.game_started:
                        self.game_started = True
                    if not self.game_over:
                        self.bird.flap()
                    else:
                        self.reset_game()
        return True
        
    def update(self):
        if not self.game_over and self.game_started:
            self.bird.update()
            
            # Update pipes
            for pipe in self.pipes:
                pipe.update()
                
                # Check if bird passed pipe
                if not pipe.passed and pipe.x + pipe.width < self.bird.x:
                    pipe.passed = True
                    self.score += 1
                    
            # Remove pipes that are off screen
            self.pipes = [pipe for pipe in self.pipes if pipe.x + pipe.width > 0]
            
            # Add new pipes
            if len(self.pipes) < 3:
                self.pipes.append(Pipe(max(pipe.x for pipe in self.pipes) + 300))
                
            # Check collisions
            bird_rect = self.bird.get_rect()
            
            # Check if bird hits the ground or ceiling
            if self.bird.y <= 0 or self.bird.y >= SCREEN_HEIGHT:
                self.game_over = True
                
            # Check collision with pipes
            for pipe in self.pipes:
                top_rect, bottom_rect = pipe.get_rects()
                if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect):
                    self.game_over = True
                    
    def draw(self):
        # Draw background
        self.screen.fill(SKY_BLUE)
        
        # Draw ground
        pygame.draw.rect(self.screen, (139, 69, 19), (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
        
        # Draw pipes
        for pipe in self.pipes:
            pipe.draw(self.screen)
            
        # Draw bird
        self.bird.draw(self.screen)
        
        # Draw score
        if self.game_started:
            score_text = self.font.render(f"Score: {self.score}", True, BLACK)
            self.screen.blit(score_text, (10, 10))
        
        # Draw game over screen
        if self.game_over:
            game_over_text = self.font.render("Game Over!", True, RED)
            restart_text = self.small_font.render("Press SPACE to restart", True, BLACK)
            
            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            
            self.screen.blit(game_over_text, game_over_rect)
            self.screen.blit(restart_text, restart_rect)
        elif not self.game_started:
            start_text = self.font.render("Press SPACE to start", True, BLACK)
            start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(start_text, start_rect)
            
        pygame.display.flip()
        
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()