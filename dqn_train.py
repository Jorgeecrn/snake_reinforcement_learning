"""
PHASE 8 — Trains the DQN agent (neural network) and shows how it improves.

Every SHOW_EVERY games, one game is drawn on screen so you can watch it.
At the end, the score of every game is saved as a chart in scores_dqn.png.

Run:   .venv/bin/python train_dqn.py
"""

import pygame
import matplotlib.pyplot as plt
from snake_game import SnakeGame
from dqn_agent import DQNAgent
from view import draw, CELL

GAMES = 10000
SHOW_EVERY = 1000   # draw 1 game out of every 1000
FPS = 30           # speed of the games we watch

game = SnakeGame()
agent = DQNAgent()
agent.load()   # continue from what it learned last time
scores = []
best = 0

pygame.init()
screen = pygame.display.set_mode((game.width * CELL, game.height * CELL))
font = pygame.font.SysFont(None, 24)
clock = pygame.time.Clock()

for episode in range(GAMES):
    game.reset()
    state = game.get_state()
    done = False
    show = (episode + 1) % SHOW_EVERY == 0

    while not done:
        action = agent.choose_action(state)
        reward, done, score = game.step(action)
        next_state = game.get_state()
        agent.remember(state, action, reward, next_state, done)   # save it in memory
        agent.learn()                                             # train on a random batch
        state = next_state

        if show:
            pygame.event.pump()   # keeps the window responsive
            pygame.display.set_caption(f"Snake RL - game {episode + 1}")
            draw(screen, font, game)
            clock.tick(FPS)

    # Keep the window alive between the games we watch
    pygame.display.set_caption(f"Snake RL - training game {episode + 1}...")
    pygame.event.pump()

    scores.append(score)
    if score > best:
        best = score
        print(f"New record in game {episode + 1}: {score} apples")
    agent.epsilon = max(0.01, agent.epsilon * 0.99)   # explore less over time

    if (episode + 1) % 100 == 0:
        average = sum(scores[-100:]) / 100
        print(f"Games {episode + 1}: average score {average:.1f}, best {best}")
        agent.save()   # save progress, so Ctrl+C loses at most 100 games

pygame.quit()
agent.save()
print("Model saved in model.pth")

# Chart: score of each game + the average of the last 50 games
averages = []
for i in range(len(scores)):
    last_50 = scores[max(0, i - 49):i + 1]
    averages.append(sum(last_50) / len(last_50))
plt.plot(scores, alpha=0.3, label="Score per game")
plt.plot(averages, label="Average of last 50 games")
plt.xlabel("Game")
plt.ylabel("Score (apples eaten)")
plt.title("Snake DQN: training progress")
plt.legend()
plt.savefig("scores_dqn.png")
print("Chart saved in scores_dqn.png")
