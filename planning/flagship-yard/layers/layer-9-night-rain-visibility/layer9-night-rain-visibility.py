# Layer 9 - Yard A - Night rain visibility
# A food distribution yard known to the driver.
# One quadrant, rough grid, 20 x 12. NOT to scale.
# B7 is approximate, not to scale - do not over-claim
# precision. The photos are the truth; the grid is
# the model.
#
# SEPARATE from the original Yard A draft and
# from Layers 1-7. Do not change them. This layer
# adds ONE thing only: what the driver can SEE -
# the yellow guide lines, at night, in the rain.
#
# GROUND TRUTH - his words and photos, Nov 11 night:
# - His words, driving in the rain: street light
#   height and angle and brightness, and rain, and
#   wetness of the road, and night, all affect
#   road line visibility. He barely saw the lines.
#   If the road lines were faded, even harder.
# - Photo _89: the Yard A walkway paint is FADED,
#   not fresh - a yellow line on wet concrete.
# - Photos _87 and _88: the yellow guide lines in
#   front of Bay 7, wet concrete, night.
# - The platooning note, same night: platooning
#   between two yards known to the driver
#   is best studied in bad weather - add
#   slippery roads and hydroplaning. That study
#   is future work, not this layer.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the start,
# with an arrow for the direction. Check the facing
# matches the direction of travel. Run the code and
# check the numbers before you send it. If I catch
# an error, fix it once and stop.
#
# The root, first: a guide line only guides if you
# can see it. In the day, with fresh paint, the
# follower sees the line every step and corrects
# every step. At night, in the rain, with faded
# paint, the follower sees the line only now and
# then - and between sightings it holds its last
# heading, while the push keeps shoving it east,
# toward B6. The error is not the problem. The
# problem is seeing too seldom to correct it.
#
# THE MODEL, stated plainly: one simulation number,
# "see every N steps", stands in for everything
# his words list - light height, light angle,
# light brightness, rain, wet road, night, faded
# paint. It is NOT measured. No light was measured,
# no line was measured. The number is a stand-in,
# and the layer says so. What IS measured is the
# error the follower ends up with under each
# setting - and the checker re-measures it.
#
# Plain words (Days 17-18 and Layer 4, reused):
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
#   push stands in for any sideways shove.
#
# What this does NOT do (stated limit, not hidden):
# - A simple steering rule, not a real controller. This
#   shows the ERROR, not a finished controller. Speed is
#   constant; a real driver slows and stops to check.
#   The trailer is not modelled - this is the tractor
#   line only, forward first, as in the trailer ruling.
#   Slippery roads and hydroplaning are future work -
#   the push here is steady, not a skid.

import math
import matplotlib
matplotlib.use("Agg")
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
# STOP to B7, as cell middles. Straight south, same x,
# between the yellow guide lines, x = 13 and x = 15.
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
                 look_ahead=LOOK_AHEAD, max_steps=25,
                 see_every=1):
    """Takes in: the plan, a push east, a steering limit,
    a look-ahead, a step cap, and how often the line
    is seen - every step is 1, every third step is 3.
    Does: drives the follower south along the plan. It
    starts facing south (-1.57 radians). On a step
    where it SEES the line, it aims at the plan point
    look-ahead cells ahead and turns toward it
    (capped). On a step where it does NOT see the
    line, it holds its last heading - no correction.
    Every step it drives 1 cell, then takes the push
    east. Stops at the last waypoint or the step cap.
    Produces: (positions, errors) - one per step."""
    x, y = waypoints[0]
    heading = -math.pi / 2  # starts facing south
    positions = [(x, y)]
    errors = [0.0]
    for step in range(max_steps):
        if step % see_every == 0:
            i = nearest_waypoint(x, y, waypoints)
            target_i = min(i + look_ahead,
                           len(waypoints) - 1)
            tx, ty = waypoints[target_i]
            desired = math.atan2(ty - y, tx - x)
            heading = turn_toward(heading, desired,
                                  steer_limit)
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
print("See-every-1: day, fresh paint. See-every-3: night,")
print("rain, faded paint. Push east is the sideways shove.")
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
# Scenario A - day, fresh paint, push 0.2 east.
# The follower sees the guide line every step and
# corrects every step. This is Layer 4's push-0.2
# run again - same setting, same answer. Predict
# first: does the error level off, and how far east
# does the follower end up?
pos_a, err_a = follow_south(BACKUP_PLAN, push_east=0.2,
                            see_every=1)
show_errors("A - day, fresh paint, see every step",
            err_a, pos_a)
draw_backup(BACKUP_PLAN, pos_a, err_a,
            "A - day, fresh paint: see every step\n"
            "black = B6 trailer, red = B7, gold = STOP")
# --- CELL ---


