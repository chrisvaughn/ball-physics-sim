from presets import PLANETS, BALLS, SURFACES


def test_preset_keys():
    assert set(PLANETS) == {"Earth", "Moon", "Mars"}
    assert set(BALLS) == {"Tennis ball", "Basketball", "Super ball", "Ping-pong ball"}
    assert set(SURFACES) == {"Concrete", "Wood", "Grass", "Carpet"}
    assert all(set(p) == {"g", "air_density"} for p in PLANETS.values())
    assert all(set(b) == {"mass", "radius", "restitution", "drag_coefficient"} for b in BALLS.values())
    assert all(set(s) == {"restitution_factor", "surface_friction"} for s in SURFACES.values())
    assert PLANETS["Earth"]["g"] == 9.81
    assert BALLS["Tennis ball"]["restitution"] == 0.75
    assert SURFACES["Grass"]["restitution_factor"] == 0.60
