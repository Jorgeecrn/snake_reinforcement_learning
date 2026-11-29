"""
PHASE 2 — Draws the Snake game with pygame.

The snake still moves RANDOMLY: this only checks that the drawing works.
Run:   .venv/bin/python view.py
"""

import random
import pygame
from snake_game import SnakeGame, STRAIGHT, TURN_RIGHT, TURN_LEFT

CELL = 20   # size of one cell, in pixels
FPS = 10    # steps per second (higher = faster)

BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED   = (200, 0, 0)
WHITE = (255, 255, 255)


def draw(screen, font, game):
    """Draws one frame: background, snake, food and score."""
    screen.fill(BLACK)

    for x, y in game.snake:
        pygame.draw.rect(screen, GREEN, (x * CELL, y * CELL, CELL, CELL))

    fx, fy = game.food
    pygame.draw.rect(screen, RED, (fx * CELL, fy * CELL, CELL, CELL))

    text = font.render(f"Score: {game.score}", True, WHITE)
    screen.blit(text, (5, 5))

    pygame.display.flip()   # show the finished frame


if __name__ == "__main__":
    pygame.init()
    game = SnakeGame()
    screen = pygame.display.set_mode((game.width * CELL, game.height * CELL))
    pygame.display.set_caption("Snake RL")
    font = pygame.font.SysFont(None, 24)
    clock = pygame.time.Clock()

    running = True
    while running:
        # Close the window -> stop the program
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        action = random.choice([STRAIGHT, TURN_RIGHT, TURN_LEFT])
        reward, done, score = game.step(action)
        if done:
            print(f"Game over: {score} points")
            game.reset()

        draw(screen, font, game)
        clock.tick(FPS)

    pygame.quit()
