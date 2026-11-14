# Bouncing Ball Simulator — Design

## Why
A school physics project for my son: apply real physics equations to a real-world scenario (a bouncing ball), make observations, and write a report and a presentation. He is still learning Python. **He writes the physics.** The framework around it (UI, animation, graphs, presets) is built for him so he only works in one small, readable file.

**Success:** he can change the physics, press Run, and get graphs he can reason about and put in the report, plus an animation that shows the result in the presentation.

## Goals
- One beginner-friendly file (`physics.py`) holds all the physics. Nothing else needs to be touched to change the model.
- A UI to pick preset constants or type custom values, then run the simulation.
- Graphs of height, speed, and energy over time, accurate enough to discuss.
- Runs can be overlaid to compare (e.g. tennis ball on grass vs. on concrete).
- Data can be downloaded as CSV for the report.
- Animation played back after the run to show what it looks like.

## Non-goals
- Real-time or game-quality animation.
- 3D, spin, multiple balls, or ball-to-ball collisions.
- Hosting it online. It runs on a home computer.

## Anti-goals (failure even if it "works")
- The physics is buried in framework code, or he has to understand Streamlit to change it.
- The app hides how the numbers are computed (no black-box physics libraries).

## Approaches considered
1. **Streamlit + Plotly (chosen).** A local web page written entirely in Python. Easy inputs, interactive graphs, run overlays, and CSV download. Animation plays back after the run. Best fit for a report and presentation.
2. **Pygame.** Smooth live animation, but clunky inputs, no built-in graphs, and more code for a beginner.
3. **Matplotlib widgets.** No extra installs, but fiddly controls and a cramped layout.

Chosen because accuracy of the model and graphs for the report are the point; the animation is just illustration.

## Design

### Files
```
ball-physics-sim/
  physics.py     # HIS FILE: state, step(), optional predictions
  presets.py     # preset constants as plain dictionaries (easy to edit)
  simulate.py    # loop: calls step() repeatedly, records results
  app.py         # Streamlit UI, graphs, animation, CSV
  requirements.txt  # streamlit, plotly, pandas
  README.md      # how to install and run, written for him
```

### The physics contract (`physics.py`)
- The ball's state is a plain dictionary: `x, y, vx, vy` in SI units (m, m/s).
- `step(state, params, dt)` returns the new state after a small time slice `dt`.
- `params` holds every constant: `g`, `mass`, `radius`, `restitution` (bounciness), `drag_coefficient`, `air_density`, `surface_friction`.
- *(Optional)* `predicted_bounce_heights(params, initial_height)` returns a list of heights from his own equations. If it exists, the app draws them as markers on the height graph, so "theory vs. simulation" shows up in one picture.
- **My call:** it ships with a simple working starter (gravity + floor bounce using restitution), heavily commented and marked as his to improve, so the app runs on day one. He replaces or extends it (air drag, friction, energy loss).

### Presets (`presets.py`)
- Gravity: Earth 9.81, Moon 1.62, Mars 3.71 m/s².
- Ball: tennis, basketball, super ball, ping-pong (mass, radius, restitution, drag coefficient).
- Surface: concrete, wood, grass, carpet (multiplies the restitution, plus friction).
- Values are approximate textbook figures with a comment saying so. He can edit or add to them.

### UI (`app.py`)
- Sidebar: dropdowns for gravity, ball, and surface. Each fills the number boxes below it, and any box can be overwritten by hand ("Custom").
- Start conditions: drop height, horizontal speed, duration, time step.
- **Run** button → animation (Plotly playback with a play/pause slider) plus three graphs: height vs. time, speed vs. time, energy (kinetic, potential, total) vs. time.
- **Keep for comparison** adds the run to an overlay list, labeled with its settings. **Clear** empties it.
- **Download CSV** button for the current run.
- If his `step()` raises an error, the app shows the message and the line number in plain words instead of crashing.

### Defaults (my calls)
- 2D (x and y), so he can drop the ball straight down or throw it sideways.
- Fixed time step, default 0.001 s, adjustable (changing it is itself a good accuracy observation).
- The run stops at the chosen duration (default 10 s) or when the ball comes to rest.

## Left to the builder
- Exact Plotly/Streamlit layout and styling.
- How many animation frames to sample from the recorded data so playback stays smooth.

## Delivery
- Code lives in the GitHub repo `chrisvaughn/ball-physics-sim`; files sit at the repo root (no `bouncing-ball/` subfolder).
