import dataclasses

import pytest

import physics
from presets import BALLS, PLANETS, SURFACES
from simulate import PhysicsError, find_bounce_peaks, make_params, run_simulation

COLUMNS = ["t", "x", "y", "vx", "vy", "speed", "kinetic_energy", "potential_energy", "total_energy"]


def earth_params(restitution=0.8, g=9.81):
    p = make_params(PLANETS["Earth"], BALLS["Tennis ball"], SURFACES["Concrete"])
    return dataclasses.replace(p, restitution=restitution, g=g)


def test_make_params_combines_restitution():
    grass = {"restitution_factor": 0.60, "surface_friction": 0.40}
    p = make_params(PLANETS["Earth"], BALLS["Tennis ball"], grass)
    assert isinstance(p, physics.Params)
    assert p.restitution == pytest.approx(0.45)
    assert p.g == 9.81
    assert {f.name for f in dataclasses.fields(p)} == {
        "g",
        "mass",
        "radius",
        "restitution",
        "drag_coefficient",
        "air_density",
        "surface_friction",
    }


def test_params_cannot_be_changed_by_accident():
    p = earth_params()
    with pytest.raises(dataclasses.FrozenInstanceError):
        p.g = 0.0


def test_missing_params_class_becomes_physics_error(monkeypatch):
    monkeypatch.delattr(physics, "Params")
    with pytest.raises(PhysicsError) as info:
        make_params(PLANETS["Earth"], BALLS["Tennis ball"], SURFACES["Concrete"])
    assert "Params" in info.value.message


def test_params_field_without_default_becomes_physics_error(monkeypatch):
    @dataclasses.dataclass(frozen=True)
    class Extra(physics.Params):
        wind_speed: float

    monkeypatch.setattr(physics, "Params", Extra)
    with pytest.raises(PhysicsError) as info:
        make_params(PLANETS["Earth"], BALLS["Tennis ball"], SURFACES["Concrete"])
    assert "wind_speed" in info.value.message


def test_run_columns_and_first_row():
    df = run_simulation(earth_params(), drop_height=2.0, horizontal_speed=0.5, duration=0.1)
    assert list(df.columns) == COLUMNS
    assert df.t.iloc[0] == 0.0
    assert df.y.iloc[0] == 2.0
    assert df.vx.iloc[0] == 0.5


def test_energy_conserved_in_flight():
    df = run_simulation(earth_params(), drop_height=2.0, horizontal_speed=0.0, dt=0.0001, duration=0.5)
    e = df.total_energy
    assert (e.max() - e.min()) / e.iloc[0] < 0.005


def test_stops_at_rest():
    df = run_simulation(earth_params(restitution=0.5), drop_height=1.0, horizontal_speed=0.0, duration=60)
    assert df.t.iloc[-1] < 60


def test_runs_to_duration_when_not_at_rest():
    df = run_simulation(earth_params(), drop_height=1.0, horizontal_speed=0.0, duration=0.2)
    assert df.t.iloc[-1] == pytest.approx(0.2)


@pytest.mark.parametrize("g", [0.0, 9.81])
def test_starts_on_floor(g):
    df = run_simulation(earth_params(g=g), drop_height=0.0, horizontal_speed=0.0, duration=1.0)
    assert len(df) > 1


def _raising_step(state, params, dt):
    return 1 / 0


def test_step_exception_becomes_physics_error():
    with pytest.raises(PhysicsError) as info:
        run_simulation(earth_params(), 1.0, 0.0, duration=0.1, step_fn=_raising_step)
    assert isinstance(info.value.line, int)
    assert "ZeroDivisionError" in info.value.message


def test_bad_return_becomes_physics_error():
    with pytest.raises(PhysicsError) as info:
        run_simulation(earth_params(), 1.0, 0.0, duration=0.1, step_fn=lambda s, p, dt: {"x": 0})
    assert "vy" in info.value.message


def test_non_dict_return_becomes_physics_error():
    with pytest.raises(PhysicsError) as info:
        run_simulation(earth_params(), 1.0, 0.0, duration=0.1, step_fn=lambda s, p, dt: None)
    assert "dictionary" in info.value.message


def test_nan_becomes_physics_error():
    def bad(s, p, dt):
        return {"x": 0.0, "y": float("nan"), "vx": 0.0, "vy": 0.0}

    with pytest.raises(PhysicsError) as info:
        run_simulation(earth_params(), 1.0, 0.0, duration=0.1, step_fn=bad)
    assert "not a number" in info.value.message


def _clamping_step(state, params, dt):
    # A bouncing step that doesn't depend on the student's physics.py.
    vy = state["vy"] - params.g * dt
    y = state["y"] + vy * dt
    if y < 0 and vy < 0:
        y = 0.0
        vy = -params.restitution * vy
    return {"x": state["x"], "y": y, "vx": state["vx"], "vy": vy}


def test_bounce_peaks_match_prediction():
    df = run_simulation(earth_params(restitution=0.8), 1.0, 0.0, dt=0.0001, duration=5, step_fn=_clamping_step)
    peaks = find_bounce_peaks(df)
    assert peaks[:3] == pytest.approx([0.64, 0.4096, 0.262144], rel=0.02)


def test_missing_step_function_becomes_physics_error(monkeypatch):
    import physics

    monkeypatch.delattr(physics, "step")
    with pytest.raises(PhysicsError) as info:
        run_simulation(earth_params(), 1.0, 0.0, duration=0.1)
    assert "def step(state, params, dt)" in info.value.message


def test_wrong_signature_points_to_definition_not_a_line():
    with pytest.raises(PhysicsError) as info:
        run_simulation(earth_params(), 1.0, 0.0, duration=0.1, step_fn=lambda state, dt: state)
    assert "def step(state, params, dt)" in info.value.message
    assert info.value.line is None


def _reflecting_step(state, params, dt):
    vy = state["vy"] - params.g * dt
    y = state["y"] + vy * dt
    if y < 0 and vy < 0:
        y = -y  # reflect instead of clamping to 0
        vy = -params.restitution * vy
    return {"x": state["x"], "y": y, "vx": state["vx"], "vy": vy}


def test_bounce_peaks_found_when_bounce_does_not_clamp_to_zero():
    df = run_simulation(earth_params(restitution=0.8), 1.0, 0.0, dt=0.0001, duration=5, step_fn=_reflecting_step)
    assert find_bounce_peaks(df)[:3] == pytest.approx([0.64, 0.4096, 0.262144], rel=0.03)
