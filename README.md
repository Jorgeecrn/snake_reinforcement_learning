# Snake Reinforcement Learning 🐍

An agent that learns to play Snake from scratch using **Reinforcement Learning**.
Nobody tells it the rules or the strategy: it only gets a reward when it eats (+10)
or dies (-10), and it learns by trial and error.

## Roadmap

- [x] **Phase 1 — Environment:** the game rules, with no graphics
- [ ] **Phase 2 — Visualization:** draw the game with `pygame`
- [ ] **Phase 3 — State:** the 11 values the agent "sees" before each move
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
