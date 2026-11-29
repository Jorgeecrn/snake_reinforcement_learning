# Snake Reinforcement Learning 🐍

An agent that learns to play Snake from scratch using **Reinforcement Learning**.
Nobody tells it the rules or the strategy: it only gets a reward when it eats (+10)
or dies (-10), and it learns by trial and error.

## Roadmap

- [x] **Phase 1 — Environment:** the game rules, with no graphics
- [x] **Phase 2 — Visualization:** draw the game with `pygame`
- [x] **Phase 3 — State:** the 11 values the agent "sees" before each move
- [ ] **Phase 4 — Agent:** the model that learns from the rewards
- [ ] **Phase 5 — Training:** watch it improve and plot the score per game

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
