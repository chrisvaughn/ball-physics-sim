from presets import BALLS, PLANETS, SURFACES


def test_preset_keys():
    # One starter entry each; the student adds the rest. Don't pin the full list.
    assert {"Earth"} <= set(PLANETS)
    assert {"Tennis ball"} <= set(BALLS)
    assert {"Concrete"} <= set(SURFACES)
    assert all(set(p) == {"g", "air_density"} for p in PLANETS.values())
    assert all(set(b) == {"mass", "radius", "restitution", "drag_coefficient"} for b in BALLS.values())
    assert all(set(s) == {"restitution_factor", "surface_friction"} for s in SURFACES.values())
    assert PLANETS["Earth"]["g"] == 9.81
    assert BALLS["Tennis ball"]["restitution"] == 0.75
    assert SURFACES["Concrete"]["restitution_factor"] == 1.00
