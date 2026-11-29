"""
PHASE 4 — A Q-learning agent.

The agent keeps a "notebook" (the Q-table): for every state it has seen,
3 scores, one per action, that say how good that action is in that state.
"""

import os
import pickle
import random


class QAgent:
    def __init__(self, learning_rate=0.1, discount=0.9):
        self.q_table = {}                   # state -> [score_straight, score_right, score_left]
        self.learning_rate = learning_rate  # how much each new experience changes a score
        self.discount = discount            # how much the future counts
        self.epsilon = 1.0                  # chance of a random move (exploration).      #episolon=1 tooo random, epsilon=0.01 almost decisive

    def get_scores(self, state):
        """Returns the 3 scores for this state (all 0 the first time)."""
        key = tuple(state)
        if key not in self.q_table:
            self.q_table[key] = [0.0, 0.0, 0.0]
        return self.q_table[key]

    def choose_action(self, state):
        """Explore (random move) or exploit (best score)."""
        if random.random() < self.epsilon:
            return random.randrange(3)
        scores = self.get_scores(state)
        return scores.index(max(scores))

    def learn(self, state, action, reward, next_state, done):
        """Corrects the score of the action we just took."""
        scores = self.get_scores(state)

        # What it was worth: the reward now + a bit of how good the next situation is
        if done:
            target = reward
        else:
            target = reward + self.discount * max(self.get_scores(next_state))

        # Move the old score a little towards that target
        scores[action] += self.learning_rate * (target - scores[action])

    def save(self, path="model.pkl"):
        """Saves what the agent has learned (Q-table + epsilon) to a file."""
        with open(path, "wb") as file:
            pickle.dump({"q_table": self.q_table, "epsilon": self.epsilon}, file)

    def load(self, path="model.pkl"):
        """Loads what the agent learned before, if the file exists."""
        if not os.path.exists(path):
            print("No saved model: starting from zero")
            return
        with open(path, "rb") as file:
            data = pickle.load(file)
        self.q_table = data["q_table"]
        self.epsilon = data["epsilon"]
        print(f"Model loaded: {len(self.q_table)} states known, epsilon {self.epsilon:.2f}")
