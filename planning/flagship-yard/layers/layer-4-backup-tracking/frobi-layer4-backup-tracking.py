# FROBI Layer 4 - Back-up tracking
# Yard A - a site known to the driver; real business name and street address removed.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# B7 is approximate, not to scale - do not over-claim
# precision. The photo is the truth; the grid is
# the model.
#
# SEPARATE from the original FROBI draft. Do not
# change the original. This layer adds ONE thing only:
# the back-up, followed. The original draft's back-up
# is a straight line south, 5 steps, STOP (14, 6) to
# B7 (14, 1), 90 degrees, no angle, no drift. Here a
# follower tries to drive that straight line backwards,
# while a push shoves it sideways - east, toward B6.
#
# STANDING RULE (his, Nov 9): read the exercise first.
# Draw the truck as a rectangle at the start, with an
# arrow for the direction. Check the facing matches the
# direction of travel. Run the code and check the numbers
# before you send it. If I catch an error, fix it once
# and stop.
#
# The root, first: a straight back is a promise too.
# The Nov 11 lesson was: straight but on an angle is
# still drift. Here the drift is a number: how far east
# the follower ends up, and how big the error gets.
# A small drift toward B6 is a warning. A big drift
# is a hit. The job is the same as forward tracking:
# find the WHY, then adjust or stop and replan.
#
# Plain words (Days 17-18, reused):
# - tracking error = how far the truck is from the
#   planned line, in cells. A signal, not the problem.
# - speed = 1 cell per step, CONSTANT. Stated, not hidden.
# - look-ahead = 2 cells ahead on the line to aim at.
# - steering limit = 0.3 radians per step (about 17
#   degrees). A real truck cannot swing its wheels all
#   the way in one instant either.
# - push = a steady shove east every step, toward the
#   B6 trailer. A SIMULATION number, not a measured
#   slope or wind. The real yard is level here - this
#   push stands in for any sideways shove, and it is
#   stated as such.
#
# What this does NOT do (stated limit, not hidden):
# - A simple steering rule, not a real controller. This
#   shows the ERROR, not a finished controller. Speed is
#   constant; a real driver slows and stops to check.
#   The trailer is not modelled - this is the tractor
#   line only, forward first, as in the trailer ruling.
# Wiser (Yard B, the paired site) is
# future work only - mentioned, not built, in this layer.

import math
import matplotlib.pyplot as plt

YARD_WIDTH = 20
YARD_HEIGHT = 12
START = (2, 10)   # T, the gate, enter lane
STOP = (14, 6)    # the open area, in front of B7
B7 = (14, 1)      # the open bay, on the dock face
B6_X = 16         # the B6 trailer's bay is east of B7

# The follower's settings - all stated, all changeable.
SPEED = 1.0          # cells per step, constant
LOOK_AHEAD = 2       # cells ahead on the line to aim at
STEER_LIMIT = 0.3    # radians per step (about 17 degrees)

# The back-up plan: the original draft's straight line,
# STOP to B7, as cell middles. Straight south, same x.
BACKUP_PLAN = [(14.5, y + 0.5) for y in range(6, 0, -1)]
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


def follow_south(waypoints, push_east=0.0,
                 steer_limit=STEER_LIMIT,
                 look_ahead=LOOK_AHEAD, max_steps=25):
    """Takes in: the plan, a push east, a steering limit,
    a look-ahead, and a step cap.
    Does: drives the follower south along the plan. It
    starts facing south (-1.57 radians). Each step: aim
    at the plan point look-ahead cells ahead, turn toward
    it (capped), drive 1 cell, then take the push east.
    Stops at the last waypoint or the step cap.
    Produces: (positions, errors) - one per step."""
    x, y = waypoints[0]
    heading = -math.pi / 2  # starts facing south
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
        x += push_east
        positions.append((x, y))
        errors.append(dist_to_plan(x, y, waypoints))
        gx, gy = waypoints[-1]
        if math.sqrt((x - gx) ** 2 + (y - gy) ** 2) < 0.6:
            break
    return positions, errors


