import math

import pytest

from physics import predicted_bounce_heights, step

P = {
    "g": 9.81,
    "mass": 0.058,
    "radius": 0.0335,
    "restitution": 0.8,
    "drag_coefficient": 0.55,
    "air_density": 1.225,
    "surface_friction": 0.1,
}


def test_free_fall_one_step():
    s = step({"x": 0.0, "y": 10.0, "vx": 0.0, "vy": 0.0}, P, 0.001)
    assert s["vy"] == pytest.approx(-9.81 * 0.001)
    assert s["y"] < 10.0
    assert s["x"] == 0.0


def test_step_returns_new_dict():
    state = {"x": 0.0, "y": 10.0, "vx": 1.0, "vy": 0.0}
    original = dict(state)
    new = step(state, P, 0.001)
    assert state == original
    assert new is not state


def test_ball_stops_on_floor_without_bouncing():
    # The starter bounce() is a placeholder that returns 0, so the ball lands and stops.
    s = step({"x": 0.0, "y": 0.0001, "vx": 2.0, "vy": -5.0}, P, 0.001)
    assert s["y"] == 0.0
    assert s["vy"] == 0.0
    assert s["vx"] == pytest.approx(2.0 * 0.9)


def test_drop_time_matches_theory():
    state = {"x": 0.0, "y": 1.0, "vx": 0.0, "vy": 0.0}
    dt, t = 0.0001, 0.0
    while True:
        new = step(state, P, dt)
        t += dt
        if new["y"] == 0.0:  # just hit the floor
            break
        state = new
    assert t == pytest.approx(math.sqrt(2 * 1.0 / 9.81), rel=0.01)


def test_predicted_heights():
    assert predicted_bounce_heights(P, 1.0, 3) == pytest.approx([0.64, 0.4096, 0.262144])
