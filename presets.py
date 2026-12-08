"""
Preset constants for the simulator.

There is ONE example of each to get you started. Finding the rest is part of
your project: research real values, write down where each number came from
(website, book, or your own measurement), and add them here.

To add a preset, copy an existing line, change the name and the numbers, save,
and refresh the app. Your new entry shows up in the sidebar dropdown.

Ideas: the Moon and Mars, a basketball or a ping-pong ball, and wood, grass,
or carpet floors.

Every value can also be typed in by hand in the app.

All units are SI: metres (m), kilograms (kg), seconds (s).
"""

# Where are we bouncing the ball?
#   g           = acceleration due to gravity (m/s^2)
#   air_density = how thick the air is (kg/m^3). 0 means no air at all.
PLANETS: dict[str, dict[str, float]] = {
    "Earth": {"g": 9.81, "air_density": 1.225},



    "SMARS": {"g": -0.1, "air_density": 20},
    "Singularity": {"g": 150000000000000000000, "air_density": 0},
}

# What kind of ball?
#   mass             = kg
#   radius           = m
#   restitution      = "bounciness": the fraction of speed kept after a bounce
#                      on a perfectly hard floor (0 = no bounce, 1 = perfect bounce)
#   drag_coefficient = how "un-streamlined" the ball is for air resistance (no units)
BALLS: dict[str, dict[str, float]] = {
    "Basketball (Test #1)": {"mass": 0.612, "radius": 0.118, "restitution": 0.80, "drag_coefficient": 0.54},
    "Kickball/Playground Ball (Test #2)": {"mass": 0.490, "radius": 0.130, "restitution": 0.75, "drag_coefficient": 0.47},
    "KONG Dog Tennis Ball (Test #3)": {"mass": 0.053, "radius": 0.031, "restitution": 0.65, "drag_coefficient": 0.55},
    "Golf Ball (Test #4)": {"mass": 0.037, "radius": 0.021, "restitution": 0.80, "drag_coefficient": 0.50},
    "Ping-Pong Ball (Test #5)": {"mass": 0.002, "radius": 0.019, "restitution": 0.85, "drag_coefficient": 0.50},

    "Tennis ball": {"mass": 0.058, "radius": 0.0335, "restitution": 0.75, "drag_coefficient": 0.55},
    "Nori Ball": {"mass": 1, "radius": -2, "restitution": 0.75, "drag_coefficient": 0.55},
}

# What is the ball bouncing on?
#   restitution_factor = multiplies the ball's restitution (1 = hard floor; soft floors
#                        soak up energy, so they're less than 1)
#   surface_friction   = fraction of sideways speed lost on each bounce (0 to 1)
SURFACES: dict[str, dict[str, float]] = {
    "Concrete": {"restitution_factor": 1.00, "surface_friction": 0.10},
    
    
    
    "Black Hole": {"restitution_factor": 0.00, "surface_friction": 0.00},
}