# Scenario B - night, rain, faded paint, push 0.2.
# THE ONE CHANGE: the follower sees the guide line
# only every third step. Between sightings it holds
# its heading - no correction - while the push
# keeps shoving it east, toward B6.
# Predict first: does the biggest error grow - and
# does the follower still end at B7, or does it run
# out of steps first?
pos_b, err_b = follow_south(BACKUP_PLAN, push_east=0.2,
                            see_every=3)
show_errors("B - night, rain, faded, see every 3rd",
            err_b, pos_b)
draw_backup(BACKUP_PLAN, pos_b, err_b,
            "B - night, rain, faded: see every 3rd step\n"
            "black = B6 trailer, red = B7, gold = STOP")
# --- CELL ---


# Scenario C - night, rain, faded paint, NO push.
# Same blindness as B - see every third step - but
# no sideways shove at all. Predict first: with
# nothing pushing it, does the follower stay on the
# line even when it cannot see it - or does the
# blindness alone make it drift? What does that say
# about what the real problem is - the push, the
# blindness, or the two together?
pos_c, err_c = follow_south(BACKUP_PLAN, push_east=0.0,
                            see_every=3)
show_errors("C - night, rain, faded, no push",
            err_c, pos_c)
draw_backup(BACKUP_PLAN, pos_c, err_c,
            "C - night, rain, faded, no push\n"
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
# 3. Reached: it checks the follower's final spot is
#    within 0.6 cells of B7's middle - close enough
#    to dock. Further than that, it did not arrive.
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


def check_reached(positions, goal_middle):
    """Takes in: the follower's positions, and B7's
    middle point.
    Does: measures how far the final spot is from
    B7's middle. Within 0.6 cells counts as arrived.
    Produces: (True, 'OK') or (False, reason)."""
    fx, fy = positions[-1]
    gx, gy = goal_middle
    dist = math.sqrt((fx - gx) ** 2 + (fy - gy) ** 2)
    if dist < 0.6:
        return True, f"OK - arrived, {dist:.2f} cells off"
    return False, (
        f"final spot {dist:.2f} cells from B7 - "
        "did not arrive, stop and replan"
    )


# Run the tracking checker on all three scenarios.
for name, pos, err in [
        ("A - day, fresh", pos_a, err_a),
        ("B - night, rain", pos_b, err_b),
        ("C - night, no push", pos_c, err_c)]:
    ok, msg = check_tracking(BACKUP_PLAN, pos, err)
    print(f"{name}: tracking check {'PASS' if ok else 'FAIL'}"
          f" - {msg}")

# Check each follower arrived at B7 - or did not.
for name, pos in [("A - day, fresh", pos_a),
                  ("B - night, rain", pos_b),
                  ("C - night, no push", pos_c)]:
    ok, msg = check_reached(pos, (14.5, 1.5))
    print(f"{name}: reached check {'PASS' if ok else 'FAIL'}"
          f" - {msg}")

# Check the ideal straight back-up cells.
ideal = [(14, y) for y in range(6, 0, -1)]
ok_s, msg_s = check_backup_straight(ideal, STOP, B7)
print(f"Ideal back-up: straight check "
      f"{'PASS' if ok_s else 'FAIL'} - {msg_s}")
print("  (expect PASS - same x, one cell south per step.)")

# The checker must also CATCH bad reports. Two fakes:
# 1. A doctored tracking report - 0.00 at the worst
#    step of the night-rain run (Scenario B).
fake_err = list(err_b)
worst_b = max(range(len(err_b)), key=lambda k: err_b[k])
fake_err[worst_b] = 0.0
ok_f, msg_f = check_tracking(BACKUP_PLAN, pos_b, fake_err)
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
# 1. Scenario B has the same push as Scenario A - 0.2
#    east. Why is its biggest error bigger - and how
#    much bigger? (Clue: count the steps between
#    sightings. What does the follower do on a step
#    where it cannot see the line?)
# 2. Scenario C has the same blindness as B - see every
#    third step - but no push. Why does it stay on the
#    line - and what does that say about the real
#    problem: is it the blindness, the push, or the
#    two together? (Clue: what pushes a real truck
#    sideways at night in the rain - and what does
#    the driver do about it?)
# 3. In Scenario B, the follower DID reach B7 - but
#    with a bigger error than in the day. How much
#    bigger - and what does that mean for docking
#    straight into the bay? (Clue: the biggest error
#    grew from 0.38 to 0.60. Where does the extra
#    error put the trailer - and who decides if that
#    is close enough?)
# 4. "See every N steps" is one number standing in for
#    light height, light angle, light brightness, rain,
#    wet road, night, and faded paint. Why is that a
#    model, not a measurement - and what would you have
#    to measure in the real yard to turn it into one?
#    (Clue: what did he actually see - and what did
#    he not measure?)
# Then change one thing yourself and predict before you
# run it: set see_every to 2 - the line seen every
# second step, with push 0.2. Is the biggest error
# closer to the day number or the night-rain number -
# and does the follower reach B7?
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. Layer 9 closes when you can explain, in")
print("your own words: why a line you cannot see cannot")
print("guide you - and why stopping beats guessing.")
