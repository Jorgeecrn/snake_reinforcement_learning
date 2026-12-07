# Snake Reinforcement Learning 🐍

An agent that learns to play Snake from scratch using **Reinforcement Learning**.
Nobody tells it the rules or the strategy: it only gets a reward when it eats (+10)
or dies (-10), and it learns by trial and error.

<p align="center">
  <img src="snake.gif" alt="The trained DQN agent playing Snake" width="400">
</p>
<p align="center"><i>The trained DQN agent (no random moves), best of 10 games: 90 apples.</i></p>

## Roadmap

- [x] **Phase 1 — Environment:** the game rules, with no graphics
- [x] **Phase 2 — Visualization:** draw the game with `pygame`
- [x] **Phase 3 — State:** the 11 values the agent "sees" before each move
- [x] **Phase 4 — Agent:** the model that learns from the rewards
- [x] **Phase 5 — Training:** watch it improve and plot the score per game
- [x] **Phase 6 — Saving the model:** keep what it learned between runs
- [x] **Phase 7 — Breaking the 20-apple ceiling:** a smarter state that avoids traps
- [x] **Phase 8 — Deep Q-Network (DQN):** replace the Q-table with a neural network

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

The light line is the score of each game; the dark line is the average of the last 50.
The average is the number that matters: a high best score can be luck (food that keeps
appearing nearby), while a stable average shows the agent plays well **consistently**.

The agent goes from ~0 apples to an average of ~20 in about 500 games, and then levels off.
You can see both charts (before and after improving the state) in Phase 7.

---

## Phase 6 — Saving the model

Without saving, the agent forgot everything every time `train.py` finished. Now
`agent.py` has `save()` and `load()`, which store **two things** in `model.pkl`:

- the **Q-table** (everything it has learned), and
- **epsilon**: if it went back to 1.0, the agent would play randomly again for the
  first ~100 games and waste what it knows.

`train.py` loads the model at the start and saves it at the end, so each run continues
where the last one stopped. Delete `model.pkl` to start from zero.

---

## Phase 7 — Breaking the 20-apple ceiling

### The problem

With the original 11 inputs, the average score got **stuck at around 20 apples**, no matter
how many games the agent played. The inputs only look **one cell** around the head, so the
agent cannot tell when it is entering a "pocket" surrounded by its own body. Long snakes
kept trapping themselves in dead ends.

### The fix: 3 new inputs

Before each move, the agent now also asks:

> *"If I go straight / right / left, will there be enough room for my whole body?"*

`free_space()` counts every free cell the snake could reach from that cell (a **flood fill**:
like pouring water and seeing how far it spreads). If there are fewer free cells than the
length of the snake, that direction is a trap. The state grows from 11 to **14 values**.

A simpler idea would be a hand-written rule ("never move next to your body"), but that would
forbid many good moves. In RL we give the agent **information**, not rules, and let it learn
what to do with it.

### Results

| State                     | Average score | Best score | Time for 1,000 games |
|---------------------------|---------------|------------|----------------------|
| 11 inputs                 | ~20           | 72         | < 1 second           |
| 14 inputs (with traps), 1,000 games | ~30 | 74 | ~3–4 minutes |
| **14 inputs (with traps), ~15,000 games** | **~42** | **108** | a few hours |

**Before: 11 inputs.** This agent had already been trained (its model was loaded), so it
starts at ~20 apples, and 1,000 more games do not improve it at all. That flat line is
the ceiling:

![Training with 11 inputs: stuck at ~20](scores_11_inputs.png)

**After: 14 inputs**, trained from zero:

![Training with 14 inputs](scores_14_inputs_from_zero.png)

The 20-apple barrier is broken: **+50% average score**, and unlike before, the average is
still going up at game 1,000, so more training (the model is saved) should improve it further. The trade-off is speed: counting
free cells on every step makes training much slower. More information gives better results,
but costs more computation.

### Training longer

Because the model is saved, `train.py` can be run again and again, and each run continues
from the last one. After **~15,000 games** the average reached **~42 apples** (best: 108),
more than double the original 11-input agent. The last 5,000 games are completely flat,
so this is the real ceiling of this state: more training will not help anymore.

![Training with 14 inputs, after ~15,000 games](scores_14_inputs_trained.png)

Note: a model saved with 11 inputs cannot be reused with 14, because the states no longer
match. Delete `model.pkl` before training with the new state.

---

## Phase 8 — Deep Q-Network (DQN)

`dqn_agent.py` keeps the same idea as Q-learning (same state, same actions, same update
rule, same epsilon), but replaces the **Q-table** with a **neural network** built with
PyTorch that *calculates* the 3 scores from the 14 inputs:

```
14 inputs  →  256 neurons (ReLU)  →  3 scores (straight, right, left)
```

### What changes

| | Q-learning | DQN |
|---|---|---|
| Where the knowledge lives | A table: one row per state | The weights of a neural network |
| A state it has never seen | Scores `[0, 0, 0]`: no idea | Similar to the states it knows: it **generalises** |
| How it learns | Corrects one cell of the table | Adjusts all the weights with **backpropagation** |
| What it learns from | The last step only | A random batch of 64 past steps (**replay memory**) |
| Saved model | `model.pkl` | `model.pth` |

**Replay memory:** the agent stores its last 100,000 experiences
`(state, action, reward, next_state, done)` and, on every step, trains on 64 of them picked
at random. Learning only from consecutive steps of the same game would make it forget what
it learned before. When the memory is full, the oldest experiences (from when it played
randomly) are dropped.

```bash
python3 train_dqn.py
```

### Results

| Agent (14 inputs) | Average score | Games needed to reach ~40 |
|-------------------|---------------|---------------------------|
| Q-learning        | ~42           | ~15,000                   |
| **DQN**           | **~40**       | **~500**                  |

Both agents end up at about the same level, because the limit is the information in the
state, not the model. To confirm it, the DQN was trained for **10,000 more games**: the
average stayed at ~40. A better model cannot use information it does not have. The difference is **how fast** they get there: the DQN reaches ~40 apples
in about **500 games**, while the Q-table needed thousands. Thanks to generalisation, every game
teaches the network something about *similar* situations too, not just the exact ones it lived.

**First 1,000 games, both from zero:** Q-learning (left) vs. DQN (right).

<p>
  <img src="scores_14_inputs_from_zero.png" alt="Q-learning, first 1,000 games" width="49%">
  <img src="scores_dqn_1000.png" alt="DQN, first 1,000 games" width="49%">
</p>

### Recording a GIF

`record_gif.py` plays 10 games with the trained DQN and no random moves (`epsilon = 0`),
picks the best one, and replays it to save `snake.gif`. To replay *exactly* the same game it
uses a **random seed**: with the same seed the food appears in the same places, and with no
random moves the agent makes the same decisions, so the game is reproducible.

```bash
python3 record_gif.py
```

---

## Next steps

- Give the network a richer state (for example, the whole board), where a neural network can
  handle far more inputs than a table ever could.
