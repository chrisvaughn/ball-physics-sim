"""
The app: sidebar controls, Run button, animation, graphs, comparisons, and CSV download.

Start it with:   streamlit run app.py
You don't need to edit this file -- the physics lives in physics.py.
"""

# Type hints are never evaluated while the app runs, so a stale imported module (e.g. after
# switching git branches with the app running) can't break the page on a missing type alias.
from __future__ import annotations

import importlib

import streamlit as st

import physics
import plots
import presets
import simulate

# (label, key in the preset dict, step, number format, short name for the summary line, unit)
Field = tuple[str, str, float, str, str, str]
# (title, widget key, preset dict, fields)
Group = tuple[str, str, dict[str, dict[str, float]], list[Field]]
# (ball, surface, planet) names, each possibly tagged " (custom)"
Names = tuple[str, str, str]

PLANET_FIELDS: list[Field] = [
    ("g (m/s²)", "g", 0.01, "%.2f", "g", " m/s²"),
    ("Air density (kg/m³)", "air_density", 0.001, "%.3f", "air", " kg/m³"),
]
BALL_FIELDS: list[Field] = [
    ("Mass (kg)", "mass", 0.001, "%.4f", "mass", " kg"),
    ("Radius (m)", "radius", 0.001, "%.4f", "radius", " m"),
    ("Restitution (bounciness, 0–1)", "restitution", 0.01, "%.2f", "e", ""),
    ("Drag coefficient", "drag_coefficient", 0.01, "%.2f", "Cd", ""),
]
SURFACE_FIELDS: list[Field] = [
    ("Surface restitution factor", "restitution_factor", 0.01, "%.2f", "e ×", ""),
    ("Surface friction (0–1)", "surface_friction", 0.01, "%.2f", "friction", ""),
]


def preset_groups() -> list[Group]:
    """(title, widget key, preset dict, fields) for each preset dropdown, read fresh so presets.py edits show up."""
    return [
        ("Planet", "planet", presets.PLANETS, PLANET_FIELDS),
        ("Ball", "ball", presets.BALLS, BALL_FIELDS),
        ("Surface", "surface", presets.SURFACES, SURFACE_FIELDS),
    ]


def run_label(
    run_number: int, params: simulate.Params, drop_height: float, horizontal_speed: float, dt: float, names: Names
) -> str:
    """
    A label for the graphs, e.g. 'Run 3: Tennis ball / Grass / Earth — g=9.81, e=0.45, h=2 m, vx=0 m/s, dt=0.001'.

    The run number keeps every run separate, even if only physics.py (or a value not shown) changed.
    """
    ball, surface, planet = names
    return (
        f"Run {run_number}: {ball} / {surface} / {planet} — g={params.g:g}, e={params.restitution:.3g}, "
        f"h={drop_height:g} m, vx={horizontal_speed:g} m/s, dt={dt:g}"
    )


def preset_summary(values: dict[str, float], fields: list[Field]) -> str:
    """One line showing a preset's numbers, e.g. 'g 9.81 m/s² · air 1.225 kg/m³'."""
    return " · ".join(f"{short} {fmt % values[field]}{unit}" for _, field, _, fmt, short, unit in fields)


def custom_key(group_key: str, preset_name: str, field: str) -> str:
    # The key includes the preset name, so picking a new preset refills the boxes.
    return f"{group_key}_{preset_name}_{field}"


def reset_custom(chosen: dict[str, str]) -> None:
    """Put the custom boxes back to the chosen presets' values."""
    for _, key, _, fields in preset_groups():
        for _, field, *_ in fields:
            st.session_state.pop(custom_key(key, chosen[key], field), None)


def custom_inputs(chosen: dict[str, str]) -> dict[str, dict[str, float]]:
    """Editable boxes for every value, pre-filled from the chosen presets."""
    values = {}
    with st.sidebar.container(border=True):
        for title, key, options, fields in preset_groups():
            name = chosen[key]
            st.markdown(f"**{title}:** {name}")
            values[key] = {
                field: st.number_input(
                    label,
                    min_value=0.0,
                    value=float(options[name][field]),
                    step=step,
                    format=fmt,
                    key=custom_key(key, name, field),
                    persist_state="page",  # keep edits while the toggle is off
                )
                for label, field, step, fmt, _, _ in fields
            }
        st.button(
            "Reset to presets", icon=":material/restart_alt:", on_click=reset_custom, args=(chosen,), width="stretch"
        )
    return values


