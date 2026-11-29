# Snake Reinforcement Learning 🐍

An agent that learns to play Snake from scratch using **Reinforcement Learning**.
Nobody tells it the rules or the strategy: it only gets a reward when it eats (+10)
or dies (-10), and it learns by trial and error.

## Roadmap

- [x] **Phase 1 — Environment:** the game rules, with no graphics
- [x] **Phase 2 — Visualization:** draw the game with `pygame`
- [x] **Phase 3 — State:** the 11 values the agent "sees" before each move
- [x] **Phase 4 — Agent:** the model that learns from the rewards
- [x] **Phase 5 — Training:** watch it improve and plot the score per game

---

## Phase 1 — Environment

`snake_game.py` contains the game as a Reinforcement Learning *environment*.
The agent only talks to it through two methods:

```python
reset()       # starts a new game
step(action)  # moves one step and returns (reward, done, score)
```

### Actions

The agent has 3 actions, **relative** to the direction the snake is facing:

| Action       | Value |
|--------------|-------|
| `STRAIGHT`   | 0     |
| `TURN_RIGHT` | 1     |
| `TURN_LEFT`  | 2     |

Using 4 absolute actions (up, down, left, right) would mean that one of them is
always a 180º turn into the snake's own body. With 3 relative actions every
action is valid, so the **action space** is smaller and the agent learns faster.

### Rewards

| Event              | Reward |
|--------------------|--------|
| Eats the food      | +10    |
| Dies               | -10    |
| Any other step     | 0      |

The values are balanced on purpose: a huge death penalty would make the agent too
afraid to go for the food, and a tiny food reward would not be worth the risk.

### Rules

- The board is 20 × 20 cells.
- The snake dies if it hits a wall or its own body.
- The food always appears on a free cell, so the agent never gets a reward it did not earn.
- The game also ends if the snake goes more than `100 × length` steps without eating.
  Without this limit, the agent could learn to move in circles forever: it would never
  die, but it would never eat either.

### Run it

```bash
python3 snake_game.py
```

It plays 5 games with **random** actions. This is the baseline that the trained agent
will have to beat:

```
Game 1: 44 steps, 0 points
Game 2: 162 steps, 0 points
...
```

---

## Phase 2 — Visualization

`view.py` draws the game with `pygame`, so you can watch the snake play.

```bash
python3 view.py
```

The drawing lives in a **separate file** on purpose: the environment (`snake_game.py`)
has no graphics at all. Drawing at 10 frames per second is great for watching, but
training needs hundreds of thousands of steps: that would take hours on screen and only
seconds without it. Keeping them apart lets us turn the drawing on only when we want to look.

Each cell is 20 × 20 pixels, so cell `(x, y)` is drawn at pixel `(x * 20, y * 20)`
and the 20 × 20 board becomes a 400 × 400 window.

---

## Phase 3 — State

Before each move, the agent does not see the board. It only gets **11 yes/no answers**
from `get_state()`, as a list of 0s and 1s:

| # | Group     | Question                                  |
|---|-----------|-------------------------------------------|
| 0–2  | Danger    | Would I crash if I go straight / right / left? |
| 3–6  | Direction | Am I facing left / right / up / down? (only one is 1) |
| 7–10 | Food      | Is the food to my left / right / up / down? |

Example: `[0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1]` means "no danger around me, I am facing
right, and the food is to the left and below".

**Why not give it the whole board?** 400 cells would make almost every situation
unique, and the agent would need millions of games to learn. With 11 yes/no values
there are only 2¹¹ = 2,048 possible situations, so it quickly recognises "I've been here
before" and **generalises** what it learned.

**Why include the direction?** Actions are relative: if the food is up, the agent must
turn *left* when facing right, but turn *right* when facing left.

**Why 0 and 1?** Any ML model only does maths with its inputs, and keeping them all
on the same scale means no input weighs more just because its numbers are bigger.
The direction uses **one-hot encoding**: four values with exactly one set to 1.

