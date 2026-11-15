# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Streamlit bouncing-ball simulator built for a school physics project. A student who is still learning Python writes the physics in `physics.py`. Everything else is framework that exists so they never have to touch it. Design and plan: `docs/superpowers/specs/` and `docs/superpowers/plans/`.

## Commands

```bash
uv sync                                                       # create .venv from pyproject.toml + uv.lock
uv run streamlit run app.py                                   # run the app
uv run pytest                                                 # all tests
uv run pytest tests/test_simulate.py::test_stops_at_rest -v   # a single test
uv run ruff check . && uv run ruff format .                   # lint + format (config in pyproject.toml)
uv run ty check                                               # type-check
uv add <pkg>   /   uv add --dev <pkg>                         # add a runtime / dev dependency
```

Python and dependencies are managed with uv only (no `requirements.txt`). The Python version is pinned in `.python-version`. pytest settings live in `pyproject.toml`, which sets `pythonpath = ["."]` so tests can import the root modules. The project is an app, not a package (`package = false`).

## Ground rules

- **`physics.py` belongs to the student.** Don't change its physics unless asked. In particular, `bounce` (returns 0, so the ball lands and stops) and the optional-upgrade helpers (`air_drag`, `buoyancy`, `bounce_restitution`) are deliberate no-op placeholders for the student to fill in. Don't implement them. When you do edit it, keep it beginner-readable: plain functions, no numpy, no imports beyond `math` and `dataclasses`, and comments explaining each step. The one class is `Params` (see below); don't add others.
- `presets.py` deliberately has one entry per dict (Earth, Tennis ball, Concrete). Researching more values is part of the student's project, so don't add presets back, and don't write tests that pin the full list.
- `tests/test_physics.py` pins the *starter* physics (gravity, a floor clamp, no bounce, and the upgrades as no-ops). Framework tests that need bouncing pass their own `step_fn` instead of relying on `physics.step`. When the student deliberately changes the physics, some of these tests are expected to fail; the README tells them so.
- Only `app.py` imports Streamlit, and `physics.py` imports nothing from the project.
- The framework files (`app.py`, `simulate.py`, `plots.py`) are fully type-hinted, and `ty` must pass. `physics.py` and `presets.py` are type-hinted too, using only built-in types (`dict`, `float`, `list[float]`, ...) plus `physics.Params`, and no other imports or aliases, so a beginner can read them. `physics.py`'s header explains what the hints mean. Keep new student-facing code to that same simple style. `simulate.StepFn` is deliberately `Callable[..., object]`, because student code is untrusted and `_call_step` validates it.
- `physics.py` keeps `import math  # noqa: F401` on purpose, for the student's upgrades.

## Architecture

Data flows one way: `app.py` → `simulate.py` → `physics.step()` → a pandas DataFrame → `plots.py` → Plotly figures.

### The `physics.py` contract

- `step(state, params, dt) -> dict` returns a new state dict with keys `x, y, vx, vy`, in SI units.
- **`y` is the height of the bottom of the ball**, not its centre. `y = 0` means it is touching the floor.
- `params` is a `physics.Params`, a frozen dataclass defined at the top of `physics.py` (the user chose to keep it in the student's file, so they can see every constant and its units). Fields: `g, mass, radius, restitution, drag_coefficient, air_density, surface_friction`. The student reads them as `params.g`, and may add fields; added fields need defaults because the sidebar doesn't supply them. `simulate.Params` is an alias for it.
- `simulate.make_params` builds a `Params` from the planet, ball and surface preset dicts, looking up `physics.Params` at call time. A missing class or a field without a default becomes a `PhysicsError`. Effective restitution = ball restitution × the surface's `restitution_factor`.
- `app.py` calls `make_params` inside `run()`, after the reload, never in the sidebar, so a Params change in `physics.py` applies to that same run. The sidebar passes raw preset/custom value dicts.
- `predicted_bounce_heights(params, initial_height, count)` is optional. If it exists, the app's Bounces tab plots it against the simulation.

### Picking up the student's edits

On every Run, `app.py` calls `importlib.reload(physics)`. `run_simulation` then looks up `physics.step` at call time, rather than binding it at import, so edits are picked up without restarting the app. Keep that late lookup if you refactor.

### Turning crashes into friendly errors

All problems in student code reach the UI as `simulate.PhysicsError(message, line)`. Streamlit must never show a raw traceback.

- `_call_step` checks the returned state: it must be a dict, have every key, and hold only finite numbers.
- `_physics_crash_line` drops traceback frames whose path equals `simulate.py`'s own `__file__`. It compares the exact path because `tests/test_simulate.py` also ends in `simulate.py`.
- If no frames are left, the call itself failed (wrong signature), so the error has `line=None` and a hint about the correct signature.
- `app.run()` also catches `SyntaxError` from the reload, and clears the previous results before every run.

### Stopping and finding bounces

- A run stops at `duration`, or once the ball has been at rest (`y ≤ 1 mm` and speed < 0.05 m/s) for 50 consecutive steps.
- `find_bounce_peaks` detects a bounce by `vy` flipping from negative to non-negative. It does not check for `y == 0`, so it keeps working however the student handles the floor.

### Performance limits

A run can have 600k rows (dt 0.0001 s for 60 s).

- Every figure goes through `plots.downsample` (at most 2000 points per line).
- The animation is capped at 300 frames. The ball is drawn at its true size: a filled 48-point outline (`plots._ball_outline`, rounded to 0.1 mm) on axes locked to equal scale (`scaleanchor="x"`), so a large ball visibly touches the floor. The floor line uses `xref="paper"` because Plotly may widen the x-range to keep the aspect ratio.
- The CSV is built once in `run()` and stored in session state. Don't call `to_csv` during rendering, because Streamlit reruns the whole script on every widget change.

### Streamlit state

| Session state key | Holds |
|---|---|
| `current` | The latest run: label, df, params (a `Params`), csv, bounce peaks |
| `kept` | A list of `(label, df)` used for the comparison overlays |
| `run_count` | The counter for run numbers |
| `custom` | The "Custom values" toggle |

- Labels start with `Run N:`, and kept runs are de-duplicated by label. That number is what keeps two runs with identical sidebar values (for example, a `physics.py` edit between runs) as separate lines.
- By default the sidebar shows only the preset dropdowns, each with a one-line summary. The `custom` toggle reveals editable number inputs for every value.
- Those inputs use the widget key `f"{key}_{preset_name}_{field}"`, so switching a preset refills its boxes. They also set `persist_state="page"`, so edits survive the toggle being switched off. "Reset to presets" pops those keys.
- While the toggle is off, the run uses the preset values exactly. Any group whose values differ from its preset gets " (custom)" added to its name, and that tag flows into the run label and the CSV filename.
- Use `width="stretch"`, never `use_container_width`. `tests/test_app.py` enforces this.

## Tests

- UI tests use `streamlit.testing.v1.AppTest.from_file("../app.py")`. The path is relative to the test file.
- `app.py` guards `main()` with `if __name__ == "__main__"` so that tests can import `run_label`. Streamlit runs scripts as `__main__`, so the guard doesn't stop the app.
- To simulate broken student code, tests monkeypatch `importlib.reload` to a no-op and replace `physics.step` (or `physics.Params`). Tests build params with `physics.Params(...)` or `dataclasses.replace`, never dict indexing.
