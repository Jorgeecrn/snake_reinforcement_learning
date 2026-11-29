"""
PHASE 4 — Trains the agent (no graphics, so it is fast).

Run:   .venv/bin/python train.py
"""

from snake_game import SnakeGame
from agent import QAgent

GAMES = 1000

game = SnakeGame()
agent = QAgent()
scores = []

for episode in range(GAMES):
    game.reset()
    state = game.get_state()
    done = False

    while not done:
        action = agent.choose_action(state)
        reward, done, score = game.step(action)
        next_state = game.get_state()
        agent.learn(state, action, reward, next_state, done)
        state = next_state

    scores.append(score)
    agent.epsilon = max(0.01, agent.epsilon * 0.99)   # explore less over time

    if (episode + 1) % 100 == 0:
        average = sum(scores[-100:]) / 100
        print(f"Games {episode + 1}: average score {average:.1f}, best {max(scores)}")
