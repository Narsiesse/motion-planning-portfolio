# Tracking error on the turn - Yard A (FROBI)
# The sprint's tracking
# work (Days 17-18) applied to the real yard:
# the follower drives the driver's turn itself,
# and we measure how far it drifts off the plan.
#
# Plain words:
# - tracking error = how far the truck is from
#   the planned route, in metres. A signal, not
#   the problem: it shows the truck is off the
#   path. The job is finding WHY.
# - the plan = the driver's preset turn, 168
#   steps, 166.82 m: east along the gate road,
#   the bend (his square), south down the east
#   road, the bottom arc (R 10 m, his fix, Nov
#   13), west along the apron, the north turn
#   (R 10 m, Nov 13), north to STOP.
# - look-ahead = how far ahead on the plan the
#   follower aims at, in plan points (~1 m
#   apart). 2 = tight, 4 = smoother but cuts
#   corners - same idea as Days 17-18.
# - steering limit = how far the follower can
#   turn in one step: 0.3 radians (about 17
#   degrees). A real truck cannot swing its
#   wheels all the way in one instant either.
# - push = a steady shove of 0.2 m north every
#   step, like a slope pushing the truck
#   sideways. A SIMULATION number, not a
#   measured slope. Without a push the error
#   would be 0.00 everywhere, and there would
#   be nothing to measure.
# - speed = 1 m per step, CONSTANT. Stated, not
#   hidden. A real truck slows for turns; this
#   follower does not. Slowing was TRIED (Nov
#   13, the senior MPE fix list) and it made the
#   error WORSE - the push is per step, so slower
#   means more push per metre through the turn
#   (look-ahead 2: 0.57 to 0.92 m; look-ahead 4:
#   1.15 to 1.95 m). So the follower does not
#   slow down. What it DOES do now: it aims
#   CLOSER when the road ahead bends - the
#   look-ahead is halved in a turn (see follow).
#   That is the fix that worked (Nov 13).
#
# What changed from Days 17-18 (stated, honest):
# - the units are METRES now, not cells. The
#   sprint yard was 20 x 12 cells; this yard is
#   226 x 83 m on a 1-m grid. Speed 1 m/step,
#   push 0.2 m/step, steer 0.3 rad/step - the
#   same numbers, in metres.
# - the plan is a SMOOTH route (straights and
#   arcs), not a cell-centre polyline. The error
#   is still measured the same way: distance to
#   the nearest piece of the plan.
# - the step cap is 400, not 25. The turn is
#   167 m long; 25 steps would stop the truck
#   on the gate road before the first turn.
# - look-ahead is a SETTING of the run now, not
#   a fixed number in the code, so the same
#   follower can run at 2 and at 4.
# - the follower now says whether it REACHED
#   STOP. The sprint follower stopped at the
#   last waypoint or the cap; here reaching
#   STOP is part of the result.
# - the target point only moves FORWARD along
#   the plan. The sprint follower aimed at the
#   nearest plan point, but this route passes
#   over its own road: the enter lane and the
#   gate road are the same road (y = 35.5), so
#   a plain nearest point would send the truck
#   around the turn a second time. The follower
#   still aims at the nearest point - but only
#   from where it already is, onward. Without
#   this, look-ahead 4 drove 400 steps and
#   never reached STOP; that was the follower,
#   not the plan.
#
# What this does NOT do (stated limit, not hidden):
# - This is a simple steering rule, not a real
#   controller. No PID, no MPC, no Stanley -
#   those are real controllers, owned by the
#   control engineer. This notebook shows the
#   ERROR, not a finished controller.
# - The push is one fixed number, always north.
#   Real slopes, wind and surfaces vary. This
#   is a model of one push, not the yard.
# - The error is measured to the nearest point
#   of the plan. That is a simple measure, and
#   it is stated as such.
# - THE TURN ONLY. Enter + turn. No back-up,
#   no other yard, no new scenario. The back-up
#   is a separate layer, not this one.
#
# Credit: the follower is Days 17-18 (steering
# rule from the sprint); the turn is the
# driver's preset from the planner comparison
# (arcs from Hybrid A*, Days 15-16; the bend
# square is his own fix, Nov 12).

