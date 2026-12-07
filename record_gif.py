"""
Records the trained DQN agent playing and saves it as snake.gif.

It first plays TRIES games without drawing (fast), finds the best one,
and then replays exactly that game to record it.

Run:   .venv/bin/python record_gif.py
"""

import random
import pygame
from PIL import Image
from snake_game import SnakeGame
from dqn_agent import DQNAgent
from view import draw, CELL

TRIES = 10          # games to try before choosing the best one
MAX_STEPS = 2000    # stop after this many steps, so the GIF is not too big

game = SnakeGame()
agent = DQNAgent()
agent.load()
agent.epsilon = 0   # no random moves: show what it has really learned


def play(seed, screen=None, font=None):
    """Plays one game. The seed makes the food appear in the same places every time."""
    random.seed(seed)
    game.reset()
    state = game.get_state()
    done = False
    steps = 0
    frames = []
    while not done and steps < MAX_STEPS:
        action = agent.choose_action(state)
        reward, done, score = game.step(action)
        state = game.get_state()
        steps += 1
        if screen:
            draw(screen, font, game)
            # Take a "photo" of the window and keep it as one frame of the GIF
            pixels = pygame.image.tobytes(screen, "RGB")
            frames.append(Image.frombytes("RGB", screen.get_size(), pixels))
    return game.score, frames


# 1. Try several games without drawing and keep the best one
best_seed, best_score = 0, -1
for seed in range(TRIES):
    score, _ = play(seed)
    print(f"Try {seed + 1}: {score} apples")
    if score > best_score:
        best_seed, best_score = seed, score

# 2. Replay that game, this time drawing and recording it
pygame.init()
screen = pygame.display.set_mode((game.width * CELL, game.height * CELL))
font = pygame.font.SysFont(None, 24)
score, frames = play(best_seed, screen, font)
pygame.quit()

# 40 ms per frame, loop forever
frames[0].save("snake.gif", save_all=True, append_images=frames[1:], duration=40, loop=0)
print(f"GIF saved in snake.gif: {len(frames)} frames, {score} apples")
