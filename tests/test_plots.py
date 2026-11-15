import numpy as np
import pandas as pd
import pytest

from plots import animation_figure, bounce_figure, downsample, energy_figure, height_figure, speed_figure
from simulate import COLUMNS


def fake_run(n_rows, dt=0.0001):
    t = np.arange(n_rows) * dt
    y = np.abs(np.sin(t))
    data = {c: np.zeros(n_rows) for c in COLUMNS}
    data.update(
        t=t,
        x=t * 0.5,
        y=y,
        speed=np.abs(np.cos(t)),
        kinetic_energy=y,
        potential_energy=1 - y,
        total_energy=np.ones(n_rows),
    )
    return pd.DataFrame(data, columns=COLUMNS)


def test_downsample_caps_and_keeps_ends():
    df = fake_run(600_001)
    small = downsample(df)
    assert len(small) <= 2000
    assert small.t.iloc[0] == df.t.iloc[0]
    assert small.t.iloc[-1] == df.t.iloc[-1]


def test_downsample_leaves_small_frames_alone():
    df = fake_run(50)
    assert len(downsample(df)) == 50


def test_height_figure_one_trace_per_run():
    fig = height_figure([("run A", fake_run(10_000)), ("run B", fake_run(10_000))])
    assert [tr.name for tr in fig.data] == ["run A", "run B"]
    assert all(len(tr.x) <= 2000 for tr in fig.data)


def test_speed_figure_one_trace_per_run():
    fig = speed_figure([("run A", fake_run(100))])
    assert [tr.name for tr in fig.data] == ["run A"]


def test_energy_figure_three_traces():
    fig = energy_figure(fake_run(100))
    assert [tr.name for tr in fig.data] == ["Kinetic", "Potential", "Total"]


def test_bounce_figure_without_prediction():
    assert len(bounce_figure([0.6, 0.4], None).data) == 1
    assert len(bounce_figure([0.6, 0.4], [0.64, 0.41]).data) == 2


def test_play_buttons_are_readable():
    menu = animation_figure(fake_run(1000), 0.03).layout.updatemenus[0]
    assert menu.font.color == "white"
    assert menu.bgcolor not in (None, "white", "#ffffff")
    assert menu.showactive is False


def test_animation_frame_cap():
    fig = animation_figure(fake_run(600_001), radius=0.03)
    assert 0 < len(fig.frames) <= 300


def test_animation_ball_is_drawn_to_scale_and_touches_floor():
    # A 2 m ball (radius 1 m): at a row where the bottom of the ball is on the floor (y = 0),
    # the drawn ball must reach down to y = 0 and be 2 m across in both directions.
    df = fake_run(1000)
    assert df.y.iloc[0] == 0.0
    fig = animation_figure(df, radius=1.0)
    ball = fig.frames[0].data[0]
    xs, ys = np.array(ball.x, dtype=float), np.array(ball.y, dtype=float)
    assert ys.min() == pytest.approx(0.0, abs=1e-9)
    assert ys.max() - ys.min() == pytest.approx(2.0, rel=0.01)
    assert xs.max() - xs.min() == pytest.approx(2.0, rel=0.01)
    assert fig.data[1].fill == "toself"


def test_animation_axes_are_equal_scale_and_fit_the_ball():
    df = fake_run(1000)
    fig = animation_figure(df, radius=1.0)
    assert fig.layout.yaxis.scaleanchor == "x"
    assert fig.layout.yaxis.scaleratio == 1
    x_lo, x_hi = fig.layout.xaxis.range
    assert x_lo <= df.x.min() - 1.0
    assert x_hi >= df.x.max() + 1.0
    assert fig.layout.yaxis.range[1] >= df.y.max() + 2.0