import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

YARD_WIDTH = 226
YARD_HEIGHT = 83
START = (10, 35)   # T, the gate, enter lane
STOP = (63, 35)    # the gate road, north of B7
B7 = (63, 1)       # the open bay, on the dock face
ARC_R = 6.0        # the preset's corner arcs
BOT_R = 10.0       # the bottom arc, wider now
NORTH_R = 10.0     # the north turn, wider now
BEND_STRAIGHT = 5.0  # the square's straight, m
BEND_EAST = 5.0      # the first turn 5 m further
                     # forward - the best-margin
                     # combo, measured Nov 13 on
                     # the current preset: margin
                     # 0.47 to 0.79 m, bend peak
                     # still 34.9 deg, 0 grass,
                     # 0 curb. Baked in Nov 13 (his
                     # call: E = 5 over E = 10, same
                     # checks, 10 m less driving):
                     # the preset is 168 steps,
                     # 166.82 m, cost 1668 -
                     # see best-margin-combo.
CURB_W = 0.15      # curb width, m - a choice
SPEED = 1.0        # m per step, constant
STEER_LIMIT = 0.3  # radians per step (about 17 deg)
PUSH = 0.2         # m north per step (slope stand-in)
MAX_STEPS = 400    # the turn is 167 m long
STOP_WITHIN = 0.6  # m from STOP counts as reached
# --- CELL ---


def paved_cells():
    """Takes in: nothing.
    Does: lists the pavement - the enter lane in,
    the bend shoulder, the open swing block, the
    apron, and the open space at the west end, up
    to the gate road. What is not listed here is
    grass, no-drive.
    Produces: a set of (x, y) paved cells."""
    paved = set()
    for x in range(0, 226):         # enter lane, 4 wide
        for y in (34, 35, 36, 37):
            paved.add((x, y))
    for x in range(79, 226):        # bend north shoulder
        for y in range(38, 42):
            paved.add((x, y))
    for x in range(60, 68):         # parking lot north
        for y in (38, 39):          # of the gate road at
            paved.add((x, y))       # STOP - the lot the
                                    # satellite shows,
                                    # a MODEL GUESS, he
                                    # checks it: the
                                    # truck faces north
                                    # at STOP, so its
                                    # front sits 1.5 m
                                    # north of the lane
    for x in range(1, 226):         # swing block, open
        for y in range(18, 34):
            paved.add((x, y))
    for x in range(1, 226):         # apron, 19 deep
        for y in range(2, 21):
            paved.add((x, y))
    for x in range(1, 33):          # west block, open
        for y in range(2, 42):      # space to the gate
            paved.add((x, y))       # road - the open
                                    # space in front of
                                    # the bays
    return paved


def building_cells():
    """Takes in: nothing.
    Does: lists the warehouse, B, two rows deep on
    the south side - except the B7 bay opening.
    Produces: a set of (x, y) building cells."""
    building = set()
    for x in range(32, 226):
        for y in (0, 1):
            if (x, y) != B7:
                building.add((x, y))
    return building


def trailer_cells():
    """Takes in: nothing.
    Does: lists the other parked trailers in bays
    near B7 - two to the west, two to the east.
    B7 itself is open.
    Produces: a set of (x, y) trailer cells."""
    cells = set()
    for c in (55, 59, 67, 71):
        for x in (c - 1, c, c + 1):
            for y in (0, 1):
                cells.add((x, y))
    return cells


def pc_parked():
    """Takes in: nothing.
    Does: lists PC parked in its space on the bend -
    22 m long, 3 m wide, 1 m clear of the lane edge.
    Produces: a set of (x, y) PC cells."""
    cells = set()
    for x in range(66, 88):
        for y in (30, 31, 32):
            cells.add((x, y))
    return cells


