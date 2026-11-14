"""
Preset constants for the simulator.

These numbers are APPROXIMATE textbook-style values, good enough for a
school project. Feel free to look up better numbers, change them, or add
your own entries. Every value can also be typed in by hand in the app.

All units are SI: metres (m), kilograms (kg), seconds (s).
"""

# Where are we bouncing the ball?
#   g           = acceleration due to gravity (m/s^2)
#   air_density = how thick the air is (kg/m^3). The Moon has no air.
PLANETS = {
    "Earth": {"g": 9.81, "air_density": 1.225},
    "Moon": {"g": 1.62, "air_density": 0.0},
    "Mars": {"g": 3.71, "air_density": 0.020},
}

# What kind of ball?
#   mass             = kg
#   radius           = m
#   restitution      = "bounciness": the fraction of speed kept after a bounce
#                      on a perfectly hard floor (0 = no bounce, 1 = perfect bounce)
#   drag_coefficient = how "un-streamlined" the ball is for air resistance (no units)
BALLS = {
    "Tennis ball": {"mass": 0.058, "radius": 0.0335, "restitution": 0.75, "drag_coefficient": 0.55},
    "Basketball": {"mass": 0.62, "radius": 0.12, "restitution": 0.83, "drag_coefficient": 0.50},
    "Super ball": {"mass": 0.020, "radius": 0.025, "restitution": 0.90, "drag_coefficient": 0.47},
    "Ping-pong ball": {"mass": 0.0027, "radius": 0.020, "restitution": 0.89, "drag_coefficient": 0.50},
}

# What is the ball bouncing on?
#   restitution_factor = multiplies the ball's restitution (soft surfaces soak up energy)
#   surface_friction   = fraction of sideways speed lost on each bounce (0 to 1)
SURFACES = {
    "Concrete": {"restitution_factor": 1.00, "surface_friction": 0.10},
    "Wood": {"restitution_factor": 0.95, "surface_friction": 0.15},
    "Grass": {"restitution_factor": 0.60, "surface_friction": 0.40},
    "Carpet": {"restitution_factor": 0.70, "surface_friction": 0.30},
}
