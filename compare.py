"""
Compares different hyperparameters (no graphics, so it is fast).

Trains one agent per value and saves a chart in hyperparameters.png.
Run:   .venv/bin/python compare.py
"""

import matplotlib.pyplot as plt
from snake_game import SnakeGame
from agent import QAgent

GAMES = 1000


def train(learning_rate, discount):
    """Trains one agent and returns the score of every game."""
    game = SnakeGame()
    agent = QAgent(learning_rate=learning_rate, discount=discount)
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
        agent.epsilon = max(0.01, agent.epsilon * 0.99)

    return scores


def moving_average(scores):
    """Average of the last 50 games, so the line is easier to read."""
    averages = []
    for i in range(len(scores)):
        last_50 = scores[max(0, i - 49):i + 1]
        averages.append(sum(last_50) / len(last_50))
    return averages


fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5))

# Left: change the discount, keep learning_rate = 0.1
for discount in [0.0, 0.5, 0.9]:
    scores = train(learning_rate=0.1, discount=discount)
    left.plot(moving_average(scores), label=f"discount = {discount}")
    print(f"discount {discount}: average of last 100 games = {sum(scores[-100:]) / 100:.1f}")

# Right: change the learning rate, keep discount = 0.9
for learning_rate in [0.01, 0.1, 0.5]:
    scores = train(learning_rate=learning_rate, discount=0.9)
    right.plot(moving_average(scores), label=f"learning_rate = {learning_rate}")
    print(f"learning_rate {learning_rate}: average of last 100 games = {sum(scores[-100:]) / 100:.1f}")

left.set_title("Effect of the discount (learning_rate = 0.1)")
right.set_title("Effect of the learning rate (discount = 0.9)")
for chart in (left, right):
    chart.set_xlabel("Game")
    chart.set_ylabel("Score (average of last 50 games)")
    chart.legend()

plt.tight_layout()
plt.savefig("hyperparameters.png")
print("Chart saved in hyperparameters.png")
