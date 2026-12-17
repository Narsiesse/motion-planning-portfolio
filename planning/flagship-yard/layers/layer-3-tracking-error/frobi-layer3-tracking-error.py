# FROBI Layer 3 - Tracking error
# Yard A - a site known to the driver; real business name and street address removed.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# B7 is approximate, not to scale - do not over-claim
# precision. The photo is the truth; the grid is
# the model.
#
# SEPARATE from the original FROBI draft. Do not
# change the original. This layer adds ONE thing only:
# the follower. The planner hands over the FROBI route
# (Scenario B, PC parked, 20 steps, cost 208). A
# follower tries to drive it. The gap between where
# the plan says the truck should be and where the
# follower actually is - that gap is the tracking error.
#
# STANDING RULE (his, Nov 9): read the exercise first.
# Draw the truck as a rectangle at the start, with an
# arrow for the direction. Check the facing matches the
# direction of travel. Run the code and check the numbers
# before you send it. If I catch an error, fix it once
# and stop.
#
# The root, first: the plan is a promise, following it
# is a separate job, and the error is the signal, not
# the problem. It shows the truck is off the path. The
# job is finding WHY - so you can adjust or replan.
# Some error will always be there.
#
# Plain words (Days 17-18, reused):
# - tracking error = how far the truck is from the
#   planned route, in cells. A signal, not the problem.
# - speed = 1 cell per step, CONSTANT. Stated, not hidden.
# - look-ahead = how far ahead on the plan the follower
#   aims at: 2 cells here, then 4. Shorter = tighter
#   but twitchy. Longer = smoother but cuts corners.
# - steering limit = 0.3 radians per step (about 17
#   degrees). A real truck cannot swing its wheels all
#   the way in one instant either.
# - push = a steady shove of 0.2 cells north every step,
#   like a slope pushing the truck sideways. A SIMULATION
#   number, not a measured slope.
#
# What this does NOT do (stated limit, not hidden):
# - A simple steering rule, not a real controller. No
#   PID, no MPC, no Stanley - those belong to the control
#   engineer. This shows the ERROR, not a finished
#   controller. Speed is constant; a real truck slows
#   for turns, this follower does not.
# Wiser (Yard B, the paired site) is
# future work only - mentioned, not built, in this layer.

import math
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
START = (2, 10)   # T, the gate, enter lane
STOP = (14, 6)    # the open area, in front of B7
B7 = (14, 1)      # the open bay, on the dock face

# The follower's settings - all stated, all changeable.
SPEED = 1.0          # cells per step, constant
LOOK_AHEAD = 2       # cells ahead on the plan to aim at
STEER_LIMIT = 0.3    # radians per step (about 17 degrees)
PUSH = 0.2           # cells north per step (slope stand-in)

# The FROBI plan: the original draft's Scenario B route,
# PC parked, as cell middles. East along the top road,
# south down the east road, west into the open apron.
ROUTE_B = [(2, 10), (3, 10), (4, 10), (5, 10), (6, 10),
           (7, 10), (8, 10), (9, 10), (10, 10), (11, 10),
           (12, 10), (13, 10), (14, 10), (15, 10),
           (16, 10), (17, 9), (17, 8), (17, 7),
           (16, 6), (15, 6), (14, 6)]
PLAN_B = [(x + 0.5, y + 0.5) for x, y in ROUTE_B]
# --- CELL ---


def clamp_angle(angle):
    """Takes in: an angle in radians.
    Does: wraps it into -3.14..3.14, so the truck always
    turns the short way round, never the long way.
    Produces: the wrapped angle."""
    while angle > math.pi:
        angle -= 2 * math.pi
    while angle < -math.pi:
        angle += 2 * math.pi
    return angle


def turn_toward(current, desired, limit):
    """Takes in: the heading now, the heading wanted, and
    the steering limit.
    Does: turns toward the wanted heading, but no further
    than the limit in one step.
    Produces: the new heading."""
    change = clamp_angle(desired - current)
    if change > limit:
        change = limit
    if change < -limit:
        change = -limit
    return current + change


def dist_to_plan(x, y, waypoints):
    """Takes in: a position and the plan (a list of points).
    Does: for each straight piece of the plan, finds the
    closest point on it and measures the distance. Keeps
    the smallest distance.
    Produces: the tracking error at that position, in cells."""
    best = None
    for i in range(len(waypoints) - 1):
        ax, ay = waypoints[i]
        bx, by = waypoints[i + 1]
        dx, dy = bx - ax, by - ay
        length2 = dx * dx + dy * dy
        t = ((x - ax) * dx + (y - ay) * dy) / length2
        t = max(0.0, min(1.0, t))
        cx, cy = ax + t * dx, ay + t * dy
        d = math.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        if best is None or d < best:
            best = d
    return best


