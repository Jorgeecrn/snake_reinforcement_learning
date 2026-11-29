"""
PHASE 1 — Snake game logic as a reinforcement learning "environment".

There are NO graphics yet. Only the rules of the game.
The agent (later on) will only talk to this file through:
    reset()       -> starts a new game
    step(action)  -> advances one step and returns (reward, done, score)

Look for the blocks marked with  TODO  and complete them.
When you're done, run:   .venv/bin/python snake_game.py
"""

import random

# Directions as vectors (dx, dy). On screen, y grows DOWNWARD.
RIGHT = (1, 0)
DOWN  = (0, 1)
LEFT  = (-1, 0)
UP    = (0, -1)

# Clockwise order (this will be useful for turning!)
CLOCKWISE = [RIGHT, DOWN, LEFT, UP]

# Actions RELATIVE to the current direction
STRAIGHT, TURN_RIGHT, TURN_LEFT = 0, 1, 2


class SnakeGame:
    def __init__(self, width=20, height=20):
        self.width = width   # in cells
        self.height = height
        self.reset()

    def reset(self):
        """Starts a new game."""
        center = (self.width // 2, self.height // 2)
        self.direction = RIGHT
        # The snake is a list of cells (x, y). The head is element 0.
        self.snake = [center,
                      (center[0] - 1, center[1]),
                      (center[0] - 2, center[1])]
        self.score = 0
        self.steps_without_food = 0
        self._place_food()

    def _place_food(self):
        """Places the food on a random free cell."""
        while True:
            x = random.randrange(self.width)
            y = random.randrange(self.height)
            if (x, y) not in self.snake:   # is the cell free?
                self.food = (x, y)
                return

    def is_collision(self, point):
        """Would the snake crash if its head were at `point`?"""
        x, y = point
        # TODO 2: return True if `point` is outside the board
        #         or if it matches any part of the snake's body.
        #         Hint: the body is self.snake[1:]
        pass

    def _turn(self, action):
        """Updates self.direction according to the relative action."""
        i = CLOCKWISE.index(self.direction)
        # TODO 3: use CLOCKWISE and the index i to change the direction:
        #   STRAIGHT   -> same direction
        #   TURN_RIGHT -> next one clockwise
        #   TURN_LEFT  -> previous one clockwise
        #   Hint: the % (modulo) operator keeps you inside the list
        pass

    def step(self, action):
        """Advances one step. Returns (reward, done, score)."""
        self.steps_without_food += 1
        self._turn(action)

        # New head position
        hx, hy = self.snake[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)

        # TODO 4: complete the rules and the rewards:
        #   a) If there is a collision, or it has gone too many steps without eating
        #      (for example, more than 100 * len(self.snake)),
        #      the game ends: return (-10, True, self.score)
        #   b) Insert the new head at the beginning of self.snake
        #   c) If the head is on the food: add 1 point, reward +10,
        #      reset steps_without_food and place new food (the snake grows)
        #   d) Otherwise: reward 0 and remove the tail (self.snake.pop())
        #
        #   QUESTION: why do you think the steps-without-food limit is needed?

        reward = 0
        return reward, False, self.score


# ----------------------------------------------------------------------
# Quick test: a snake that moves RANDOMLY. It should die soon.
# ----------------------------------------------------------------------
if __name__ == "__main__":
    game = SnakeGame()
    for episode in range(5):
        game.reset()
        done, steps = False, 0
        while not done:
            action = random.choice([STRAIGHT, TURN_RIGHT, TURN_LEFT])
            reward, done, score = game.step(action)
            steps += 1
            if steps > 10_000:
                print("⚠️  The game never ends: check TODO 4")
                break
        print(f"Game {episode + 1}: {steps} steps, {score} points")
