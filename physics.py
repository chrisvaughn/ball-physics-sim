"""
THIS IS YOUR FILE.

Everything about how the ball moves lives here. The app calls step()
thousands of times, each time moving the ball forward by a tiny slice of
time called dt. Change the physics here, save the file, and press Run in
the app again. You never need to touch the other files.

The ball's STATE is a dictionary with four numbers:
    x  = horizontal position (m)
    y  = height of the BOTTOM of the ball above the floor (m). y = 0 means touching the floor.
    vx = horizontal velocity (m/s), positive = moving right
    vy = vertical velocity (m/s), positive = moving up

PARAMS holds the constants picked in the app's sidebar. It's a Params
(defined just below), so you read a value with a dot: params.g, params.mass.

TYPE HINTS
The bits after the colons, like  dt: float  and  -> dict, are "type hints".
They say what kind of value goes in and what comes back:
    float = a number with a decimal point, like 9.81
    int   = a whole number, like 3
    dict  = a dictionary, like the state above
    tuple[float, float] = two numbers together, like  return 0.0, 0.0
    list[float] = a list of numbers
    Params = the box of constants defined below (params.g, params.mass, ...)
Python doesn't stop you if they're wrong, but VS Code uses them to show you
what each function needs, and the type checker uses them to warn you about
mistakes (like forgetting to return something).

YOUR FIRST JOB: MAKE IT BOUNCE
Right now the ball falls, hits the floor, and stops dead. The bounce()
function below step() decides how fast the ball goes back up after it hits
the floor, and right now it always says 0. Fill it in to make the ball bounce.

OPTIONAL UPGRADES
Once it bounces, there are three more helper functions that make the model more realistic: air_drag(),
buoyancy(), and bounce_restitution(). Right now they do nothing (they return
zero or the plain restitution), so the results don't change. Fill one in to
make the model better, then compare runs with and without it. Do one at a
time, so you can see what each one changes.
"""

import math  # noqa: F401 -- for the upgrades (math.sqrt, math.pi)
from dataclasses import dataclass


# Params is a labelled box of constants. @dataclass writes the boring setup code
# for us, and frozen=True means nothing can change a value by accident once the
# run starts (trying  params.g = 5  gives an error).
@dataclass(frozen=True)
class Params:
    g: float  # acceleration due to gravity (m/s^2)
    mass: float  # mass of the ball (kg)
    radius: float  # radius of the ball (m)
    restitution: float  # bounciness: fraction of vertical speed kept after a bounce
    drag_coefficient: float  # air-resistance shape factor (no units)
    air_density: float  # how thick the air is (kg/m^3)
    surface_friction: float  # fraction of horizontal speed lost on each bounce
    # Want another constant? Add it here WITH a default value, like
    #     wind_speed: float = 0.0
    # (the sidebar doesn't know about it, so the default is what gets used).


# Extra constants for the upgrades. They aren't in the sidebar, so change them here.
WIND_SPEED: float = 0.0  # m/s, positive = wind blowing to the right (used by air_drag)


def step(state: dict, params: Params, dt: float) -> dict:
    """Move the ball forward by a small time dt (seconds). Returns the new state."""

    # Unpack the current state so the equations below are easier to read.
    x = state["x"]
    y = state["y"]
    vx = state["vx"]
    vy = state["vy"]

    # --- Forces -> acceleration ----------------------------------------------
    # Gravity pulls down, so the vertical acceleration is -g.
    ax = 0.0
    ay = -params.g

    # Optional upgrades: each one adds a little extra acceleration (zero for now).
    drag_ax, drag_ay = air_drag(vx, vy, params)
    ax = ax + drag_ax
    ay = ay + drag_ay
    ay = ay + buoyancy(params)

    # --- Update velocity, then position (this is called the Euler method) ------
    # New velocity = old velocity + acceleration * time
    vx = vx + ax * dt
    vy = vy + ay * dt
    # New position = old position + velocity * time
    x = x + vx * dt
    y = y + vy * dt

    # --- Hitting the floor --------------------------------------------------------
    # If the ball has gone into the floor while moving down, it hits the floor.
    if y < 0 and vy < 0:
        y = 0.0  # put it back on the floor
        # -vy is how fast it was moving down. bounce() says how fast it goes back up.
        vy = bounce(-vy, params)
        vx = vx * (1 - params.surface_friction)  # friction slows the sideways motion

    # Hand back a NEW dictionary with the updated numbers.
    return {"x": x, "y": y, "vx": vx, "vy": vy}


