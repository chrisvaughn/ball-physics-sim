"""
The app: sidebar controls, Run button, animation, graphs, comparisons, and CSV download.

Start it with:   streamlit run app.py
You don't need to edit this file -- the physics lives in physics.py.
"""

import importlib

import streamlit as st

import physics
import plots
import presets
import simulate

# (label, key in the preset dict, step, number format)
PLANET_FIELDS = [("g (m/s²)", "g", 0.01, "%.2f"), ("Air density (kg/m³)", "air_density", 0.001, "%.3f")]
BALL_FIELDS = [
    ("Mass (kg)", "mass", 0.001, "%.4f"),
    ("Radius (m)", "radius", 0.001, "%.4f"),
    ("Restitution (bounciness, 0–1)", "restitution", 0.01, "%.2f"),
    ("Drag coefficient", "drag_coefficient", 0.01, "%.2f"),
]
SURFACE_FIELDS = [
    ("Surface restitution factor", "restitution_factor", 0.01, "%.2f"),
    ("Surface friction (0–1)", "surface_friction", 0.01, "%.2f"),
]


def run_label(run_number, params, drop_height, horizontal_speed, dt, names):
    """
    A label for the graphs, e.g. 'Run 3: Tennis ball / Grass / Earth — g=9.81, e=0.45, h=2 m, vx=0 m/s, dt=0.001'.

    The run number keeps every run separate, even if only physics.py (or a value not shown) changed.
    """
    ball, surface, planet = names
    return (
        f"Run {run_number}: {ball} / {surface} / {planet} — g={params['g']:g}, e={params['restitution']:.3g}, "
        f"h={drop_height:g} m, vx={horizontal_speed:g} m/s, dt={dt:g}"
    )


def preset_inputs(title, choices, fields, key):
    """A preset dropdown plus editable number boxes, pre-filled from the chosen preset."""
    st.sidebar.subheader(title)
    name = st.sidebar.selectbox(title, list(choices), key=key, label_visibility="collapsed")
    values = {}
    for label, field, step, fmt in fields:
        # The key includes the preset name, so picking a new preset refills the boxes.
        values[field] = st.sidebar.number_input(
            label,
            min_value=0.0,
            value=float(choices[name][field]),
            step=step,
            format=fmt,
            key=f"{key}_{name}_{field}",
        )
    return name, values


def sidebar():
    planet_name, planet = preset_inputs("Planet", presets.PLANETS, PLANET_FIELDS, "planet")
    ball_name, ball = preset_inputs("Ball", presets.BALLS, BALL_FIELDS, "ball")
    surface_name, surface = preset_inputs("Surface", presets.SURFACES, SURFACE_FIELDS, "surface")

    st.sidebar.subheader("Start")
    drop = st.sidebar.number_input("Drop height (m)", min_value=0.0, value=2.0, step=0.1)
    vx = st.sidebar.number_input("Horizontal speed (m/s)", value=0.0, step=0.1)
    duration = st.sidebar.number_input("Duration (s)", min_value=0.1, max_value=60.0, value=10.0, step=1.0)
    dt = st.sidebar.number_input(
        "Time step (s)", min_value=0.0001, max_value=0.05, value=0.001, step=0.0001, format="%.4f"
    )

    params = simulate.make_params(planet, ball, surface)
    names = (ball_name, surface_name, planet_name)
    return params, names, drop, vx, duration, dt


