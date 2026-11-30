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
        self.width = width   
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
        """Would the snake crash if its head were at `(x,y) point`?"""
        x, y = point
        outside = x < 0 or x >= self.width or y < 0 or y >= self.height
        hits_body = point in self.snake[1:]
        return outside or hits_body

    def _turn(self, action):
        """Updates self.direction according to the relative action."""
        i = CLOCKWISE.index(self.direction)
        if action == TURN_RIGHT:
            self.direction = CLOCKWISE[(i + 1) % 4]   # next clockwise
        elif action == TURN_LEFT:
            self.direction = CLOCKWISE[(i - 1) % 4]   # previous clockwise
        # STRAIGHT: keeps the same direction

    def free_space(self, start):
        """Counts the free cells the snake could reach from `start` (0 if it would crash)."""
        if self.is_collision(start):
            return 0
        body = set(self.snake)
        seen = {start}
        to_visit = [start]
        while to_visit:
            x, y = to_visit.pop()
            for dx, dy in CLOCKWISE:
                cell = (x + dx, y + dy)
                cx, cy = cell
                inside = 0 <= cx < self.width and 0 <= cy < self.height
                if inside and cell not in body and cell not in seen:
                    seen.add(cell)
                    to_visit.append(cell)
        return len(seen)

    def get_state(self):
        """The 14 values (0 or 1) the agent sees before each move."""
        hx, hy = self.snake[0]
        fx, fy = self.food
        i = CLOCKWISE.index(self.direction)

        # The cell in front of the head, to its right and to its left
        dx, dy = CLOCKWISE[i]
        front = (hx + dx, hy + dy)
        dx, dy = CLOCKWISE[(i + 1) % 4]
        right = (hx + dx, hy + dy)
        dx, dy = CLOCKWISE[(i - 1) % 4]
        left = (hx + dx, hy + dy)

        state = [      #Input list that agent will look at to decide what to do next
            # Danger: would it crash there?
            self.is_collision(front),
            self.is_collision(right),
            self.is_collision(left),

            # Trap: would it end up in a space smaller than its own body?
            self.free_space(front) < len(self.snake),
            self.free_space(right) < len(self.snake),
            self.free_space(left) < len(self.snake),

            # Direction it is facing now (only one is True)
            self.direction == LEFT,
            self.direction == RIGHT,
            self.direction == UP,
            self.direction == DOWN,

            # Where the food is, compared to the head
            fx < hx,   # food is to the left
            fx > hx,   # food is to the right
            fy < hy,   # food is up
            fy > hy,   # food is down
        ]
        return [int(value) for value in state]   # True/False -> 1/0

    def step(self, action):
        """Advances one step. Returns (reward, done, score)."""
        self.steps_without_food += 1
        self._turn(action)

        # New head position
        hx, hy = self.snake[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)

        # a) Game over: crash, or too long without eating
        too_hungry = self.steps_without_food > 100 * len(self.snake)
        if self.is_collision(new_head) or too_hungry:
            return -10, True, self.score

        # b) Move forward: the new head goes at the front
        self.snake.insert(0, new_head)

        # c) Ate the food: keep the tail, so the snake grows
        if new_head == self.food:
            self.score += 1
            self.steps_without_food = 0
            self._place_food()
            return 10, False, self.score

        # d) Normal step: remove the tail, so the length stays the same
        self.snake.pop()
        return 0, False, self.score


# ----------------------------------------------------------------------
# Quick test: a snake that moves RANDOMLY. It should die soon.
# ----------------------------------------------------------------------
if __name__ == "__main__":
    game = SnakeGame()
    for episode in range(20):
        game.reset()
        done, steps = False, 0
        while not done:
            action = random.choice([STRAIGHT, TURN_RIGHT, TURN_LEFT])
            reward, done, score = game.step(action)
            steps += 1
            if steps > 10_000:
                print("⚠️  The game never ends")
                break
        print(f"Game {episode + 1}: {steps} steps, {score} points")