def nearest_waypoint(x, y, waypoints):
    """Takes in: a position and the plan.
    Does: finds which waypoint is closest.
    Produces: that waypoint's index number."""
    best_i = 0
    best_d = None
    for i, (wx, wy) in enumerate(waypoints):
        d = math.sqrt((x - wx) ** 2 + (y - wy) ** 2)
        if best_d is None or d < best_d:
            best_d = d
            best_i = i
    return best_i


def follow(waypoints, look_ahead=LOOK_AHEAD,
           steer_limit=STEER_LIMIT, push=PUSH,
           max_steps=25):
    """Takes in: the plan, a look-ahead, a steering limit,
    a push, and a step cap.
    Does: drives the follower along the plan. Each step:
    aim at the plan point look-ahead cells ahead, turn
    toward it (capped by the steering limit), drive 1
    cell, then take the push. Stops at the last waypoint
    or the step cap.
    Produces: (positions, errors) - one per step."""
    x, y = waypoints[0]
    heading = 0.0  # starts facing east
    positions = [(x, y)]
    errors = [0.0]
    for step in range(max_steps):
        i = nearest_waypoint(x, y, waypoints)
        target_i = min(i + look_ahead, len(waypoints) - 1)
        tx, ty = waypoints[target_i]
        desired = math.atan2(ty - y, tx - x)
        heading = turn_toward(heading, desired, steer_limit)
        x += SPEED * math.cos(heading)
        y += SPEED * math.sin(heading)
        y += push
        positions.append((x, y))
        errors.append(dist_to_plan(x, y, waypoints))
        gx, gy = waypoints[-1]
        if math.sqrt((x - gx) ** 2 + (y - gy) ** 2) < 0.6:
            break
    return positions, errors


def show_errors(name, errors, positions):
    """Takes in: a name, the error list, and positions.
    Does: prints the error each step, the biggest error
    and where it happened, and the final error.
    Produces: the printed table."""
    print(f"{name} - tracking error each step:")
    for i, e in enumerate(errors):
        print(f"  step {i:2d}: error {e:.2f} cells")
    worst = max(range(len(errors)), key=lambda k: errors[k])
    print(f"  Biggest error: {errors[worst]:.2f} cells, "
          f"at step {worst}")
    print(f"  Worst spot: {positions[worst]}")
    print(f"  Final error: {errors[-1]:.2f} cells")
    print(f"  Final spot: {positions[-1]}")


print("Setup done. Speed 1 cell/step, look-ahead 2, steer 0.3,")
print("push 0.2 north per step. All stated, all changeable.")
print("Plan: the FROBI Scenario B route, 20 steps, cost 208.")
# --- CELL ---


def draw_follow(waypoints, positions, errors, title):
    """Takes in: the plan, the follower's positions, the
    errors, and a title.
    Does: draws the plan as a blue line, the follower as
    red dots, the truck as an orange rectangle at the
    start and at the end, and a line from the worst spot
    back to the plan - that line IS the biggest error.
    Produces: the plot.
    """
    fig, ax = plt.subplots()
    px = [p[0] for p in waypoints]
    py = [p[1] for p in waypoints]
    ax.plot(px, py, "b-o", label="plan")
    fx = [p[0] for p in positions]
    fy = [p[1] for p in positions]
    ax.plot(fx, fy, "r.-", label="follower")
    for (cx, cy) in (waypoints[0], waypoints[-1]):
        ax.add_patch(
            plt.Rectangle((cx - 2, cy - 1), 4, 2,
                          facecolor="orange",
                          edgecolor="darkorange",
                          linewidth=2, alpha=0.5)
        )
    worst = max(range(len(errors)), key=lambda k: errors[k])
    wx, wy = positions[worst]
    best = None
    best_d = None
    for i in range(len(waypoints) - 1):
        ax_, ay_ = waypoints[i]
        bx, by = waypoints[i + 1]
        dx, dy = bx - ax_, by - ay_
        length2 = dx * dx + dy * dy
        t = ((wx - ax_) * dx + (wy - ay_) * dy) / length2
        t = max(0.0, min(1.0, t))
        cx, cy = ax_ + t * dx, ay_ + t * dy
        d = math.sqrt((wx - cx) ** 2 + (wy - cy) ** 2)
        if best_d is None or d < best_d:
            best_d = d
            best = (cx, cy)
    ax.plot([wx, best[0]], [wy, best[1]], "k--",
            label=f"biggest error: {errors[worst]:.2f} cells")
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.set_xticks(range(0, 21))
    ax.set_yticks(range(0, 13))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend()
    ax.set_title(title)
    plt.show()