---

## Phase 4 — Agent (Q-learning)

`agent.py` is a **Q-learning** agent. It keeps a "notebook" (the **Q-table**): for each
of the 2,048 possible states, 3 scores (one per action) that estimate how many points
that action will lead to.

On every step the agent:
1. looks up the current state in the Q-table,
2. chooses an action,
3. gets the reward and **corrects the score** of the action it just took.

### Exploration vs. exploitation

At first all scores are 0, so the agent knows nothing. If it always picked the best
score, it would stick with the first thing that worked a little. So with probability
`epsilon` it plays a **random** move instead. `epsilon` starts at 1 (always random) and
shrinks after every game (`× 0.99`), so the agent explores a lot at the beginning and
uses what it has learned more and more.

### The update rule

```python
target = reward + discount * max(scores_of_next_state)
score += learning_rate * (target - score)
```

"What this action was worth = what I got now + part of how good the situation I ended up
in is." This is how the +10 for eating flows **backwards** to the turns that led to the food.

| Hyperparameter  | Value | Meaning |
|-----------------|-------|---------|
| `learning_rate` | 0.1   | How much each new experience changes a score. Too high: one lucky game overwrites everything. Too low: it learns very slowly. |
| `discount`      | 0.9   | How much the future matters. Food 1 step away is worth 9, 2 steps away 8.1... so it prefers short paths. With 0, it never plans ahead. |

### Results

```bash
python3 train.py
```

1,000 training games take **less than a second** (no graphics):

| Agent              | Average score | Best score |
|--------------------|---------------|------------|
| Random             | ~0            | 1          |
| Q-learning         | ~20           | 72         |

### Hyperparameter experiment

The agent is created with two hyperparameters:

```python
def __init__(self, learning_rate=0.1, discount=0.9):
```

To check that these values make sense, `compare.py` trains one agent per value and plots
how fast each one learns:

```bash
python3 compare.py
```

![Hyperparameter comparison](hyperparameters.png)

| Setting | Average score (last 100 games) |
|---------|--------------------------------|
| `discount = 0.0`  | ~14 |
| `discount = 0.5`  | ~18 |
| **`discount = 0.9`**  | **~22** |
| `learning_rate = 0.01` | ~20 |
| **`learning_rate = 0.1`**  | **~24** |
| `learning_rate = 0.5`  | ~14 |

- **Discount:** the more the agent values the future, the better it plays. With 0 it only
  reacts to the food right in front of it and takes much longer to learn.
- **Learning rate:** 0.01 learns steadily but slowly, 0.5 is unstable (one lucky or unlucky
  game changes the scores too much), and 0.1 is the best balance.

Each line is a single training run, so the exact numbers change a bit every time.

---

## Phase 5 — Watching it learn

`train.py` trains the agent for 1,000 games and:

- draws **1 game out of every 100** in the pygame window, so you can watch it go from
  clumsy (game 100) to heading straight for the food (game 1,000). Drawing every game
  would take about 2 hours; this way it takes a couple of minutes.
- prints every **new record** as soon as it happens.
- saves the score of every game as a chart in `scores.png`.

```bash
python3 train.py
```

![Training progress](scores.png)

The light line is the score of each game; the dark line is the average of the last 50.
The average is the number that matters: a high best score can be luck (food that keeps
appearing nearby), while a stable average shows the agent plays well **consistently**.

The agent goes from ~0 apples to an average of ~20 in about 500 games, and then levels off.

---

## Limitations and next steps

The average stops improving at around 20 apples. The reason is the state: the 11 inputs
only look **one cell** around the head. The agent cannot tell that it is closing itself
inside a loop of its own body, so long snakes end up trapped in dead ends.

Possible improvements:
- Give the agent more information about its body (for example, how much free space
  there is in each direction).
- Replace the Q-table with a neural network (**Deep Q-Network, DQN**), which can handle
  larger, richer states.