def bounce(impact_speed: float, params: Params) -> float:
    """
    YOUR FIRST JOB: make the ball bounce.

    impact_speed is how fast the ball is moving down when it hits the floor
    (m/s, always positive). Return how fast it moves UP straight after the
    bounce (m/s, positive = up).

    Right now it returns 0, so the ball just stops when it hits the floor.
    A real ball bounces back up, but slower than it came down, because some
    energy is lost in the squash. params.restitution tells you what
    fraction of the speed the ball keeps.

    Check it: if you drop a ball from 1 m, how high should it go after the
    first bounce? Does the Height tab agree?
    """
    return impact_speed * params.restitution
    #return 0.0  # TODO (your turn): no bounce yet, the ball just stops


# =============================================================================
# OPTIONAL UPGRADES. Each one does nothing until you fill it in.
# =============================================================================


def air_drag(vx: float, vy: float, params: Params) -> tuple[float, float]:
    """
    UPGRADE 1: air drag. Returns the extra acceleration (ax, ay) in m/s^2.

    Air pushes against the ball, opposite to the direction it is moving.
    The drag force is  F = 1/2 * air_density * drag_coefficient * area * speed^2
    where area = pi * radius^2 (the ball's "shadow" seen from the front).
    Turn that force into an acceleration (a = F / mass), then split it by
    direction (hint: -a * vx / speed and -a * vy / speed).
    Remember speed can be 0, so don't divide by zero!

    Bonus: wind. Drag depends on how fast the ball moves THROUGH THE AIR.
    With wind, use (vx - WIND_SPEED) in place of vx.

    Try it: a ping-pong ball changes a lot, and a basketball hardly at all. Why?
    """
    if (math.sqrt((vx**2 + vy**2)) != 0):
        area = math.pi * params.radius**2
        drag_force = 1/2 * params.air_density * params.drag_coefficient * area * (vx**2 + vy**2)
        a = drag_force / params.mass
        return (-a * vx / math.sqrt((vx**2 + vy**2))), (-a * vy / math.sqrt((vx**2 + vy**2)))
    else:
        return 0.0, 0.0
    #return 0.0, 0.0  # TODO (your turn): no drag yet


def buoyancy(params: Params) -> float:
    """
    UPGRADE 2: buoyancy. Returns the extra upward acceleration in m/s^2.

    Air pushes UP on anything sitting in it, just like water does on a boat
    (Archimedes' principle). The upward force equals the weight of the air
    the ball pushes aside:
        F = air_density * volume * g,   where volume = 4/3 * pi * radius^3
    Turn it into an acceleration (a = F / mass). It's positive, because it pushes up.

    Try it: work out the force as a percentage of the ball's weight. Is this
    worth including for a tennis ball? What about a ping-pong ball?
    """
    volume = 4/3 * math.pi * params.radius**3
    buoyancy_force = params.air_density * volume * params.g
    return buoyancy_force / params.mass
    #return 0.0  # TODO (your turn): no buoyancy yet


def bounce_restitution(impact_speed: float, params: Params) -> float:
    """
    UPGRADE 3: bounciness that depends on how hard the ball hits.

    impact_speed is how fast the ball is moving down when it hits (m/s, always positive).
    Returns the restitution to use for this bounce (0 to 1).

    Do this one after bounce() works. Then, in bounce(), use
    bounce_restitution(impact_speed, params) in place of params.restitution.

    Real balls bounce a bit less when they hit harder, because they squash
    more and lose more energy. Right now every bounce uses the same number.
    Ideas:
      - Measure it: drop a real ball from different heights, film the bounces,
        and work out restitution for each drop height.
      - A simple model: e = restitution - k * impact_speed, with a small k you
        choose. Don't let it go below 0!

    If you change this, predicted_bounce_heights() below won't match any more.
    Can you explain why?
    """
    #I did not choose to model this
    return params.restitution  # TODO (your turn): same bounciness every time


def predicted_bounce_heights(params: Params, initial_height: float, count: int) -> list[float]:
    """
    YOUR THEORY: how high should the ball go after each bounce?

    The app compares these numbers with what the simulation actually did
    (see the "Bounces" tab). Delete this function if you don't want the
    comparison.

    Once your ball bounces, can you explain where this formula comes from?
    (Hint: h = v^2 / 2g links the height to the speed.)
    """
    e = params.restitution
    return [initial_height * e ** (2 * n) for n in range(1, count + 1)]