def show_errors(name, errors, positions):
    """Takes in: a name, the error list, and positions.
    Does: prints the error each step, the biggest error
    and where it happened, the final error, and how far
    east the follower ended up - toward B6.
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
    print(f"  Drift east: {positions[-1][0] - 14.5:.2f} cells "
          f"toward B6 (B6 bay is at x={B6_X})")


print("Setup done. Speed 1 cell/step, look-ahead 2, steer 0.3.")
print("Plan: straight south, STOP (14, 6) to B7 (14, 1).")
print("Push east is the sideways shove, toward B6.")
# --- CELL ---


def draw_backup(waypoints, positions, errors, title):
    """Takes in: the plan, the follower's positions, the
    errors, and a title.
    Does: draws the plan as a blue line south, the follower
    as red dots, the B6 trailer as a black cell to the east,
    B7 red, STOP yellow, and a line from the worst spot
    back to the plan - that line IS the biggest error.
    Produces: the plot.
    """
    fig, ax = plt.subplots()
    px = [p[0] for p in waypoints]
    py = [p[1] for p in waypoints]
    ax.plot(px, py, "b-o", label="plan: straight south")
    fx = [p[0] for p in positions]
    fy = [p[1] for p in positions]
    ax.plot(fx, fy, "r.-", label="follower")
    ax.add_patch(
        plt.Rectangle((16, 1), 1, 1, facecolor="black")
    )
    ax.add_patch(
        plt.Rectangle((14, 1), 1, 1, facecolor="red")
    )
    ax.add_patch(
        plt.Rectangle((14, 6), 1, 1, facecolor="gold")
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
    ax.set_xlim(12, 19)
    ax.set_ylim(0, 8)
    ax.set_xticks(range(12, 20))
    ax.set_yticks(range(0, 9))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend(fontsize=9)
    ax.set_title(title)
    plt.show()


# --- CELL ---
# Scenario A - no push. The clean straight back.
# Predict first: with no sideways shove, does the
# follower stay on the line - and end exactly at B7?
pos_0, err_0 = follow_south(BACKUP_PLAN, push_east=0.0)
show_errors("Push 0.0 - clean straight back",
            err_0, pos_0)
draw_backup(BACKUP_PLAN, pos_0, err_0,
            "Push 0.0: straight back, no drift\n"
            "black = B6 trailer, red = B7, gold = STOP")
# --- CELL ---


# Scenario B - push east 0.2, toward B6.
# Predict first: the shove pushes the follower east
# 0.2 every step, and the steering pulls it back.
# Does the error level off, or grow - and how far
# east does it end up? Is that close to B6?
pos_2, err_2 = follow_south(BACKUP_PLAN, push_east=0.2)
show_errors("Push 0.2 east - drift toward B6",
            err_2, pos_2)
draw_backup(BACKUP_PLAN, pos_2, err_2,
            "Push 0.2 east: drift toward B6\n"
            "black = B6 trailer, red = B7, gold = STOP")
# --- CELL ---


# Scenario C - push east 0.4, toward B6, harder.
# Predict first: twice the shove. Does the biggest
# error double too - or does the steering catch some
# of it? And does the follower still end at B7?
pos_4, err_4 = follow_south(BACKUP_PLAN, push_east=0.4)
show_errors("Push 0.4 east - harder drift toward B6",
            err_4, pos_4)
draw_backup(BACKUP_PLAN, pos_4, err_4,
            "Push 0.4 east: harder drift toward B6\n"
            "black = B6 trailer, red = B7, gold = STOP")
# --- CELL ---


# The checker - a second pair of eyes, twice over.
# 1. Tracking: it measures every error again, from the
#    positions and the plan, and compares. If any
#    reported error is off by more than 0.01 cells, it
#    says which step and by how much.
# 2. Straight: it checks the ideal back-up cells -
#    STOP to B7, same x, one cell south per step, ends
#    at B7. A sideways step is drift, and it fails.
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


def check_backup_straight(backup_cells, stop, b7):
    """Takes in: the back-up cells, STOP, and B7.
    Does: checks the line starts at STOP, ends at B7,
    stays on the same x, moves one cell south per step.
    Produces: (True, 'OK') or (False, reason)."""
    if not backup_cells:
        return False, "no back-up to check"
    if backup_cells[0] != stop:
        return False, f"starts at {backup_cells[0]}, not {stop}"
    if backup_cells[-1] != b7:
        return False, f"ends at {backup_cells[-1]}, not {b7}"
    for i in range(1, len(backup_cells)):
        px, py = backup_cells[i - 1]
        x, y = backup_cells[i]
        if x != px:
            return False, (
                f"step {i} moves sideways to x={x} - "
                "that is drift, not a straight back"
            )
        if y != py - 1:
            return False, f"step {i} is not one cell south"
    return True, (
        f"OK - straight back, {len(backup_cells) - 1} steps, "
        "no angle, no drift"
    )


# Run the tracking checker on all three scenarios.
for name, pos, err in [
        ("Push 0.0", pos_0, err_0),
        ("Push 0.2", pos_2, err_2),
        ("Push 0.4", pos_4, err_4)]:
    ok, msg = check_tracking(BACKUP_PLAN, pos, err)
    print(f"{name}: tracking check {'PASS' if ok else 'FAIL'}"
          f" - {msg}")

# Check the ideal straight back-up cells.
ideal = [(14, y) for y in range(6, 0, -1)]
ok_s, msg_s = check_backup_straight(ideal, STOP, B7)
print(f"Ideal back-up: straight check "
      f"{'PASS' if ok_s else 'FAIL'} - {msg_s}")
print("  (expect PASS - same x, one cell south per step.)")

# The checker must also CATCH bad reports. Two fakes:
# 1. A doctored tracking report - 0.00 at the worst
#    step of the push-0.2 run.
fake_err = list(err_2)
worst_2 = max(range(len(err_2)), key=lambda k: err_2[k])
fake_err[worst_2] = 0.0
ok_f, msg_f = check_tracking(BACKUP_PLAN, pos_2, fake_err)
print(f"Doctored report: tracking check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the follower was off the line at")
print("  that step, and the checker measured it.)")
# 2. An angled back-up - the Nov 11 tracking error.
fake_back = [(14, 6), (14, 5), (14, 4),
             (15, 3), (15, 2), (15, 1)]
ok_a, msg_a = check_backup_straight(fake_back, STOP, B7)
print(f"Angled back-up: straight check "
      f"{'PASS' if ok_a else 'FAIL'} - {msg_a}")
print("  (expect FAIL - the sideways step is drift, and it")
print("  ends at (15, 1), not B7 (14, 1).)")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. With push 0.2, how far east does the follower end
#    up - and is that close to B6? (Clue: look at the
#    drift east, and where the B6 bay sits at x=16.
#    How much room is left?)
# 2. With push 0.4, does the biggest error double - and
#    why, or why not? (Clue: the steering pulls back
#    every step. What does the steering limit stop it
#    from doing in one step?)
# 3. In the real yard, what would you do if the error
#    kept growing on a back-up - keep going, or stop?
#    (Clue: the yard rule from Nov 11 is "stop when
#    unsure". What does the error have to do before
#    you stop - and who decides?)
# Then change one thing yourself and predict before you
# run it: set the push east to 0.3. Is the biggest
# error closer to the 0.2 number or the 0.4 number -
# and how far east does it end up?
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. Layer 4 closes when you can explain, in")
print("your own words: how much drift is a warning - and")
print("how much drift means stop, not keep going.")