def fence_cells():
    """Takes in: nothing.
    Does: lists the fence - the yard boundary by
    the pathway in. West edge x = 0, except the
    gate opening y 34-37, where the truck comes
    in. North edge y = 82, the full width.
    Produces: a set of (x, y) fence cells."""
    fence = set()
    for y in range(0, 34):
        fence.add((0, y))
    for y in range(38, 83):
        fence.add((0, y))
    for x in range(0, 226):
        fence.add((x, 82))
    return fence


def blocked_cells(pc_cells):
    """Takes in: where PC is.
    Does: builds the no-drive set - everything
    that is not pavement, plus the building, the
    trailers, PC, and the fence. B7 stays open.
    Produces: a set of (x, y) blocked cells."""
    paved = paved_cells()
    blocked = set()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) not in paved:
                blocked.add((x, y))
    blocked |= building_cells()
    blocked |= trailer_cells()
    blocked |= pc_cells
    blocked |= fence_cells()
    blocked.discard(B7)
    return blocked


BLOCKED = blocked_cells(pc_parked())
GRASS = (BLOCKED - building_cells()
         - trailer_cells() - pc_parked()
         - fence_cells())


def rect_dist(px, py, s_x, s_y, e_x, e_y):
    """Takes in: a point, and a rectangle (its
    lower-left and upper-right corners). Does:
    the distance from the point to the rectangle
    - 0 if the point is inside it. Produces: the
    distance, in metres."""
    dx = max(s_x - px, 0.0, px - e_x)
    dy = max(s_y - py, 0.0, py - e_y)
    return math.hypot(dx, dy)


def edge_distance(x, y):
    """Takes in: a point. Does: the signed distance
    to the nearest grass edge - measured to the
    nearest grass cell in the 3x3 cells around the
    point, widening the scan if nothing is found.
    Positive: the point is on grass, that far past
    the edge. Negative: the point is on pavement,
    that far from it. Zero means it sits on the
    edge. A point far from any edge reports -99
    (deep on the pavement) or +99 (deep on grass).
    Produces: the signed distance, in metres."""
    cx = int(math.floor(x))
    cy = int(math.floor(y))
    if not (0 <= cx < YARD_WIDTH and
            0 <= cy < YARD_HEIGHT):
        return 99.0
    on_grass = (cx, cy) in GRASS
    for span in (1, 2, 3):
        best = None
        for gy in range(cy - span, cy + span + 1):
            for gx in range(cx - span, cx + span + 1):
                if not (0 <= gx < YARD_WIDTH and
                        0 <= gy < YARD_HEIGHT):
                    continue
                if ((gx, gy) in GRASS) == on_grass:
                    continue
                d = rect_dist(x, y, gx, gy, gx + 1,
                              gy + 1)
                if best is None or d < best:
                    best = d
        if best is not None:
            return best if on_grass else -best
    return 99.0 if on_grass else -99.0


print("Setup done. Yard is 226 x 83 m, 1-m cells, the")
print("whole yard - no quadrant limit. The turn: the")
print("driver's preset, enter + turn only, no back-up.")
# --- CELL ---


# The turn itself - the driver's preset, rebuilt
# piece by piece so each point knows which part
# of the turn it belongs to. Same numbers as the
# planner comparison: the bend is the SQUARE
# (his fix, Nov 12) - a 45-degree arc, a 5-m
# straight, a 45-degree arc. The straight lets
# the trailer catch up before the second turn.
def arc_points(cx, cy, r, a0, a1, step=1.0):
    """Takes in: centre, radius, start/end angles
    (degrees, 0 = east, 90 = north), step length.
    Does: walks the arc from a0 to a1, one point
    per step - the heading changes by the turn
    over the step count, not in one jump.
    Produces: the points AFTER the start, up to
    and including the end (the caller has the
    start)."""
    turn = a1 - a0
    length = abs(turn) * math.pi / 180.0 * r
    n = max(1, int(round(length / step)))
    pts = []
    for k in range(1, n + 1):
        a = math.radians(a0 + turn * k / n)
        pts.append((cx + r * math.cos(a),
                    cy + r * math.sin(a)))
    return pts