def run(params, names, drop, vx, duration, dt):
    """Run the simulation and store the result, or show a friendly error."""
    st.session_state.pop("current", None)  # never leave an old run on screen under a new error
    try:
        importlib.reload(physics)  # pick up any edits to physics.py without restarting
    except SyntaxError as exc:
        st.error(f"Syntax error on line {exc.lineno}: {exc.msg}", title="physics.py has a typo")
        return
    except Exception as exc:  # noqa: BLE001
        st.error(f"{type(exc).__name__}: {exc}", title="physics.py could not be loaded")
        return

    try:
        with st.spinner("Simulating..."):
            df = simulate.run_simulation(params, drop, vx, dt=dt, duration=duration)
    except simulate.PhysicsError as err:
        st.error(err.message, title="Problem in physics.py")
        return

    simulated = simulate.find_bounce_peaks(df)
    predicted, prediction_error = None, None
    predict = getattr(physics, "predicted_bounce_heights", None)
    if predict is not None and simulated:
        try:
            predicted = list(predict(params, drop, len(simulated)))
        except Exception as exc:  # noqa: BLE001
            prediction_error = f"predicted_bounce_heights() crashed: {type(exc).__name__}: {exc}"

    st.session_state["run_count"] += 1
    st.session_state["current"] = {
        "label": run_label(st.session_state["run_count"], params, drop, vx, dt, names),
        "df": df,
        "csv": df.to_csv(index=False),  # built once here, not on every screen refresh
        "params": params,
        "names": names,
        "simulated_peaks": simulated,
        "predicted_peaks": predicted,
        "prediction_error": prediction_error,
    }


def results():
    current = st.session_state.get("current")
    if current is None:
        st.info("Pick your settings in the sidebar, then press **Run**.")
        return

    df, params = current["df"], current["params"]
    st.subheader(current["label"])
    st.caption(f"Simulated {df['t'].iloc[-1]:.2f} s in {len(df) - 1:,} steps.")
    st.plotly_chart(
        plots.animation_figure(df, params["radius"]),
        width="stretch",
        alt="Animation of the ball bouncing, with play controls and a time slider",
    )

    kept = st.session_state["kept"]
    ball, surface, planet = current["names"]
    with st.container(horizontal=True):
        if st.button("Keep for comparison", icon=":material/push_pin:"):
            if all(label != current["label"] for label, _ in kept):
                kept.append((current["label"], df))
        if st.button("Clear comparisons", icon=":material/delete_sweep:"):
            kept.clear()
        st.download_button(
            "Download CSV",
            current["csv"],
            file_name=f"bounce_{ball}_{surface}_{planet}.csv".replace(" ", "_"),
            mime="text/csv",
            icon=":material/download:",
        )

    runs = list(kept)
    if all(label != current["label"] for label, _ in runs):
        runs.append((current["label"], df))

    height, speed, energy, bounces = st.tabs(["Height", "Speed", "Energy", "Bounces (theory vs. simulation)"])
    with height:
        st.plotly_chart(plots.height_figure(runs), width="stretch", alt="Ball height over time for each run")
    with speed:
        st.plotly_chart(plots.speed_figure(runs), width="stretch", alt="Ball speed over time for each run")
    with energy:
        st.plotly_chart(
            plots.energy_figure(df),
            width="stretch",
            alt="Kinetic, potential and total energy over time for the latest run",
        )
    with bounces:
        if current["prediction_error"]:
            st.warning(current["prediction_error"])
        if current["simulated_peaks"]:
            st.plotly_chart(
                plots.bounce_figure(current["simulated_peaks"], current["predicted_peaks"]),
                width="stretch",
                alt="Bounce peak heights: simulation compared with the predicted values",
            )
        else:
            st.info("The ball didn't complete any bounces in this run.")


def main():
    st.set_page_config(page_title="Bouncing ball simulator", page_icon=":material/sports_baseball:", layout="wide")
    st.title("Bouncing ball simulator")
    st.session_state.setdefault("kept", [])
    st.session_state.setdefault("run_count", 0)

    params, names, drop, vx, duration, dt = sidebar()
    if params["restitution"] > 1:
        st.warning(
            "The ball would gain energy on every bounce — that can't happen with a real ball.",
            title="Restitution is above 1",
        )
    if st.sidebar.button("Run", type="primary", icon=":material/play_arrow:", width="stretch"):
        run(params, names, drop, vx, duration, dt)
    results()


if __name__ == "__main__":
    main()
