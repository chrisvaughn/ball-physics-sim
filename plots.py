"""
Graphs and the animation (built with Plotly).

You don't need to edit this file -- the physics lives in physics.py.
"""

import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go

# A run to draw: its label and its table of results.
Run = tuple[str, pd.DataFrame]

MAX_POINTS = 2000  # most points drawn per line, so graphs stay fast
MAX_FRAMES = 300  # most animation frames
TARGET_FPS = 30

# Play/Pause buttons: Plotly's default near-white background is hard to read under
# Streamlit's theme (gray text), so use a solid color with white text that works in
# light and dark mode.
BUTTON_STYLE = dict(bgcolor="#2563eb", bordercolor="#2563eb", font=dict(color="white", size=13))


def downsample(df: pd.DataFrame, max_points: int = MAX_POINTS) -> pd.DataFrame:
    """Evenly spaced rows of df (at most max_points), always keeping the first and last row."""
    if len(df) <= max_points:
        return df
    idx = np.unique(np.linspace(0, len(df) - 1, max_points).round().astype(int))
    return df.iloc[idx]


def _line_figure(runs: list[Run], column: str, y_title: str) -> go.Figure:
    fig = go.Figure()
    for label, df in runs:
        small = downsample(df)
        fig.add_trace(go.Scatter(x=small["t"], y=small[column], mode="lines", name=label))
    fig.update_layout(
        xaxis_title="Time (s)",
        yaxis_title=y_title,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=40),
    )
    return fig


def height_figure(runs: list[Run]) -> go.Figure:
    """Height vs. time, one line per (label, DataFrame) run."""
    return _line_figure(runs, "y", "Height (m)")


def speed_figure(runs: list[Run]) -> go.Figure:
    """Speed vs. time, one line per (label, DataFrame) run."""
    return _line_figure(runs, "speed", "Speed (m/s)")


def energy_figure(df: pd.DataFrame) -> go.Figure:
    """Kinetic, potential, and total energy vs. time for one run."""
    small = downsample(df)
    fig = go.Figure()
    for column, name in (("kinetic_energy", "Kinetic"), ("potential_energy", "Potential"), ("total_energy", "Total")):
        fig.add_trace(go.Scatter(x=small["t"], y=small[column], mode="lines", name=name))
    fig.update_layout(xaxis_title="Time (s)", yaxis_title="Energy (J)", margin=dict(t=40))
    return fig


def bounce_figure(simulated: list[float], predicted: list[float] | None = None) -> go.Figure:
    """Peak height after each bounce: simulation vs. the prediction from physics.py."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(x=list(range(1, len(simulated) + 1)), y=simulated, mode="lines+markers", name="Simulation")
    )
    if predicted is not None:
        fig.add_trace(
            go.Scatter(
                x=list(range(1, len(predicted) + 1)),
                y=predicted,
                mode="markers",
                marker=dict(symbol="x", size=11),
                name="Your prediction",
            )
        )
    fig.update_layout(xaxis_title="Bounce number", yaxis_title="Peak height (m)", margin=dict(t=40))
    fig.update_xaxes(dtick=1)
    return fig


BALL_OUTLINE_POINTS = 48  # points around the ball's edge


def _ball_outline(cx: float, cy: float, radius: float) -> dict[str, list[float]]:
    """x and y points around a circle of the given radius (in metres), so the ball is drawn at its true size."""
    angles = np.linspace(0.0, 2 * math.pi, BALL_OUTLINE_POINTS + 1)  # +1 closes the loop
    # Rounded to 0.1 mm: invisible on screen, and it keeps the animation data small.
    xs = np.round(cx + radius * np.cos(angles), 4)
    ys = np.round(cy + radius * np.sin(angles), 4)
    return {"x": xs.tolist(), "y": ys.tolist()}


def animation_figure(df: pd.DataFrame, radius: float) -> go.Figure:
    """The ball's flight as a playable animation, at roughly real-time speed."""
    t = df["t"].to_numpy()
    x = df["x"].to_numpy()
    y_center = df["y"].to_numpy() + radius  # draw the ball's centre, one radius above its bottom

    duration = float(t[-1]) if len(t) else 0.0
    n_frames = max(1, min(MAX_FRAMES, math.ceil(duration * TARGET_FPS)))
    frame_times = np.linspace(0.0, duration, n_frames)
    idx = np.unique(np.clip(np.searchsorted(t, frame_times), 0, len(t) - 1))  # unique: big time steps can repeat a row
    frame_ms = 1000 * duration / len(idx) if duration > 0 else 100

    # Fixed axes, so the view doesn't jump around during playback. They leave room for the
    # whole ball (one radius either side of its centre), so even a huge ball fits.
    x_lo, x_hi = float(x.min()) - radius, float(x.max()) + radius
    if x_hi - x_lo < 1.0:
        mid = (x_lo + x_hi) / 2
        x_lo, x_hi = mid - 0.5, mid + 0.5
    x_pad = 0.05 * (x_hi - x_lo)
    y_hi = max((float(y_center.max()) + radius) * 1.1, 0.1)

    path = downsample(df)
    ball_style = dict(fill="toself", fillcolor="#e4572e", line=dict(width=1, color="#333"), hoverinfo="skip")

    fig = go.Figure(
        data=[
            go.Scatter(
                x=path["x"],
                y=path["y"] + radius,
                mode="lines",
                line=dict(color="lightgray", dash="dot"),
                name="Path",
                hoverinfo="skip",
            ),
            go.Scatter(**_ball_outline(x[0], y_center[0], radius), mode="lines", **ball_style, name="Ball"),
        ],
        frames=[
            go.Frame(
                data=[go.Scatter(**_ball_outline(x[i], y_center[i], radius), mode="lines", **ball_style)],
                traces=[1],
                name=f"{t[i]:.2f}",
            )
            for i in idx
        ],
    )

    play_args = dict(frame=dict(duration=frame_ms, redraw=False), transition=dict(duration=0), fromcurrent=True)
    fig.update_layout(
        xaxis=dict(range=[x_lo - x_pad, x_hi + x_pad], title="Distance (m)"),
        # Same scale on both axes (1 m across = 1 m up), so the ball is a circle at its true size.
        # Plotly widens one axis's range if needed to keep that ratio.
        yaxis=dict(range=[0, y_hi], title="Height (m)", scaleanchor="x", scaleratio=1),
        # The floor spans the whole plot width (xref="paper"), however Plotly widens the x-axis.
        shapes=[dict(type="line", xref="paper", x0=0, x1=1, y0=0, y1=0, line=dict(color="#555", width=3))],
        showlegend=False,
        margin=dict(t=30),
        updatemenus=[
            dict(
                type="buttons",
                direction="left",
                showactive=False,  # Plotly paints the active button near-white, which would hide the white text
                pad=dict(r=6),
                **BUTTON_STYLE,
                x=0,
                y=-0.15,
                xanchor="left",
                yanchor="top",
                buttons=[
                    dict(label="▶ Play", method="animate", args=[None, play_args]),
                    dict(
                        label="⏸ Pause",
                        method="animate",
                        args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate")],
                    ),
                ],
            )
        ],
        sliders=[
            dict(
                x=0.2,
                len=0.8,
                y=-0.1,
                currentvalue=dict(prefix="t = ", suffix=" s"),
                steps=[
                    dict(
                        label=f"{t[i]:.2f}",
                        method="animate",
                        args=[[f"{t[i]:.2f}"], dict(frame=dict(duration=0, redraw=False), mode="immediate")],
                    )
                    for i in idx
                ],
            )
        ],
    )
    return fig
