# Bouncing Ball Simulator

A physics project: simulate a ball bouncing, see it animated, and graph its
height, speed, and energy. Pick a planet, a ball, and a surface (or type in
your own numbers), press **Run**, and compare what happens.

**The physics is yours.** It all lives in one file, [`physics.py`](physics.py).
The rest of the code (the app, the graphs) is there so you can focus on the
equations.

## One-time setup

This project uses **uv**, which installs the right version of Python and
everything else for you. Install uv once:

**Windows (PowerShell)**
```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Mac / Linux**
```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then close and reopen your terminal so it can find `uv`.

## Running it

Open a terminal in this folder and run:

```
uv run streamlit run app.py
```

The first time, uv downloads Python and the libraries (this takes a minute).
Your browser opens the app. Press **Ctrl+C** in the terminal to stop it.

## Using the app

- **Sidebar:** choose a Planet, Ball, and Surface. Under each one you'll see
  its numbers. To change any of them by hand, switch on **Custom values**.
  The boxes start at the preset's numbers, and runs that use your own numbers
  are marked "(custom)". Then set the drop height and a sideways speed (to
  throw the ball). How long to simulate and the time step are under
  **Simulation settings**.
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
- `params`: the constants from the sidebar, read with a dot: `params.g`,
  `params.mass`, `params.radius`, `params.restitution`,
  `params.drag_coefficient`, `params.air_density`, `params.surface_friction`.
  They're listed, with units, in the `Params` box near the top of
  `physics.py`. To add your own constant, add a line there with a default
  value (like `wind_speed: float = 0.0`)
- `dt`: the tiny slice of time to move forward (seconds)

It returns the ball's new `state`. The starter version has gravity and a
floor, but no bounce: the ball drops and stops. Your first job is to fill in
`bounce()` so it bounces. To change it, **edit, save, and press Run again**. You don't
need to restart the app. If your code has a mistake, the app tells you which
line.

## Experiments to try

1. **Research your presets.** `presets.py` starts with one planet, one ball,
   and one surface. Look up real values for more (and note your sources), then
   add them. Better still, measure a ball's restitution yourself: drop it and
   film the bounce.
2. **Upgrade the physics.** `physics.py` has three optional upgrades that do
   nothing until you fill them in: `air_drag()` (with a wind bonus),
   `buoyancy()`, and `bounce_restitution()` (bounciness that depends on how
   hard the ball hits). Do one at a time, and keep a run from before and after
   for comparison. Which ones make a real difference, and for which balls?
3. **Time step.** Run the same drop with time steps of 0.0001, 0.001, and
   0.01 s and keep each for comparison. Does the answer change? Why?
4. **Surfaces.** Once you've added some, drop the same ball on each surface.
5. **Planets.** Add the Moon and Mars, then compare the same drop on each.
   How do the bounce times compare?
6. **Theory vs. simulation.** Check the Bounces tab. Where does your
   prediction match, and where (and why) does it stop matching once you add drag?

## Tests (optional)

`uv run pytest` runs automatic checks that the simulator works (for example, that
a dropped ball takes √(2h/g) seconds to hit the floor). If you change the
physics on purpose, some tests may fail, which is expected.

## What's in here

| File | What it does |
|------|--------------|
| `physics.py` | **Your physics.** `step()` and `predicted_bounce_heights()` |
| `presets.py` | The planet, ball, and surface numbers. Starts with one of each: research and add your own |
| `simulate.py` | Calls `step()` over and over and records the results |
| `plots.py` | Draws the graphs and the animation |
| `app.py` | The app's screen |
| `docs/` | How this project was designed and planned |


## Test and Hypothesis

I am testing how much of a difference in accuracy my simulation of a ball bouncing that includes air drag and buoyancy is to a simulation? that only includes bouncing compared to a real ball bouncing. My hypothesis is that on the third bounce, there will be a slight but measurable increase in accuracy when air drag and buoyancy is included.