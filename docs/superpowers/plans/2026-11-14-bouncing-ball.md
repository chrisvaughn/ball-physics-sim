# Bouncing Ball Simulator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A local Streamlit app that runs a student-written bouncing-ball physics model and shows an animation, graphs, run comparisons, and CSV export.

**Architecture:** `physics.py` (the student's file) holds `step()`. `simulate.py` loops over it and returns a pandas DataFrame. `plots.py` turns DataFrames into Plotly figures. `app.py` is the Streamlit UI and the only file that imports Streamlit. `presets.py` holds the constants as plain dicts.

**Tech Stack:** Python 3.10+, Streamlit, Plotly, pandas, pytest (with Streamlit's `streamlit.testing.v1.AppTest` for the UI smoke test).

**Spec:** `docs/superpowers/specs/2026-11-14-bouncing-ball-design.md`

## Global Constraints

- SI units everywhere (m, s, kg, m/s). Labels in the UI and graphs show units.
- `physics.py` must stay beginner-readable: no classes, no numpy, no imports beyond `math`, a comment on every line of logic.
- Files sit at the repo root: `physics.py`, `presets.py`, `simulate.py`, `plots.py`, `app.py`, `requirements.txt`, `README.md`, `tests/`.
- Only `app.py` imports `streamlit`. `physics.py` imports nothing from the project.
- Defaults: time step 0.001 s, duration 10 s.
- Preset values are approximate; `presets.py` says so in a comment at the top.

## Decisions made while planning (deviations/clarifications of spec)

- **`y` is the height of the bottom of the ball** above the floor (y = 0 means touching). Drop height = initial `y`. `radius` only matters for air drag. This is simpler for a beginner than centre-of-ball height.
- The "Gravity" preset becomes **"Planet"** (Earth, Moon, Mars) because it carries air density as well as `g`.
- The surface preset contributes `restitution_factor` and `surface_friction`. Effective `restitution = ball restitution × surface factor`, computed in `simulate.make_params`.
- "Theory vs. simulation" is shown as its own small chart (bounce number → peak height, predicted vs. simulated) rather than markers on the time graph, because the predictions have no times.

## Review Focus

1. **Student's `step()` raises, returns the wrong shape, or produces NaN/inf** → the app shows a plain-language message with the line number in `physics.py`; it never shows a raw Streamlit traceback. (Task 2 tests.)
2. **Tiny time step or long duration** (e.g. dt 0.0001 s, 60 s = 600k steps) → completes, and graphs/animation stay responsive because plots are downsampled (≤ 2000 points per line, ≤ 300 animation frames). The CSV keeps full data. (Task 3 tests.)
3. **Ball starts on the floor or gravity is 0** (custom input) → no division by zero; runs to the duration or stops at rest. (Task 2 tests.)
4. **Restitution > 1** (custom input) → allowed, but the app shows a warning that energy will grow; the run still stops at the duration. (Task 4 test.)
5. **Two kept runs with the same presets but different custom values** → labels differ because each label includes the key values (g, e, drop height, dt). (Task 4 test.)

---

### Task 1: Presets, starter physics, project setup

**Files:**
- Create: `requirements.txt`, `presets.py`, `physics.py`, `tests/test_physics.py`, `tests/test_presets.py`, `.gitignore`

**Interfaces:**
- Produces:
  - `presets.PLANETS: dict[str, dict]` — keys `"Earth"`, `"Moon"`, `"Mars"`; each `{"g": float, "air_density": float}`. Values: Earth 9.81 / 1.225, Moon 1.62 / 0.0, Mars 3.71 / 0.020.
  - `presets.BALLS: dict[str, dict]` — keys `"Tennis ball"`, `"Basketball"`, `"Super ball"`, `"Ping-pong ball"`; each `{"mass", "radius", "restitution", "drag_coefficient"}`. Values (kg, m, –, –): tennis 0.058, 0.0335, 0.75, 0.55; basketball 0.62, 0.12, 0.83, 0.50; super ball 0.020, 0.025, 0.90, 0.47; ping-pong 0.0027, 0.020, 0.89, 0.50.
  - `presets.SURFACES: dict[str, dict]` — keys `"Concrete"`, `"Wood"`, `"Grass"`, `"Carpet"`; each `{"restitution_factor", "surface_friction"}`. Values: concrete 1.00, 0.10; wood 0.95, 0.15; grass 0.60, 0.40; carpet 0.70, 0.30.
  - `physics.step(state: dict, params: dict, dt: float) -> dict` — state keys `x, y, vx, vy`; params keys `g, mass, radius, restitution, drag_coefficient, air_density, surface_friction`. Returns a **new** dict.
  - `physics.predicted_bounce_heights(params: dict, initial_height: float, count: int) -> list[float]` — peak height after bounces 1..count.

- [ ] **Step 1: `requirements.txt`** with `streamlit>=1.35`, `plotly>=5.20`, `pandas>=2.0`, `pytest>=8`. `.gitignore` with `.venv/`, `__pycache__/`, `.pytest_cache/`. Create a venv and install: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.

- [ ] **Step 2: Write failing tests**

```python
# tests/test_presets.py
from presets import PLANETS, BALLS, SURFACES
def test_preset_keys():
    assert set(PLANETS) == {"Earth", "Moon", "Mars"}
    assert all(set(b) == {"mass", "radius", "restitution", "drag_coefficient"} for b in BALLS.values())
    assert all(set(s) == {"restitution_factor", "surface_friction"} for s in SURFACES.values())
    assert PLANETS["Earth"]["g"] == 9.81

# tests/test_physics.py  (P = params dict with g=9.81, restitution=0.8, surface_friction=0.1, others from tennis/Earth)
def test_free_fall_one_step():       # from y=10 at rest, dt=0.001: vy == -9.81*0.001 (approx), y < 10, x unchanged
def test_step_returns_new_dict():    # input state not mutated
def test_bounce_reverses_and_scales_vy():  # state y=0.0001, vy=-5 → after step y >= 0, vy ≈ +5*0.8 (within 1%), vx scaled by (1 - 0.1)
def test_drop_time_matches_theory(): # loop step from y=1, dt=0.0001 until first y<=0 contact; time ≈ sqrt(2*1/9.81) within 1%
def test_predicted_heights():        # predicted_bounce_heights(P, 1.0, 3) == approx [0.64, 0.4096, 0.262144]
```

- [ ] **Step 3: Run** `.venv/bin/pytest -q` → FAIL (modules missing).

- [ ] **Step 4: Implement `presets.py` and `physics.py`.** Starter `step` is semi-implicit Euler with gravity only (no drag — that's the student's first extension; leave a commented `# TODO (your turn): air drag` block explaining the drag formula `F = ½ ρ C_d A v²` in words). Bounce rule: if new `y < 0` and `vy < 0` → `y = 0`, `vy = -restitution * vy`, `vx *= (1 - surface_friction)`. `predicted_bounce_heights` returns `initial_height * restitution**(2*n)` for n = 1..count. Header comment explains what the file is, what each param means with units, and "this is your file".

- [ ] **Step 5: Run** `.venv/bin/pytest -q` → PASS.

- [ ] **Step 6: Commit** `feat: presets and starter physics model`

---

### Task 2: Simulation loop and error handling

**Files:**
- Create: `simulate.py`, `tests/test_simulate.py`

**Interfaces:**
- Consumes: `physics.step`, `presets` dict shapes.
- Produces:
  - `make_params(planet: dict, ball: dict, surface: dict) -> dict` — merges into the `physics.step` params dict; `restitution = ball["restitution"] * surface["restitution_factor"]`.
  - `run_simulation(params: dict, drop_height: float, horizontal_speed: float, dt: float = 0.001, duration: float = 10.0, step_fn=None) -> pandas.DataFrame` — `step_fn` defaults to `physics.step` (looked up at call time so edits are picked up after reload). Columns: `t, x, y, vx, vy, speed, kinetic_energy, potential_energy, total_energy`. First row is the initial state at t=0. Stops at `duration` or when at rest (`y <= 0.001` and `speed < 0.05` for 50 consecutive steps).
  - `class PhysicsError(Exception)` with attributes `message: str`, `line: int | None`.
  - `find_bounce_peaks(df: DataFrame) -> list[float]` — peak `y` between consecutive floor contacts (rows where `y <= 1e-9`), excluding the initial drop; ignores peaks below 1 mm.

- [ ] **Step 1: Write failing tests**

```python
def test_make_params_combines_restitution():  # tennis 0.75 × grass 0.60 == 0.45; g from planet
def test_run_columns_and_first_row():         # columns exactly as listed; row 0 t=0, y=drop_height
def test_energy_conserved_in_flight():        # Earth, drop 2 m, dt 0.0001, duration 0.5 (before contact): total_energy varies < 0.5%
def test_stops_at_rest():                     # restitution 0.5, drop 1 m, duration 60 → df.t.iloc[-1] < 60
def test_starts_on_floor_and_zero_gravity():  # drop 0 with g=0 and drop 0 with g=9.81 both return without error
def test_step_exception_becomes_physics_error():  # step_fn raising ZeroDivisionError → PhysicsError, .line is int, message mentions "ZeroDivisionError"
def test_bad_return_becomes_physics_error():  # step_fn returning {"x": 0} → PhysicsError mentioning missing "vy"
def test_nan_becomes_physics_error():         # step_fn returning y=float("nan") → PhysicsError mentioning "not a number"
def test_bounce_peaks_match_prediction():     # Earth, restitution 0.8, drop 1 m, dt 0.0001: first 3 peaks within 2% of [0.64, 0.4096, 0.262144]
```

- [ ] **Step 2: Run** `.venv/bin/pytest tests/test_simulate.py -q` → FAIL.

- [ ] **Step 3: Implement `simulate.py`.** Wrap each `step_fn` call in try/except; for the line number, walk the traceback (`traceback.extract_tb`) for the last frame whose filename ends in `physics.py`, else the last frame. Messages in plain words, e.g. `"Your step() function crashed on line 42 of physics.py: ZeroDivisionError: division by zero"`. Validate each returned state: is a dict, has `x, y, vx, vy`, all finite (`math.isfinite`). Build the DataFrame from lists at the end (not row-by-row appends).

- [ ] **Step 4: Run** `.venv/bin/pytest -q` → PASS.

- [ ] **Step 5: Commit** `feat: simulation loop with friendly physics errors`

---

### Task 3: Plotly figures

**Files:**
- Create: `plots.py`, `tests/test_plots.py`

**Interfaces:**
- Consumes: DataFrame columns from Task 2.
- Produces (all return `plotly.graph_objects.Figure`):
  - `downsample(df: DataFrame, max_points: int = 2000) -> DataFrame` — evenly spaced rows, always keeps first and last.
  - `height_figure(runs: list[tuple[str, DataFrame]])` — one line per run, y-axis "Height (m)", x "Time (s)".
  - `speed_figure(runs: list[tuple[str, DataFrame]])` — same, "Speed (m/s)".
  - `energy_figure(df: DataFrame)` — three lines: Kinetic, Potential, Total, "Energy (J)".
  - `bounce_figure(simulated: list[float], predicted: list[float] | None)` — markers by bounce number; predicted series omitted when `None`.
  - `animation_figure(df: DataFrame, radius: float)` — ball drawn as a circle marker, floor line at y=0, play/pause buttons + slider, ≤ 300 frames sampled from `df` at real-time spacing; axis ranges fixed to the run's full x/y extent (with a margin) so the view doesn't jump.

- [ ] **Step 1: Write failing tests**

```python
def test_downsample_caps_and_keeps_ends():   # 600_001-row df → ≤ 2000 rows, first/last t preserved
def test_height_figure_one_trace_per_run():  # 2 runs → 2 traces with names == labels; each trace ≤ 2000 points
def test_energy_figure_three_traces():       # names == ["Kinetic", "Potential", "Total"]
def test_bounce_figure_without_prediction(): # predicted=None → 1 trace; with list → 2 traces
def test_animation_frame_cap():              # df of 60 s at dt 0.0001 → len(fig.frames) <= 300 and > 0
```

- [ ] **Step 2: Run** `.venv/bin/pytest tests/test_plots.py -q` → FAIL.

- [ ] **Step 3: Implement `plots.py`.** Every figure that takes a DataFrame calls `downsample` first.

- [ ] **Step 4: Run** `.venv/bin/pytest -q` → PASS.

- [ ] **Step 5: Commit** `feat: plotly figures for height, speed, energy, bounces, animation`

---

### Task 4: Streamlit app

**Files:**
- Create: `app.py`, `tests/test_app.py`

**Interfaces:**
- Consumes: everything above. Reads `physics.predicted_bounce_heights` via `getattr(physics, "predicted_bounce_heights", None)` and calls `importlib.reload(physics)` on each Run so the student's edits apply without restarting.
- Produces: `run_label(params: dict, drop_height: float, dt: float, names: tuple[str, str, str]) -> str` (module-level, pure) e.g. `"Tennis ball / Grass / Earth — g=9.81, e=0.45, h=2.0 m, dt=0.001"`.

Layout:
- Sidebar: Planet, Ball, Surface selectboxes. Under each, `number_input`s prefilled from the preset and editable (changing the selectbox resets them to the preset; use widget keys derived from the preset name). Then "Start": drop height (m, default 2.0, min 0), horizontal speed (m/s, default 0), duration (s, default 10, 0.1–60), time step (s, default 0.001, 0.0001–0.05, format `%.4f`).
- If effective restitution > 1: `st.warning("Restitution above 1 means the ball gains energy on every bounce — that can't happen with a real ball.")`.
- **Run** button → results stored in `st.session_state["current"]` as `(label, df, params)`. `PhysicsError` → `st.error(err.message)` and no results.
- Main area, when there are results: animation, then tabs "Height", "Speed", "Energy", "Bounces (theory vs. simulation)". Height/Speed show the current run plus the kept runs.
- Buttons: **Keep for comparison** (appends current to `st.session_state["kept"]`, skipping duplicates by label), **Clear comparisons**, `st.download_button` "Download CSV" (full-resolution `df.to_csv(index=False)`, filename `bounce_<ball>_<surface>_<planet>.csv`, spaces → underscores).

- [ ] **Step 1: Write failing tests**

```python
def test_run_label_differs_on_custom_values():  # same names, e 0.45 vs 0.5 → different labels
def test_app_runs_and_shows_results():          # AppTest.from_file("app.py").run(); click "Run"; no exceptions; tabs present
def test_app_shows_error_for_broken_physics(monkeypatch):  # monkeypatch physics.step to raise; after Run, at.error has 1 element containing "line"
def test_restitution_warning():                 # set restitution input to 1.2 → at.warning non-empty
```

(For the broken-physics test, `app.py` should resolve `physics.step` after the reload; monkeypatch `importlib.reload` to a no-op in that test so the patch survives.)

- [ ] **Step 2: Run** `.venv/bin/pytest tests/test_app.py -q` → FAIL.

- [ ] **Step 3: Implement `app.py`.**

- [ ] **Step 4: Run** `.venv/bin/pytest -q` → PASS. Then launch `.venv/bin/streamlit run app.py --server.headless true`, open it with Playwright, click Run, and take a screenshot to confirm the animation and graphs render.

- [ ] **Step 5: Commit** `feat: streamlit app with presets, comparisons, CSV export`

---

### Task 5: README for the student

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Write the README**, aimed at a beginner: what the project is; one-time setup on Windows and macOS (install Python 3.10+, `python -m venv .venv`, activate, `pip install -r requirements.txt`); running (`streamlit run app.py`); "Your file: physics.py" (what `step()` gets and returns, the units, how to test a change: save, press Run); suggested experiments (change the time step and compare, add air drag, compare surfaces, Moon vs. Earth, check the Bounces tab against theory); how to run tests (`pytest`).

- [ ] **Step 2: Verify** each command in the README by running it in a fresh venv here.

- [ ] **Step 3: Commit** `docs: README for getting started`
