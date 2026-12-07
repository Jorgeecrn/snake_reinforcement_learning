"""
PHASE 8 — A Deep Q-Network (DQN) agent.

Same idea as the Q-learning agent, but the notebook (Q-table) is replaced by a
neural network that CALCULATES the 3 scores from the 14 state values.
"""

import os
import random
from collections import deque

import torch
import torch.nn as nn


class DQNAgent:
    def __init__(self, learning_rate=0.001, discount=0.9):
        # The network: 14 inputs -> 256 hidden neurons -> 3 scores
        self.model = nn.Sequential(
            nn.Linear(14, 256),
            nn.ReLU(),
            nn.Linear(256, 3),
        )
        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=learning_rate)
        self.loss_function = nn.MSELoss()   # error = (predicted - target) squared
        self.discount = discount
        self.epsilon = 1.0
        self.memory = deque(maxlen=100_000)   # when full, the oldest experiences are dropped

    def choose_action(self, state):
        """Explore (random move) or exploit (best score)."""
        if random.random() < self.epsilon:
            return random.randrange(3)
        with torch.no_grad():
            scores = self.model(torch.tensor(state, dtype=torch.float))
        return int(scores.argmax())

    def remember(self, state, action, reward, next_state, done):
        """Saves one experience in the replay memory."""
        self.memory.append((state, action, reward, next_state, done))

    def learn(self, batch_size=64):
        """Trains the network on a random batch of past experiences."""
        if len(self.memory) < batch_size:
            return
        batch = random.sample(self.memory, batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)

        states = torch.tensor(states, dtype=torch.float)
        actions = torch.tensor(actions)
        rewards = torch.tensor(rewards, dtype=torch.float)
        next_states = torch.tensor(next_states, dtype=torch.float)
        dones = torch.tensor(dones, dtype=torch.float)

        # What the network says now for the action that was taken
        predicted = self.model(states)[range(batch_size), actions]

        # What it should be: the same rule as Q-learning
        with torch.no_grad():
            best_next = self.model(next_states).max(dim=1).values
        target = rewards + self.discount * best_next * (1 - dones)   # no future if done

        # Backpropagation: adjust all the weights a little to reduce the error
        loss = self.loss_function(predicted, target)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

    def save(self, path="model.pth"):
        """Saves the network weights and epsilon."""
        torch.save({"weights": self.model.state_dict(), "epsilon": self.epsilon}, path)

    def load(self, path="model.pth"):
        """Loads a saved network, if the file exists."""
        if not os.path.exists(path):
            print("No saved model: starting from zero")
            return
        data = torch.load(path)
        self.model.load_state_dict(data["weights"])
        self.epsilon = data["epsilon"]
        print(f"Model loaded, epsilon {self.epsilon:.2f}")
