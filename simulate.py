"""
Runs the simulation: calls physics.step() over and over and records every step.

You don't need to edit this file -- the physics lives in physics.py.
"""

import math
import traceback
from collections.abc import Callable

import pandas as pd

import physics

# The ball's state (x, y, vx, vy) is a plain dict of numbers. The constants are physics.Params,
# a frozen dataclass the student can see (and extend) in their own file.
State = dict[str, float]
Params = physics.Params
# step() is student code: it may take the wrong arguments or return anything, so _call_step checks it.
StepFn = Callable[..., object]

STATE_KEYS = ("x", "y", "vx", "vy")
COLUMNS = ["t", "x", "y", "vx", "vy", "speed", "kinetic_energy", "potential_energy", "total_energy"]

# The ball counts as "at rest" when it sits this close to the floor, this slowly,
# for this many steps in a row.
REST_HEIGHT = 0.001  # m
REST_SPEED = 0.05  # m/s
REST_STEPS = 50


class PhysicsError(Exception):
    """A problem in the student's physics code, explained in plain words."""

    def __init__(self, message: str, line: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.line = line


def make_params(planet: dict[str, float], ball: dict[str, float], surface: dict[str, float]) -> Params:
    """Combine the planet, ball, and surface constants into the Params for physics.step()."""
    params_class = getattr(physics, "Params", None)  # looked up now, so a reloaded physics module is used
    if not isinstance(params_class, type):
        raise PhysicsError("physics.py needs the Params class (the box of constants near the top of the file).")
    try:
        return params_class(
            g=planet["g"],
            air_density=planet["air_density"],
            mass=ball["mass"],
            radius=ball["radius"],
            drag_coefficient=ball["drag_coefficient"],
            restitution=ball["restitution"] * surface["restitution_factor"],
            surface_friction=surface["surface_friction"],
        )
    except TypeError as exc:
        raise PhysicsError(
            f"The Params class in physics.py doesn't match what the app gives it: {exc}. "
            "Any constant you add to Params needs a default value, like  wind_speed: float = 0.0"
        ) from exc


SIGNATURE_HINT = "It must be defined as:  def step(state, params, dt):"


def _physics_crash_line(exc: BaseException) -> int | None:
    """Line number in physics.py where the crash happened, or None if it didn't happen inside physics.py."""
    frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename != __file__]
    if not frames:
        return None  # the call itself failed, e.g. step() has the wrong arguments
    in_physics = [f for f in frames if f.filename.endswith("physics.py")]
    return (in_physics or frames)[-1].lineno


def _call_step(step_fn: StepFn, state: State, params: Params, dt: float, t: float) -> State:
    try:
        new = step_fn(dict(state), params, dt)
    except Exception as exc:  # noqa: BLE001 -- any crash in student code becomes a friendly message
        line = _physics_crash_line(exc)
        if line is None:
            raise PhysicsError(f"step() could not be called: {type(exc).__name__}: {exc}. {SIGNATURE_HINT}") from exc
        raise PhysicsError(
            f"Your step() function crashed on line {line} of physics.py "
            f"(at t = {t:.4f} s): {type(exc).__name__}: {exc}",
            line,
        ) from exc

    if not isinstance(new, dict):
        raise PhysicsError(
            f"step() must return a dictionary with x, y, vx, vy, but it returned {type(new).__name__} "
            "(did you forget the return line?)."
        )
    missing = [k for k in STATE_KEYS if k not in new]
    if missing:
        raise PhysicsError(f"step() returned a dictionary that is missing: {', '.join(missing)}.")
    for k in STATE_KEYS:
        value = new[k]
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise PhysicsError(
                f"step() returned {k} = {value!r} at t = {t:.4f} s, which is not a number the "
                "simulation can use (it may be infinite or NaN -- check for dividing by zero)."
            )
    return {k: float(new[k]) for k in STATE_KEYS}


def run_simulation(
    params: Params,
    drop_height: float,
    horizontal_speed: float,
    dt: float = 0.001,
    duration: float = 10.0,
    step_fn: StepFn | None = None,
) -> pd.DataFrame:
    """
    Run the simulation and return a table (pandas DataFrame) with one row per time step.

    Stops at `duration` seconds, or earlier if the ball comes to rest.
    """
    if step_fn is None:
        step_fn = getattr(physics, "step", None)  # looked up now, so a reloaded physics module is used
        if not callable(step_fn):
            raise PhysicsError(f"physics.py needs a function called step. {SIGNATURE_HINT}")

    m, g = params.mass, params.g
    state = {"x": 0.0, "y": float(drop_height), "vx": float(horizontal_speed), "vy": 0.0}
    rows: dict[str, list[float]] = {c: [] for c in COLUMNS}

    def record(t: float, s: State) -> float:
        speed = math.hypot(s["vx"], s["vy"])
        ke = 0.5 * m * speed**2
        pe = m * g * s["y"]
        for col, val in zip(COLUMNS, (t, s["x"], s["y"], s["vx"], s["vy"], speed, ke, pe, ke + pe), strict=True):
            rows[col].append(val)
        return speed

    record(0.0, state)
    n_steps = int(round(duration / dt))
    resting = 0
    for i in range(1, n_steps + 1):
        t = i * dt
        state = _call_step(step_fn, state, params, dt, t)
        speed = record(t, state)
        if state["y"] <= REST_HEIGHT and speed < REST_SPEED:
            resting += 1
            if resting >= REST_STEPS:
                break
        else:
            resting = 0

    return pd.DataFrame(rows, columns=COLUMNS)


def find_bounce_peaks(df: pd.DataFrame, min_height: float = 0.001) -> list[float]:
    """
    Highest point reached between each pair of bounces (not counting the first drop).

    A bounce is where the vertical velocity flips from downward to upward, so this works
    however physics.py handles the floor.
    """
    peaks: list[float] = []
    current: float | None = None  # None until the first bounce
    prev_vy: float | None = None
    for y, vy in zip(df["y"], df["vy"], strict=True):
        if prev_vy is not None and prev_vy < 0 <= vy:
            if current is not None and current >= min_height:
                peaks.append(current)
            current = y
        elif current is not None:
            current = max(current, y)
        prev_vy = vy
    return peaks  # a bounce still in the air when the run ended is left out (its peak may be incomplete)
