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

PARAMS is a dictionary with the constants (picked in the app's sidebar):
    g                = acceleration due to gravity (m/s^2)
    mass             = mass of the ball (kg)
    radius           = radius of the ball (m)
    restitution      = bounciness: fraction of vertical speed kept after a bounce
    drag_coefficient = air-resistance shape factor (no units)
    air_density      = how thick the air is (kg/m^3)
    surface_friction = fraction of horizontal speed lost on each bounce
"""

import math  # ready for when you add drag (math.sqrt, math.pi)


def step(state, params, dt):
    """Move the ball forward by a small time dt (seconds). Returns the new state."""

    # Unpack the current state so the equations below are easier to read.
    x = state["x"]
    y = state["y"]
    vx = state["vx"]
    vy = state["vy"]

    # --- Forces -> acceleration ----------------------------------------------
    # Gravity pulls down, so the vertical acceleration is -g.
    ax = 0.0
    ay = -params["g"]

    # TODO (your turn): air drag.
    # Air pushes against the ball, opposite to the direction it is moving.
    # The drag force is  F = 1/2 * air_density * drag_coefficient * area * speed^2
    # where area = pi * radius^2 (the ball's "shadow" seen from the front).
    # Turn that force into an acceleration (a = F / mass) and subtract it
    # from ax and ay, split by direction (hint: vx / speed and vy / speed).
    # Remember speed can be 0 -- don't divide by zero!

    # --- Update velocity, then position (this is called the Euler method) ------
    # New velocity = old velocity + acceleration * time
    vx = vx + ax * dt
    vy = vy + ay * dt
    # New position = old position + velocity * time
    x = x + vx * dt
    y = y + vy * dt

    # --- Bounce -----------------------------------------------------------------
    # If the ball has gone into the floor while moving down, it bounces.
    if y < 0 and vy < 0:
        y = 0.0  # put it back on the floor
        vy = -params["restitution"] * vy  # flip direction and lose some speed
        vx = vx * (1 - params["surface_friction"])  # friction slows the sideways motion

    # Hand back a NEW dictionary with the updated numbers.
    return {"x": x, "y": y, "vx": vx, "vy": vy}


def predicted_bounce_heights(params, initial_height, count):
    """
    YOUR THEORY: how high should the ball go after each bounce?

    The app compares these numbers with what the simulation actually did
    (see the "Bounces" tab). Delete this function if you don't want the
    comparison.

    Without air drag, each bounce keeps `restitution` of the speed. Height
    goes with speed squared (h = v^2 / 2g), so each bounce keeps
    restitution^2 of the height:
        height after bounce n = initial_height * restitution^(2n)
    """
    e = params["restitution"]
    return [initial_height * e ** (2 * n) for n in range(1, count + 1)]