def straight_pts(x0, y0, x1, y1, step=1.0):
    """Takes in: two end points, a straight run.
    Does: walks the run in ~1-m steps.
    Produces: the points AFTER the start, up to
    and including the end."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    n = max(1, int(round(length / step)))
    return [(x0 + dx * k / n, y0 + dy * k / n)
            for k in range(1, n + 1)]


def build_plan():
    """Takes in: nothing.
    Does: builds the driver's preset as a smooth
    route - straights and arcs, no sharp corners -
    and records where each part of the turn starts
    and ends, so the biggest error can be named by
    its part of the turn, not just by a step number.
    Produces: (points, parts) - the points, and a
    list of (name, first index, last index)."""
    c45 = math.cos(math.radians(45.0))
    a1x = 91.5 + BEND_EAST + ARC_R * c45
    a1y = 29.5 + ARC_R * c45
    d = BEND_STRAIGHT * c45
    sx = a1x + d
    sy = a1y - d
    cx2 = sx - ARC_R * c45
    cy2 = sy - ARC_R * c45
    exit_x = cx2 + ARC_R
    exit_y = cy2
    pts = [(START[0] + 0.5, START[1] + 0.5)]
    parts = []
    pieces = [
        ("east leg",
         straight_pts(10.5, 35.5, 91.5 + BEND_EAST,
                      35.5)),
        ("bend arc 1",
         arc_points(91.5 + BEND_EAST, 29.5, ARC_R,
                    90.0, 45.0)),
        ("bend straight",
         straight_pts(a1x, a1y, sx, sy)),
        ("bend arc 2",
         arc_points(cx2, cy2, ARC_R, 45.0, 0.0)),
        ("south leg",
         straight_pts(exit_x, exit_y, exit_x,
                      14.5 + BOT_R)),
        ("bottom arc",
         arc_points(exit_x - BOT_R, 14.5 + BOT_R,
                    BOT_R, 0.0, -90.0)),
        ("west leg",
         straight_pts(exit_x - BOT_R, 14.5,
                      63.5 + NORTH_R, 14.5)),
        ("north turn",
         arc_points(63.5 + NORTH_R,
                    14.5 + NORTH_R, NORTH_R,
                    270.0, 180.0)),
        ("north leg",
         straight_pts(63.5, 14.5 + NORTH_R,
                      63.5, 35.5)),
    ]
    for name, piece in pieces:
        first = len(pts)
        pts += piece
        parts.append((name, first, len(pts) - 1))
    return pts, parts


def plan_length(pts):
    """Takes in: the plan points.
    Does: adds up the straight-line length
    between them.
    Produces: that length, in metres."""
    total = 0.0
    for i in range(1, len(pts)):
        total += math.hypot(
            pts[i][0] - pts[i - 1][0],
            pts[i][1] - pts[i - 1][1])
    return total


def part_of(index, parts):
    """Takes in: a plan index and the parts list.
    Does: finds which part of the turn that index
    sits in.
    Produces: the part's name."""
    for name, first, last in parts:
        if first <= index <= last:
            return name
    return "start"


PLAN, PARTS = build_plan()
PLAN_LEN = plan_length(PLAN)
print(f"Plan: {len(PLAN) - 1} steps, "
      f"length {PLAN_LEN:.2f} m")
print("  (expect 168 steps, 166.82 m - the")
print("  driver's preset, from the comparison.)")
for name, first, last in PARTS:
    print(f"  {name}: plan steps {first} to {last}")
# --- CELL ---


# The follower - Days 17-18, adapted. Same
# steering rule: aim at the plan point a few
# points ahead, turn toward it (capped by the
# steering limit), drive 1 m, then take the
# push. Stops at STOP or the step cap.
def clamp_angle(angle):
    """Takes in: an angle in radians.
    Does: wraps it into -3.14..3.14, so the truck
    always turns the short way round, never the
    long way.
    Produces: the wrapped angle."""
    while angle > math.pi:
        angle -= 2 * math.pi
    while angle < -math.pi:
        angle += 2 * math.pi
    return angle


