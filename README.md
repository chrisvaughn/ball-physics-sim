# Bouncing Ball Simulator

A physics project: simulate a ball bouncing, see it animated, and graph its
height, speed, and energy. Pick a planet, a ball, and a surface (or type in
your own numbers), press **Run**, and compare what happens.

**The physics is yours.** It all lives in one file, [`physics.py`](physics.py).
The rest of the code (the app, the graphs) is there so you can focus on the
equations.

## One-time setup

You need **Python 3.10 or newer**. Check with `python --version` (on a Mac,
use `python3`). If you don't have it, get it from https://www.python.org/downloads/.

Open a terminal in this folder, then:

**Windows (PowerShell)**
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Mac / Linux**
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running it

Each time you open a new terminal, activate the environment first (the
second line above), then:

```
streamlit run app.py
```

Your browser opens the app. Press **Ctrl+C** in the terminal to stop it.

## Using the app

- **Sidebar:** choose a Planet, Ball, and Surface. The number boxes fill in
  automatically, and you can change any of them by hand. Set the drop
  height, a sideways speed (to throw the ball), how long to simulate, and
  the time step.
- **Run** simulates and shows the animation (press ▶ Play) and the graphs.
- **Keep for comparison** keeps the run on the Height and Speed graphs so
  you can change something, run again, and see both lines together.
- **Download CSV** saves every time step as a spreadsheet for your report.
- **Bounces tab** compares how high the ball bounced in the simulation with
  your own prediction from `predicted_bounce_heights()` in `physics.py`.

## Your file: `physics.py`

The app calls `step(state, params, dt)` thousands of times. Each call gets:

- `state`: the ball right now, as `x`, `y` (height of the bottom of the
  ball, metres), `vx`, `vy` (velocity, m/s)
- `params`: the constants from the sidebar (`g`, `mass`, `radius`,
  `restitution`, `drag_coefficient`, `air_density`, `surface_friction`)
- `dt`: the tiny slice of time to move forward (seconds)

It returns the ball's new `state`. The starter version has gravity and a
simple bounce. To change it, **edit, save, and press Run again**. You don't
need to restart the app. If your code has a mistake, the app tells you which
line.

## Experiments to try

1. **Add air drag.** Follow the `TODO` in `physics.py`. Compare a ping-pong
   ball with and without drag, and see how the Energy graph changes.
2. **Time step.** Run the same drop with time steps of 0.0001, 0.001, and
   0.01 s and keep each for comparison. Does the answer change? Why?
3. **Surfaces.** Drop a tennis ball on concrete, wood, grass, and carpet.
4. **Planets.** The same drop on Earth, the Moon, and Mars. How do the
   bounce times compare?
5. **Theory vs. simulation.** Check the Bounces tab. Where does your
   prediction match, and where (and why) does it stop matching once you add drag?

## Tests (optional)

`pytest` runs automatic checks that the simulator works (for example, that
a dropped ball takes √(2h/g) seconds to hit the floor). If you change the
physics on purpose, some tests may fail, which is expected.

## What's in here

| File | What it does |
|------|--------------|
| `physics.py` | **Your physics.** `step()` and `predicted_bounce_heights()` |
| `presets.py` | The planet, ball, and surface numbers. Edit or add your own |
| `simulate.py` | Calls `step()` over and over and records the results |
| `plots.py` | Draws the graphs and the animation |
| `app.py` | The app's screen |
| `docs/` | How this project was designed and planned |