# --- CELL ---
# Scenario A - look-ahead 2, the FROBI route, push on.
# Predict first: the push shoves the truck north 0.2
# every step, and the steering pulls it back. The plan
# turns south at the bend, then west into the apron.
# Where is the error biggest - on the straight, or at
# the turn? And does the follower reach STOP?
pos_2, err_2 = follow(PLAN_B, look_ahead=2)
show_errors("Look-ahead 2 - FROBI route, push on",
            err_2, pos_2)
draw_follow(PLAN_B, pos_2, err_2,
            "Look-ahead 2: plan (blue) vs follower (red)\n"
            "orange = truck at start and at STOP")
# --- CELL ---


# Scenario B - THE ONE CHANGE: look-ahead 2 to 4.
# Everything else is the same plan, the same push,
# the same step cap of 25 steps.
# Predict first: looking further ahead makes the
# follower smoother - or does it cut the corner at
# the bend and miss the turn south? Does the biggest
# error grow or shrink - and does it reach STOP?
pos_4, err_4 = follow(PLAN_B, look_ahead=4)
show_errors("Look-ahead 4 - FROBI route, push on",
            err_4, pos_4)
draw_follow(PLAN_B, pos_4, err_4,
            "Look-ahead 4: plan (blue) vs follower (red)\n"
            "orange = truck at start and at STOP")
# --- CELL ---


# The tracking checker - a second pair of eyes.
# It does NOT trust the reported errors. It measures
# each one again, from the positions and the plan, and
# compares. If any reported error is off by more than
# 0.01 cells, it says which step and by how much.
def check_tracking(plan, positions, reported):
    """Takes in: the plan, the follower's positions, and
    the reported errors.
    Does: measures every error again, independently, and
    compares it with the reported one.
    Produces: (True, 'OK') or (False, reason)."""
    if len(positions) != len(reported):
        return False, (
            f"{len(positions)} positions but "
            f"{len(reported)} reported errors"
        )
    for i, (x, y) in enumerate(positions):
        real = dist_to_plan(x, y, plan)
        if abs(real - reported[i]) > 0.01:
            return False, (
                f"step {i}: reported error {reported[i]:.2f}, "
                f"measured error {real:.2f}"
            )
    return True, "OK - every reported error matches the measure"


# Run the checker on both scenarios.
ok_2, msg_2 = check_tracking(PLAN_B, pos_2, err_2)
print(f"Look-ahead 2: tracking check "
      f"{'PASS' if ok_2 else 'FAIL'} - {msg_2}")
print("  (expect PASS - the errors were measured, not guessed)")
ok_4, msg_4 = check_tracking(PLAN_B, pos_4, err_4)
print(f"Look-ahead 4: tracking check "
      f"{'PASS' if ok_4 else 'FAIL'} - {msg_4}")
print("  (expect PASS - same measure, same plan)")

# The checker must also CATCH a wrong report. Take the
# look-ahead 2 errors and write 0.00 at the worst step -
# as if the truck claimed to be exactly on the plan
# when it was not.
fake_err = list(err_2)
worst_2 = max(range(len(err_2)), key=lambda k: err_2[k])
fake_err[worst_2] = 0.0
ok_f, msg_f = check_tracking(PLAN_B, pos_2, fake_err)
print(f"Doctored report: tracking check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the truck was off the plan at that")
print("  step, and the checker measured it.)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. Where is the biggest error with look-ahead 2 - and
#    why there? (Clue: look at the worst spot. Is it on
#    the straight east, or at the turn south at the
#    bend? What does the plan do there that the follower
#    cannot do in one step?)
# 2. With look-ahead 4, does the follower reach STOP -
#    and if not, what went wrong? (Clue: look at the
#    final spot and the final error. A longer look-ahead
#    aims further ahead - what does it cut?)
# 3. The error is a signal, not the problem. On the
#    FROBI route, is the problem the plan or the
#    following - and how would you tell? (Clue: the
#    checker proved the errors are real. What would you
#    change first - steer harder, look closer, or slow
#    down - and what would each one cost?)
# Then change one thing yourself and predict before you
# run it: set LOOK_AHEAD to 3 on the FROBI route. Is
# the biggest error closer to the look-ahead 2 number
# or the look-ahead 4 number - and does it reach STOP?
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. Layer 3 closes when you can explain, in")
print("your own words: why the error spikes at the turn -")
print("and how you would tell plan from following.")