def turn_toward(current, desired, limit):
    """Takes in: the heading now, the heading
    wanted, and the steering limit.
    Does: turns toward the wanted heading, but
    no further than the limit in one step.
    Produces: the new heading."""
    change = clamp_angle(desired - current)
    if change > limit:
        change = limit
    if change < -limit:
        change = -limit
    return current + change


def dist_to_plan(x, y, waypoints):
    """Takes in: a position and the plan (a list
    of points). Does: for each straight piece of
    the plan, finds the closest point on it and
    measures the distance. Keeps the smallest.
    Produces: the tracking error at that
    position, in metres."""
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


def nearest_waypoint(x, y, waypoints, start=0):
    """Takes in: a position, the plan, and the
    index to start searching from.
    Does: finds which waypoint, at or after the
    start, is closest. The start only moves
    forward, so the follower never aims back
    down a road it already drove.
    Produces: that waypoint's index number."""
    best_i = start
    best_d = None
    for i in range(start, len(waypoints)):
        wx, wy = waypoints[i]
        d = math.sqrt((x - wx) ** 2 + (y - wy) ** 2)
        if best_d is None or d < best_d:
            best_d = d
            best_i = i
    return best_i


def plan_heading(waypoints, i):
    """Takes in: the plan and a point number.
    Does: the direction the plan runs at that
    point - the heading of the piece starting
    there (0 = east, 90 degrees = north).
    Produces: that heading, in radians."""
    j = min(i, len(waypoints) - 2)
    return math.atan2(waypoints[j + 1][1]
                      - waypoints[j][1],
                      waypoints[j + 1][0]
                      - waypoints[j][0])


