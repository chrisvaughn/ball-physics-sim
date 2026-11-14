import importlib

from streamlit.testing.v1 import AppTest

import physics
from app import run_label

NAMES = ("Tennis ball", "Grass", "Earth")


def _params(e):
    return {"g": 9.81, "restitution": e}


def test_run_label_differs_on_custom_values():
    a = run_label(_params(0.45), 2.0, 0.001, NAMES)
    b = run_label(_params(0.5), 2.0, 0.001, NAMES)
    assert a != b
    assert a.startswith("Tennis ball / Grass / Earth")


def _app():
    at = AppTest.from_file("../app.py", default_timeout=60)
    at.run()
    return at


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
    next(n for n in at.number_input if n.label.startswith("Restitution")).set_value(1.2)
    at.run()
    assert at.warning


def test_keep_for_comparison_overlays_runs():
    at = _app()
    _click_run(at)
    next(b for b in at.button if b.label == "Keep for comparison").click()
    at.run()
    at.selectbox(key="surface").set_value("Grass")
    at.run()
    _click_run(at)
    assert len(at.session_state["kept"]) == 1
    assert at.session_state["current"]["label"] != at.session_state["kept"][0][0]
