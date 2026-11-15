import importlib

from streamlit.testing.v1 import AppTest

import physics
from app import run_label

NAMES = ("Tennis ball", "Grass", "Earth")


def _params(e):
    return physics.Params(
        g=9.81, mass=0.058, radius=0.0335, restitution=e, drag_coefficient=0.55, air_density=1.225, surface_friction=0.1
    )


def test_run_label_differs_on_custom_values():
    a = run_label(1, _params(0.45), 2.0, 0.0, 0.001, NAMES)
    b = run_label(1, _params(0.5), 2.0, 0.0, 0.001, NAMES)
    assert a != b
    assert "Tennis ball / Grass / Earth" in a


def test_run_label_differs_by_run_number():
    assert run_label(1, _params(0.45), 2.0, 0.0, 0.001, NAMES) != run_label(2, _params(0.45), 2.0, 0.0, 0.001, NAMES)


def _app():
    at = AppTest.from_file("../app.py", default_timeout=60)
    at.run()
    return at


def _custom(at, on=True):
    at.toggle(key="custom").set_value(on)
    at.run()


def _click_run(at):
    next(b for b in at.button if b.label == "Run").click()
    at.run()


def test_app_starts_without_results():
    at = _app()
    assert not at.exception
    assert len(at.tabs) == 0


def test_app_runs_and_shows_results():
    at = _app()
    _click_run(at)
    assert not at.exception
    assert not at.error
    assert [t.label for t in at.tabs] == ["Height", "Speed", "Energy", "Bounces (theory vs. simulation)"]


def test_app_shows_error_for_broken_physics(monkeypatch):
    def broken(state, params, dt):
        return 1 / 0

    monkeypatch.setattr(importlib, "reload", lambda m: m)
    monkeypatch.setattr(physics, "step", broken)
    at = _app()
    _click_run(at)
    assert not at.exception
    assert len(at.error) == 1
    assert "line" in at.error[0].value


def test_app_shows_error_for_syntax_error(monkeypatch):
    def bad_reload(m):
        raise SyntaxError("invalid syntax", ("physics.py", 12, 5, "x = = 1"))

    monkeypatch.setattr(importlib, "reload", bad_reload)
    at = _app()
    _click_run(at)
    assert not at.exception
    assert len(at.error) == 1
    assert "line 12" in at.error[0].value


def test_restitution_warning():
    at = _app()
    assert not at.warning
    _custom(at)
    next(n for n in at.number_input if n.label.startswith("Restitution")).set_value(1.2)
    at.run()
    assert at.warning


def test_keep_for_comparison_overlays_runs():
    at = _app()
    _click_run(at)
    next(b for b in at.button if b.label == "Keep for comparison").click()
    at.run()
    _custom(at)
    at.number_input(key="ball_Tennis ball_restitution").set_value(0.5)
    at.run()
    _click_run(at)
    assert len(at.session_state["kept"]) == 1
    assert at.session_state["current"]["label"] != at.session_state["kept"][0][0]


def _keep(at):
    next(b for b in at.button if b.label == "Keep for comparison").click()
    at.run()


def test_rerun_with_unlabelled_change_still_overlays_both():
    # Changing a value the label doesn't show (or physics.py itself) must still give a separate run.
    at = _app()
    _click_run(at)
    _keep(at)
    _custom(at)
    at.number_input(key="ball_Tennis ball_mass").set_value(0.1)
    at.run()
    _click_run(at)
    assert at.session_state["current"]["label"] != at.session_state["kept"][0][0]
    _keep(at)
    assert len(at.session_state["kept"]) == 2


def test_widget_change_does_not_rebuild_csv(monkeypatch):
    import pandas as pd

    at = _app()
    _click_run(at)
    _custom(at)

    def boom(*a, **k):
        raise AssertionError("to_csv called on rerun")

    monkeypatch.setattr(pd.DataFrame, "to_csv", boom)
    at.number_input(key="ball_Tennis ball_mass").set_value(0.1)
    at.run()
    assert not at.exception


def test_failed_run_clears_old_results(monkeypatch):
    at = _app()
    _click_run(at)
    assert len(at.tabs) == 4
    monkeypatch.setattr(importlib, "reload", lambda m: m)
    monkeypatch.setattr(physics, "step", lambda s, p, dt: 1 / 0)
    _click_run(at)
    assert len(at.error) == 1
    assert len(at.tabs) == 0


def test_no_deprecated_use_container_width():
    from pathlib import Path

    assert "use_container_width" not in (Path(__file__).parent.parent / "app.py").read_text()


def test_presets_only_by_default():
    at = _app()
    # Only the Start / simulation-settings boxes; preset values are shown as summaries.
    assert [n.label for n in at.number_input] == [
        "Drop height (m)",
        "Horizontal speed (m/s)",
        "Duration (s)",
        "Time step (s)",
    ]
    assert any("g 9.81 m/s²" in c.value for c in at.sidebar.caption)


def test_custom_values_are_tagged_and_kept_while_hidden():
    at = _app()
    _custom(at)
    assert len(at.number_input) == 4 + 8
    at.number_input(key="ball_Tennis ball_mass").set_value(0.1)
    at.run()
    _click_run(at)
    assert "Tennis ball (custom)" in at.session_state["current"]["label"]

    _custom(at, on=False)  # back to plain presets...
    _click_run(at)
    assert "(custom)" not in at.session_state["current"]["label"]
    assert at.session_state["current"]["params"].mass == 0.058

    _custom(at)  # ...and the edit is still there when the toggle comes back on
    assert at.number_input(key="ball_Tennis ball_mass").value == 0.1


def test_reset_to_presets():
    at = _app()
    _custom(at)
    at.number_input(key="ball_Tennis ball_mass").set_value(0.1)
    at.run()
    next(b for b in at.button if b.label == "Reset to presets").click()
    at.run()
    assert at.number_input(key="ball_Tennis ball_mass").value == 0.058


def test_new_params_field_is_picked_up_on_run(monkeypatch):
    # The student adds a constant (with a default) to Params and uses it in step().
    import dataclasses

    original_step = physics.step

    @dataclasses.dataclass(frozen=True)
    class Extended(physics.Params):
        wind_speed: float = 0.0

    def step_using_new_field(state, params, dt):
        assert params.wind_speed == 0.0
        return original_step(state, params, dt)

    def reload_with_new_field(module):
        monkeypatch.setattr(physics, "Params", Extended)
        monkeypatch.setattr(physics, "step", step_using_new_field)
        return module

    monkeypatch.setattr(importlib, "reload", reload_with_new_field)
    at = _app()
    _click_run(at)
    assert not at.exception
    assert not at.error
    assert len(at.tabs) == 4


def test_broken_params_class_shows_friendly_error(monkeypatch):
    def reload_without_params(module):
        monkeypatch.delattr(physics, "Params")
        return module

    monkeypatch.setattr(importlib, "reload", reload_without_params)
    at = _app()
    _click_run(at)
    assert not at.exception
    assert len(at.error) == 1
    assert "Params" in at.error[0].value