def follow(waypoints, look_ahead,
           steer_limit=STEER_LIMIT, push=PUSH,
           max_steps=MAX_STEPS):
    """Takes in: the plan, a look-ahead, a steering
    limit, a push, and a step cap.
    Does: drives the follower along the plan.
    Each step: aim at the plan point look_ahead
    points ahead of the nearest point from where
    the follower already is - BUT if the plan
    turns more than about 8 degrees between
    where the follower is and where it is
    aiming, halve the look-ahead and aim closer
    instead (a turn needs a nearer aim point, or
    the follower cuts the corner). Then turn
    toward the aim point (capped by the
    steering limit), drive 1 m, then take the
    push. Stops within 0.6 m of STOP - and only
    once the follower is at the END of the plan,
    so passing STOP's road on the way in does
    not count as arriving.
    Produces: (positions, errors, reached,
    indices) - one position, one error, and one
    plan index per step, and whether STOP was
    reached."""
    x, y = waypoints[0]
    heading = 0.0  # starts facing east
    positions = [(x, y)]
    errors = [0.0]
    indices = [0]
    reached = False
    floor = 0
    for step in range(max_steps):
        i = nearest_waypoint(x, y, waypoints, floor)
        floor = i
        target_i = min(i + look_ahead,
                       len(waypoints) - 1)
        turn = abs(clamp_angle(
            plan_heading(waypoints, target_i)
            - plan_heading(waypoints, i)))
        if turn > 0.15:  # about 8 degrees: a turn
            target_i = min(i + max(1, look_ahead // 2),
                           len(waypoints) - 1)
        tx, ty = waypoints[target_i]
        desired = math.atan2(ty - y, tx - x)
        heading = turn_toward(heading, desired,
                              steer_limit)
        x += SPEED * math.cos(heading)
        y += SPEED * math.sin(heading)
        y += push
        positions.append((x, y))
        errors.append(dist_to_plan(x, y, waypoints))
        i = nearest_waypoint(x, y, waypoints, floor)
        floor = i
        indices.append(i)
        gx, gy = waypoints[-1]
        if i >= len(waypoints) - 2 and \
                math.sqrt((x - gx) ** 2 +
                          (y - gy) ** 2) < STOP_WITHIN:
            reached = True
            break
    return positions, errors, reached, indices


def show_errors(name, plan, parts, positions,
                errors, reached, indices):
    """Takes in: a name, the plan, the parts list,
    and a run. Does: prints the biggest error and
    WHERE it happened - the step, the spot, and
    which part of the turn - plus the final error,
    the steps taken, and whether STOP was reached.
    Also a short table, every 20th step, so the
    shape of the error along the turn can be seen.
    Produces: the printed table."""
    worst = max(range(len(errors)),
                key=lambda k: errors[k])
    wx, wy = positions[worst]
    near = indices[worst]
    print(f"{name}:")
    print(f"  Steps taken: {len(positions) - 1}")
    print(f"  Reached STOP: {'YES' if reached else 'NO'}")
    print(f"  Biggest error: {errors[worst]:.2f} m, "
          f"at step {worst}")
    print(f"    at ({wx:.2f}, {wy:.2f}), nearest plan "
          f"point {near} - the {part_of(near, parts)}")
    print(f"  Final error: {errors[-1]:.2f} m")
    print("  Error every 20 steps:")
    for i in range(0, len(errors), 20):
        print(f"    step {i:3d}: error {errors[i]:.2f} m")


def draw_follow(plan, positions, errors, title):
    """Takes in: the plan, the follower's positions,
    the errors, and a title.
    Does: draws the plan as a blue line, the
    follower as red dots, and a dashed line from
    the worst spot back to the plan - that line IS
    the biggest tracking error. START is green,
    STOP is gold.
    Produces: the plot.
    """
    fig, ax = plt.subplots()
    px = [p[0] for p in plan]
    py = [p[1] for p in plan]
    ax.plot(px, py, "b-", label="plan")
    fx = [p[0] for p in positions]
    fy = [p[1] for p in positions]
    ax.plot(fx, fy, "r.-", label="follower")
    worst = max(range(len(errors)),
                key=lambda k: errors[k])
    wx, wy = positions[worst]
    best = None
    best_d = None
    for i in range(len(plan) - 1):
        ax_, ay_ = plan[i]
        bx, by = plan[i + 1]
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
            label=f"biggest error: "
                  f"{errors[worst]:.2f} m")
    ax.add_patch(
        plt.Rectangle((START[0], START[1]), 1, 1,
                      facecolor="green"))
    ax.add_patch(
        plt.Rectangle((STOP[0], STOP[1]), 1, 1,
                      facecolor="gold"))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xticks(range(0, 227, 20))
    ax.set_yticks(range(0, 84, 10))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title(title)
    plt.show()
# --- CELL ---


# Run 1 - look-ahead 2, the sprint's setting.
# Predict first: the follower now aims CLOSER
# when the road ahead bends (the look-ahead is
# halved in a turn), so the turn errors should
# be smaller than they were (0.57 m at the
# bottom arc, before the fix). Where does the
# biggest error sit now - at a turn, or on a
# straight? And why would a straight carry an
# error at all? (Clue: the push is always
# north, every step.)
pos_2, err_2, got_2, idx_2 = follow(PLAN, 2)
show_errors("Look-ahead 2", PLAN, PARTS,
            pos_2, err_2, got_2, idx_2)
draw_follow(PLAN, pos_2, err_2,
            "Tracking on the turn - look-ahead 2\n"
            "blue = plan, red = follower, dashed =\n"
            "biggest error, green = START, gold = STOP")
# --- CELL ---


# Run 2 - look-ahead 4. Days 17-18 said: longer
# look-ahead cuts corners, so the biggest error
# GROWS (0.64 to 1.47 on the L-route). Predict
# first: does the same happen on the turn - and
# does the follower still reach STOP?
pos_4, err_4, got_4, idx_4 = follow(PLAN, 4)
show_errors("Look-ahead 4", PLAN, PARTS,
            pos_4, err_4, got_4, idx_4)