def sidebar() -> tuple[dict[str, dict[str, float]], Names, float, float, float, float]:
    custom = st.session_state.get("custom", False)  # the toggle sits below the dropdowns

    st.sidebar.subheader("Presets")
    chosen = {}
    for title, key, options, fields in preset_groups():
        name = st.sidebar.selectbox(title, list(options), key=key)
        if name is None:  # the dict in presets.py is empty
            st.error(f"Add at least one {title.lower()} to presets.py.", title="No presets")
            st.stop()
        chosen[key] = name
        if not custom:
            st.sidebar.caption(preset_summary(options[chosen[key]], fields))

    st.sidebar.toggle(":material/tune: Custom values", key="custom")
    if custom:
        values = custom_inputs(chosen)
    else:
        values = {key: options[chosen[key]] for _, key, options, _ in preset_groups()}

    # Mark any group whose values differ from its preset, so custom runs are easy to spot.
    names = {}
    for _, key, options, fields in preset_groups():
        preset = options[chosen[key]]
        changed = any(float(values[key][field]) != float(preset[field]) for _, field, *_ in fields)
        names[key] = chosen[key] + (" (custom)" if changed else "")

    st.sidebar.subheader("Start")
    drop = st.sidebar.number_input("Drop height (m)", min_value=0.0, value=2.0, step=0.1)
    vx = st.sidebar.number_input("Horizontal speed (m/s)", value=0.0, step=0.1)
    with st.sidebar.expander("Simulation settings", icon=":material/settings:"):
        duration = st.number_input("Duration (s)", min_value=0.1, max_value=60.0, value=10.0, step=1.0)
        dt = st.number_input("Time step (s)", min_value=0.0001, max_value=0.05, value=0.001, step=0.0001, format="%.4f")

    # Params are built in run(), after physics.py is reloaded, so a newly added constant is picked up.
    return values, (names["ball"], names["surface"], names["planet"]), drop, vx, duration, dt


def run(values: dict[str, dict[str, float]], names: Names, drop: float, vx: float, duration: float, dt: float) -> None:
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
        params = simulate.make_params(values["planet"], values["ball"], values["surface"])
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


def results() -> None:
    current = st.session_state.get("current")
    if current is None:
        st.info("Pick your settings in the sidebar, then press **Run**.")
        return

    df, params = current["df"], current["params"]
    st.subheader(current["label"])
    st.caption(f"Simulated {df['t'].iloc[-1]:.2f} s in {len(df) - 1:,} steps.")
    st.plotly_chart(
        plots.animation_figure(df, params.radius),
        width="stretch",
        alt="Animation of the ball bouncing, with play controls and a time slider",
    )

    kept = st.session_state["kept"]
    ball, surface, planet = current["names"]
    with st.container(horizontal=True):
        already_kept = any(label == current["label"] for label, _ in kept)
        if st.button("Keep for comparison", icon=":material/push_pin:") and not already_kept:
            kept.append((current["label"], df))
        if st.button("Clear comparisons", icon=":material/delete_sweep:"):
            kept.clear()
        st.download_button(
            "Download CSV",
            current["csv"],
            file_name=f"bounce_{ball}_{surface}_{planet}.csv".replace(" (custom)", "_custom").replace(" ", "_"),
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


def main() -> None:
    st.set_page_config(page_title="Bouncing ball simulator", page_icon=":material/sports_baseball:", layout="wide")
    st.title("Bouncing ball simulator")
    st.session_state.setdefault("kept", [])
    st.session_state.setdefault("run_count", 0)

    values, names, drop, vx, duration, dt = sidebar()
    if values["ball"]["restitution"] * values["surface"]["restitution_factor"] > 1:
        st.warning(
            "The ball would gain energy on every bounce — that can't happen with a real ball.",
            title="Restitution is above 1",
        )
    if st.sidebar.button("Run", type="primary", icon=":material/play_arrow:", width="stretch"):
        run(values, names, drop, vx, duration, dt)
    results()


if __name__ == "__main__":
    main()