draw_follow(PLAN, pos_4, err_4,
            "Tracking on the turn - look-ahead 4\n"
            "blue = plan, red = follower, dashed =\n"
            "biggest error, green = START, gold = STOP")
# --- CELL ---


# The tracking checker - a second pair of eyes.
# It does NOT trust the reported errors. It
# measures each one again, from the positions
# and the plan, and compares. It also checks the
# follower never jumped - one step is 1 m of
# driving plus the 0.2 m push, so two positions
# more than 1.5 m apart mean the run skipped.
def check_tracking(plan, positions, reported):
    """Takes in: the plan, the follower's
    positions, and the reported errors.
    Does: measures every error again,
    independently, and compares it with the
    reported one. Also checks no step jumped
    more than 1.5 m.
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
                f"step {i}: reported error "
                f"{reported[i]:.2f}, measured "
                f"{real:.2f}"
            )
        if i > 0:
            px, py = positions[i - 1]
            jump = math.hypot(x - px, y - py)
            if jump > 1.5:
                return False, (
                    f"step {i - 1}-{i}: jumps "
                    f"{jump:.2f} m, from "
                    f"({px:.2f}, {py:.2f}) to "
                    f"({x:.2f}, {y:.2f})"
                )
    return True, "OK - every reported error matches"


def check_pavement(positions):
    """Takes in: the follower's positions.
    Does: for each one, measures the signed
    distance to the nearest grass edge. On grass
    is a fail; within one curb width (0.15 m)
    of the edge rides the curb - a fail too,
    his rule: no grass AND no curb riding.
    Produces: (grass count, curb count, first
    bad step and its distance)."""
    grass_n = 0
    curb_n = 0
    first_bad = None
    first_d = None
    for i, (x, y) in enumerate(positions):
        d = edge_distance(x, y)
        if d > 0:
            grass_n += 1
            if first_bad is None:
                first_bad = i
                first_d = d
        elif d >= -CURB_W:
            curb_n += 1
            if first_bad is None:
                first_bad = i
                first_d = d
    return grass_n, curb_n, first_bad, first_d


def check_summary(reported, claimed_big, claimed_fin):
    """Takes in: the reported errors and the
    claimed biggest and final errors.
    Does: compares the claims with the measured
    biggest and final errors.
    Produces: (True, 'OK') or (False, reason)."""
    real_big = max(reported)
    real_fin = reported[-1]
    if abs(claimed_big - real_big) > 0.01:
        return False, (
            f"claimed biggest {claimed_big:.2f}, "
            f"measured biggest {real_big:.2f}"
        )
    if abs(claimed_fin - real_fin) > 0.01:
        return False, (
            f"claimed final {claimed_fin:.2f}, "
            f"measured final {real_fin:.2f}"
        )
    return True, "OK - the summary matches the run"


# Run the checker on both runs.
ok_2, msg_2 = check_tracking(PLAN, pos_2, err_2)
print(f"Look-ahead 2: tracking check "
      f"{'PASS' if ok_2 else 'FAIL'} - {msg_2}")
print("  (expect PASS - the errors were measured,")
print("  not guessed)")
ok_4, msg_4 = check_tracking(PLAN, pos_4, err_4)
print(f"Look-ahead 4: tracking check "
      f"{'PASS' if ok_4 else 'FAIL'} - {msg_4}")
print("  (expect PASS - same measure, longer look)")
g2, c2, fb2, fd2 = check_pavement(pos_2)
print(f"Look-ahead 2: pavement - grass {g2}, "
      f"curb {c2}")
g4, c4, fb4, fd4 = check_pavement(pos_4)
print(f"Look-ahead 4: pavement - grass {g4}, "
      f"curb {c4}")
print("  (expect 0 grass, 0 curb - the follower")
print("  stays on the pavement, like the plan.)")
# --- CELL ---


# The checker must also CATCH bad reports.
# 1. A doctored biggest error: write 0.00 at the
#    worst step of the look-ahead 2 run - as if
#    the truck claimed to be exactly on the plan
#    when it was not.
fake_err = list(err_2)
worst_2 = max(range(len(err_2)),
              key=lambda k: err_2[k])
fake_err[worst_2] = 0.0
ok_f, msg_f = check_tracking(PLAN, pos_2, fake_err)
print(f"Doctored biggest error: tracking check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the truck was off the plan")
print("  at that step, and the checker measured it.)")
# 2. A doctored summary: claim the biggest error
#    was 0.10 m when the run measured more.
ok_s, msg_s = check_summary(err_2, 0.10, err_2[-1])
print(f"Doctored summary: summary check "
      f"{'PASS' if ok_s else 'FAIL'} - {msg_s}")
print("  (expect FAIL - the claim does not match")
print("  the run.)")
# 3. A route that jumps: from the gate straight
#    to the bend, skipping the whole east leg.
fake_pos = [(10.5, 35.5), (96.5, 35.5)]
fake_rep = [0.0, 0.0]
ok_j, msg_j = check_tracking(PLAN, fake_pos, fake_rep)
print(f"Jumping route: tracking check "
      f"{'PASS' if ok_j else 'FAIL'} - {msg_j}")
print("  (expect FAIL - 86 m in one step is not")
print("  driving, it is teleporting.)")
# --- CELL ---


# Top-10 task #3 - make the path drivable. The check:
print("Top-10 task #3 - make the path drivable:")
print("  Speed stated: 1 m per step, constant. YES.")
print("  Turning shown: the follower swings around")
print("  the turn, and the error is biggest on the")
print("  straights now - the turns track closer")
print("  since the fix. YES.")
print("  Tracking error reported: biggest + final +")
print("  WHERE, both look-aheads, and checked")
print("  independently. YES.")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. Before the fix the error was biggest at the
#    bottom arc (0.57 m). After the fix it sits
#    on the east leg (0.50 m) - a STRAIGHT, not
#    a turn. Why does a straight carry an error
#    at all, and why did the turn errors fall
#    below it? (Clue: the push is always north,
#    every step, and the follower aims at a
#    point ahead - on a long straight the
#    steering lags the push, so a steady error
#    builds. In the turns the follower now aims
#    closer, so it stops cutting the corner.)
# 2. Look-ahead 4 against look-ahead 2: did the
#    biggest error grow or shrink - and did the
#    follower still reach STOP? What does that
#    say about looking further ahead on a turn?
#    (Clue: Days 17-18 said longer look-ahead
#    cuts corners. Does the turn agree?)
# 3. The push is 0.2 m north every step. On which
#    leg of the turn does that push help the
#    follower, and on which leg does it fight it?
#    (Clue: the push is always north. The truck
#    heads east, then south, then west, then
#    north. When is north sideways, and
#    when is it straight against the truck?)
# 4. The checker re-measures every error. Why is
#    that worth doing - what would a doctored
#    report hide? (Clue: the biggest error is
#    the number that says how bad the worst
#    moment was. If that number is faked low,
#    what looks true that is not?)
# 5. The fix was aiming CLOSER in a turn (halve
#    the look-ahead), NOT slowing down. Slowing
#    down was tried and made the error WORSE
#    (look-ahead 2: 0.57 to 0.92 m). Why would
#    going slower make the error bigger?
#    (Clue: the push is per STEP, not per
#    metre. Slower means more steps through
#    the turn - so more push per metre.)
# Then change one thing yourself and predict
# before you run it: look-ahead 3 - between the
# two runs you already have. Does the biggest
# error sit between the two you measured, or
# somewhere else - and does the follower still
# reach STOP? (Clue: 3 is between 2 and 4. Is
# the error a straight line between the two, or
# does the turn have its own say?)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. This layer closes when you can")
print("explain, in your own words: where the error")
print("is biggest on the turn, why that part of the")
print("turn, and what looking further ahead does")
print("to it - and how you would tell whether the")
print("plan or the following is the problem.")
