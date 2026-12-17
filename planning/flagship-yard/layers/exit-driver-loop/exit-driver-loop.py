# Exit - the driver's loop
# Yard A: a food distribution yard known to the
# driver. The WHOLE yard, 226 x 83 m, 1-m cells.
# The driver showed the way out on Nov 13: from
# B7, a big loop - up the east side of the yard,
# around the top, then west along the gate road
# to the black dot, the end target at the exit
# gate on the left side. This file adds that loop
# to the build: its cost, and the full chain -
# request, planner, callback, follower, unit.
# The loop is a PRESET, not a planner route: the
# driver drew it, the code measures it. The
# planner's cheapest route is measured beside
# it, not instead of it.
#
# Plain words:
# - path request = start, end, callback. Three
#   parts. The callback is "call me back when
#   the route is ready" - code handed over to
#   run later, when the planner finishes.
# - request manager = does one path at a time
#   and keeps the rest waiting in a queue.
# - planner (route-finder) = finds the cheapest
#   route from start to end. All thinking, no
#   driving.
# - callback = the planner's "route ready" call.
#   It delivers the route the planner found.
# - follower (the driver part) = drives the
#   route the planner gave it, waypoint to
#   waypoint. It does not choose the route.
# - unit = the truck itself, in the yard. The
#   thing that moves.
# - tracking error = how far the follower drifts
#   off the plan as it drives it. Zero is the
#   ideal; in reality there is always some.
# - checker = second pair of eyes. It does not
#   trust any planner: it walks the route and
#   re-adds the cost itself.
# - OPEN = waiting list, CLOSED = checked list.
#   g = steps so far, h = guess left, f = total.
#
# The waypoints are ESTIMATES read from his
# drawing, his to correct. They are not measured
# points. If he moves one, the loop moves with
# it and the numbers re-run.
#
# Limits, stated plainly:
# - The loop is a grid path (8-direction steps),
#   not a smooth arc route. Its corners turn up
#   to 45 degrees in one step; a real truck
#   turns over many steps. The follower shows
#   that cost as tracking error.
# - The trailer is NOT modelled here. The unit
#   is the tractor alone. A combo check on the
#   loop is a future build, not this one.
# - The fold and turn checks are written for
#   driving arcs, not standing turns or planner
#   joins. They do not judge the loop's turn at
#   the gate. That is a known limit, not a fix.
# - The parking lot north of the lane (x 60-67,
#   y 38-39) is a MODEL GUESS, his to confirm.
# - B7 is approximate, not to scale. The photo
#   is the truth; the grid is the model.
#
# Credit: A* from Sebastian Lague's A* series;
# weights from Episode 6; the follower is Days
# 17-18; the yard, the map and the checker are
# from the planner comparison (Stage 2, combo).

import heapq
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

YARD_WIDTH = 226
YARD_HEIGHT = 83
START = (10, 35)   # T, the gate, enter lane
STOP = (63, 35)    # the gate road, north of B7
B7 = (63, 1)       # the open bay, on the dock face
BLACK_DOT = (0, 36)  # the end target at the gate,
                     # left side - his black dot
CURB_W = 0.15      # curb width, m - a choice
SPEED = 1.0        # m per step, constant
STEER_LIMIT = 0.3  # radians per step (about 17 deg)
PUSH = 0.2         # m north per step (slope stand-in)
MAX_STEPS = 500    # the loop is long; the cap is
                   # roomy on purpose
STOP_WITHIN = 0.6  # m from the goal counts as reached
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
                                    # checks it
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
    near B7 - two to the west of B7, two to the
    east. Bay pitch 4 m (assumed); each trailer
    3 m wide, two rows deep at the dock face.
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
    The 1 m is a model guess: a parked combo sits the
    far side of the curb. Its exact spot and offset
    are his to confirm.
    Produces: a set of (x, y) PC cells."""
    cells = set()
    for x in range(66, 88):
        for y in (30, 31, 32):
            cells.add((x, y))
    return cells


def fence_cells():
    """Takes in: nothing.
    Does: lists the fence - the yard boundary by the
    pathway in. West edge x = 0, except the gate
    opening y 34-37, where the truck comes in. North
    edge y = 82, the full width. The fence line is a
    MODEL GUESS - he checks it. It is blocked, like
    a wall, not pavement.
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
    Does: builds the no-drive set - everything that
    is not pavement, plus the building, the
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


def get_distance(a, b):
    """Takes in: two cells.
    Does: counts the price between them using as many
    diagonal steps as it can (14 each), then straight
    steps for what is left (10 each).
    Produces: that price. 3 across, 1 up = 34.
    From Lague's Episode 6."""
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    if dx > dy:
        return 14 * dy + 10 * (dx - dy)
    return 14 * dx + 10 * (dy - dx)


def point_blocked(x, y):
    """Takes in: a continuous point (x, y).
    Does: finds the cell the point sits in and asks
    if that cell is blocked.
    Produces: True if blocked or outside the yard."""
    cx = int(math.floor(x))
    cy = int(math.floor(y))
    if not (0 <= cx < YARD_WIDTH and
            0 <= cy < YARD_HEIGHT):
        return True
    return (cx, cy) in BLOCKED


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


print("GetDistance check: 3 across, 1 up =",
      get_distance((0, 0), (3, 1)), "(expect 34)")
print("GetDistance check: 2 across, 2 up =",
      get_distance((0, 0), (2, 2)), "(expect 28)")
print("Setup done. Yard is 226 x 83 m, 1-m cells, the")
print("whole yard - no quadrant limit. B7 (63, 1),")
print("the black dot (0, 36) at the gate, left side.")
print("Grass is no-drive here - pavement only.")

# --- CELL ---


# Planner - A* on the grid, the reference. Same as
# Days 4-7 and 19-23. Eight moves: straight 10,
# diagonal 14. The guess (h) is GetDistance only.
# It never counts MORE than the real cost left, so
# A* still finds the cheapest route. Blocked cells
# are never entered. If the waiting list runs out,
# there is no path - and that is an answer.
def astar_paved(blocked, start, goal):
    """Takes in: the blocked cells, a start, a goal.
    Does: searches the waiting list lowest-total-guess
    first until it checks the goal.
    Produces: (path, total cost), or (None, None) if
    no path exists."""
    width = YARD_WIDTH
    height = YARD_HEIGHT
    moves = [(1, 1), (1, 0), (0, 1),
             (-1, 1), (1, -1), (-1, 0),
             (0, -1), (-1, -1)]
    open_list = []  # (f, tie-breaker, cell)
    counter = 0
    heapq.heappush(open_list,
                   (get_distance(start, goal), 0, start))
    came_from = {start: None}
    g_score = {start: 0}
    closed = set()
    while open_list:
        f, _, current = heapq.heappop(open_list)
        if current in closed:
            continue
        closed.add(current)
        if current == goal:
            path = []
            while current is not None:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path, g_score[goal]
        for dx, dy in moves:
            nxt = (current[0] + dx, current[1] + dy)
            if not (0 <= nxt[0] < width):
                continue
            if not (0 <= nxt[1] < height):
                continue
            if nxt in blocked:
                continue
            step = get_distance(current, nxt)
            new_g = g_score[current] + step
            if nxt not in g_score or new_g < g_score[nxt]:
                g_score[nxt] = new_g
                came_from[nxt] = current
                counter += 1
                f = new_g + get_distance(nxt, goal)
                heapq.heappush(open_list, (f, counter, nxt))
    return None, None  # Waiting list ran out: no path


def price_path(path):
    """Takes in: a path.
    Does: adds up GetDistance for every step.
    Produces: the total cost."""
    total = 0
    for i in range(1, len(path)):
        total += get_distance(path[i - 1], path[i])
    return total


print("Planner ready: A* on the grid, eight moves.")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust any planner. It checks: the route exists,
# starts at the start, ends at the goal, every step
# is one legal move on pavement, and the total adds
# up. The total is re-added here, by hand - a
# stored total is never trusted.
def check_route(blocked, path, start, goal, reported):
    """Takes in: blocked cells, a route, a start, a
    goal, and a reported total cost.
    Does: checks the route starts/ends right, every
    step is one legal move on pavement, and the total
    adds up.
    Produces: (True, 'OK') or (False, reason)."""
    if not path:
        return False, "no route to check"
    if path[0] != start:
        return False, f"starts at {path[0]}, not {start}"
    if path[-1] != goal:
        return False, f"ends at {path[-1]}, not {goal}"
    total = 0
    for i in range(1, len(path)):
        px, py = path[i - 1]
        x, y = path[i]
        if not (0 <= x < YARD_WIDTH and
                0 <= y < YARD_HEIGHT):
            return False, f"step {i} {path[i]} is outside"
        if (x, y) in blocked:
            return False, f"step {i} {(x, y)} is blocked"
        dx, dy = x - px, y - py
        if abs(dx) > 1 or abs(dy) > 1:
            return False, (
                f"step {i} jumps from {path[i-1]} to "
                f"{path[i]} - not one cell"
            )
        total += get_distance(path[i - 1], path[i])
    if total != reported:
        return False, (f"total {reported}, measured "
                       f"{total}")
    return True, "OK"


print("Checker ready: it does not trust any planner.")

# --- CELL ---


# The driver's loop - the preset. Waypoints are
# ESTIMATES read from his drawing (Nov 13), his
# to correct. B7 (blue mark) -> up the east side
# -> around the top -> west along the gate road
# -> the black dot at the gate, left side. The
# loop is the driver's job made visible: pull out
# of the bay, swing wide, join the road heading
# west, and leave on the far lane.
LOOP_WAYPOINTS = [(63, 1), (100, 8), (150, 20),
                  (170, 32), (120, 36), (0, 36)]
LOOP_LEG_NAMES = ["pull out of the bay",
                  "north-east up the apron",
                  "up the east side",
                  "turn onto the gate road",
                  "west along the gate road"]


def step_toward(a, b):
    """Takes in: two cells.
    Does: one 8-direction step from a toward b -
    diagonal when both directions are open.
    Produces: the next cell."""
    dx = (b[0] > a[0]) - (b[0] < a[0])
    dy = (b[1] > a[1]) - (b[1] < a[1])
    return (a[0] + dx, a[1] + dy)


def build_loop(waypoints):
    """Takes in: the loop waypoints.
    Does: walks 8-direction steps through them,
    in order, and records where each leg starts
    and ends, so the biggest error can be named
    by its leg, not just by a step number.
    Produces: (cells, parts) - the cells, and a
    list of (name, first index, last index)."""
    cells = [waypoints[0]]
    parts = []
    for k in range(len(waypoints) - 1):
        first = len(cells) - 1
        target = waypoints[k + 1]
        while cells[-1] != target:
            cells.append(step_toward(cells[-1],
                                     target))
        parts.append((LOOP_LEG_NAMES[k], first,
                      len(cells) - 1))
    return cells, parts


LOOP_CELLS, LOOP_PARTS = build_loop(LOOP_WAYPOINTS)
LOOP_COST = price_path(LOOP_CELLS)
print(f"Driver loop: {len(LOOP_CELLS) - 1} steps, "
      f"cost {LOOP_COST}")
print("  Legs:")
for name, first, last in LOOP_PARTS:
    print(f"  {name}: steps {first} to {last}")
# --- CELL ---


# The path request and the manager - step 1 of the
# chain. A request is a small piece of DATA, not a
# call: start, end, callback. Three parts. The
# manager does one path at a time and keeps the
# rest waiting in a queue, first in first out. The
# callback is the "call me back when the route is
# ready" - the planner calls it when it finishes,
# not before. While the planner works, the truck
# waits at the bay - it does not stand in the
# planner's way.
EXIT_REQUEST = {"name": "exit",
                "start": B7,
                "end": BLACK_DOT,
                "callback": "on_route_ready"}
ENTRY_REQUEST = {"name": "entry",
                 "start": START,
                 "end": STOP,
                 "callback": "on_route_ready"}
QUEUE = []
DELIVERED = {}


def submit_request(request):
    """Takes in: a path request.
    Does: puts it at the back of the queue.
    Produces: nothing - the manager runs it."""
    QUEUE.append(request)
    print(f"Request queued: {request['name']} - "
          f"{request['start']} to {request['end']}, "
          f"callback {request['callback']}")


def on_route_ready(name, route, cost):
    """Takes in: a name, a route, a cost.
    Does: the callback - what the planner calls
    when the route is ready. It reports what was
    delivered and keeps the route for the compare.
    Produces: nothing - it stores the delivery."""
    if route is None:
        print(f"Callback: {name} - no route. The "
              f"planner found nothing to deliver.")
        DELIVERED[name] = (None, None)
        return
    print(f"Callback: {name} - route ready. "
          f"{len(route) - 1} steps, cost {cost}, "
          f"from {route[0]} to {route[-1]}.")
    DELIVERED[name] = (route, cost)


def run_manager():
    """Takes in: nothing.
    Does: works the queue, first in first out, one
    path at a time. For each request it runs the
    planner, then fires the request's callback
    with what the planner found.
    Produces: nothing - the callbacks deliver."""
    while QUEUE:
        req = QUEUE.pop(0)
        print(f"Manager: running {req['name']} - "
              f"one path at a time.")
        route, cost = astar_paved(
            BLOCKED, req["start"], req["end"])
        on_route_ready(req["name"], route, cost)


submit_request(EXIT_REQUEST)
submit_request(ENTRY_REQUEST)
run_manager()
print("Queue empty. Both callbacks fired.")

# --- CELL ---


# Compare - the loop against the planner's cheapest
# route. The callback delivered both routes; now
# they stand side by side. The gap is the price of
# the driver's job: the loop is the route that
# actually happens, and the planner's route is the
# cheapest cells on the grid.
EXIT_ROUTE, EXIT_COST = DELIVERED["exit"]
ENTRY_ROUTE, ENTRY_COST = DELIVERED["entry"]
print("=== Compare: loop vs planner ===")
print(f"  Driver loop: {len(LOOP_CELLS) - 1} steps, "
      f"cost {LOOP_COST}")
print(f"  A* cheapest: {len(EXIT_ROUTE) - 1} steps, "
      f"cost {EXIT_COST}")
print(f"  Gap: {len(LOOP_CELLS) - len(EXIT_ROUTE)} "
      f"steps, cost {LOOP_COST - EXIT_COST}")
print(f"  Entry check: {len(ENTRY_ROUTE) - 1} steps, "
      f"cost {ENTRY_COST} (expect 53, 530 - the "
      f"lane run, from the comparison)")
print("  Finding: the loop costs more. What it buys")
print("  is a drivable shape for a combo: pull out")
print("  of the bay, swing wide, join the road")
print("  heading west, and leave on the far lane")
print("  with the trailer straight behind. A*'s")
print("  route cuts diagonally across the open")
print("  apron - the cheapest cells, but no heading")
print("  and no trailer in the plan. The loop is")
print("  the facing and the job made visible: the")
print("  goal is not just the black dot, it is the")
print("  black dot, heading west, having left B7.")
print("  Open question: Hybrid found NO drivable")
print("  exit from STOP (exit-optimizer build) -")
print("  the goal was a cell, not a cell plus a")
print("  facing plus a job. The loop is what that")
print("  goal would have to say.")

# --- CELL ---


# The follower - Days 17-18, adapted. Same steering
# rule: aim at the plan point a few points ahead,
# turn toward it (capped by the steering limit),
# drive 1 m, then take the push. The truck starts
# at B7 facing NORTH - it pulls out of the bay
# facing north, then turns to follow the loop.
# The push is 0.2 m north every step, like a slope
# pushing the truck sideways. A SIMULATION number,
# not a measured slope. Without a push the error
# would be 0.00 everywhere, and there would be
# nothing to measure. Speed is 1 m per step,
# CONSTANT, stated not hidden. A real truck slows
# for turns; this follower does not - slowing was
# TRIED and made the error worse (the push is per
# step, so slower means more push per metre).
# What it DOES do: it aims CLOSER when the road
# ahead bends - the look-ahead is halved in a turn.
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
    push. Stops within 0.6 m of the black dot -
    and only once the follower is at the END of
    the plan, so passing the gate road on the
    way out does not count as arriving.
    Produces: (positions, errors, reached,
    indices) - one position, one error, and one
    plan index per step, and whether the black
    dot was reached."""
    x, y = waypoints[0]
    heading = math.pi / 2  # starts facing north -
                           # out of the bay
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


# The loop as continuous points - cell centres, so
# the follower drives in metres, not cells.
LOOP_PTS = [(x + 0.5, y + 0.5) for x, y in LOOP_CELLS]


def part_of(index, parts):
    """Takes in: a plan index and the parts list.
    Does: finds which leg of the loop that index
    sits in.
    Produces: the leg's name."""
    for name, first, last in parts:
        if first <= index <= last:
            return name
    return "start"


def show_errors(name, plan, parts, positions,
                errors, reached, indices):
    """Takes in: a name, the plan, the parts list,
    and a run. Does: prints the biggest error and
    WHERE it happened - the step, the spot, and
    which leg of the loop - plus the final error,
    the steps taken, and whether the black dot
    was reached. Also a short table, every 20th
    step, so the shape of the error along the
    loop can be seen.
    Produces: the printed table."""
    worst = max(range(len(errors)),
                key=lambda k: errors[k])
    wx, wy = positions[worst]
    near = indices[worst]
    print(f"{name}:")
    print(f"  Steps taken: {len(positions) - 1}")
    print(f"  Reached black dot: "
          f"{'YES' if reached else 'NO'}")
    print(f"  Biggest error: {errors[worst]:.2f} m, "
          f"at step {worst}")
    print(f"    at ({wx:.2f}, {wy:.2f}), nearest plan "
          f"point {near} - the {part_of(near, parts)}")
    print(f"  Final error: {errors[-1]:.2f} m")
    print("  Error every 20 steps:")
    for i in range(0, len(errors), 20):
        print(f"    step {i:3d}: error {errors[i]:.2f} m")

# --- CELL ---


# Run the follower on the loop - look-ahead 2, the
# sprint's setting. Predict first: the loop is a
# grid path, so its corners turn up to 45 degrees
# in one step. Where does the biggest error sit -
# at a corner, on the long west leg, or at the
# pull-out, where the truck swings from facing
# north to heading north-east? (Clue: the push is
# always north, every step. On the west leg the
# truck heads west, so north is sideways - the
# push fights the steering the whole way.)
def draw_exit(loop_pts, astar_pts):
    """Takes in: the loop points and the A* route
    points (continuous). Does: draws the loop as
    a blue line and the planner's cheapest route
    as a green line, on the same yard. B7 is gold,
    the black dot is black.
    Produces: the plot."""
    fig, ax = plt.subplots()
    lx = [p[0] for p in loop_pts]
    ly = [p[1] for p in loop_pts]
    ax.plot(lx, ly, "b-", label="driver loop")
    ax.plot([p[0] for p in astar_pts],
            [p[1] for p in astar_pts],
            "g-", label="A* cheapest")
    ax.add_patch(
        plt.Rectangle((B7[0], B7[1]), 1, 1,
                      facecolor="gold"))
    ax.add_patch(
        plt.Rectangle((BLACK_DOT[0], BLACK_DOT[1]),
                      1, 1, facecolor="black"))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xticks(range(0, 227, 20))
    ax.set_yticks(range(0, 84, 10))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title("Exit: driver loop vs A* cheapest\n"
                 "blue = loop, green = A*, gold = B7, "
                 "black = gate")
    plt.show()


pos_2, err_2, got_2, idx_2 = follow(LOOP_PTS, 2)
show_errors("Look-ahead 2", LOOP_PTS, LOOP_PARTS,
            pos_2, err_2, got_2, idx_2)
EXIT_PTS = [(x + 0.5, y + 0.5)
            for x, y in EXIT_ROUTE]
draw_exit(LOOP_PTS, EXIT_PTS)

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


# Run the checker on the loop, the planner route,
# and the follower run.
ok_loop, msg_loop = check_route(
    BLOCKED, LOOP_CELLS, B7, BLACK_DOT, LOOP_COST)
print(f"Driver loop: route check "
      f"{'PASS' if ok_loop else 'FAIL'} - {msg_loop}")
print("  (expect PASS - the loop was built on")
print("  pavement, step by step)")
ok_exit, msg_exit = check_route(
    BLOCKED, EXIT_ROUTE, B7, BLACK_DOT, EXIT_COST)
print(f"A* cheapest: route check "
      f"{'PASS' if ok_exit else 'FAIL'} - {msg_exit}")
print("  (expect PASS - A* only enters pavement)")
ok_tr, msg_tr = check_tracking(LOOP_PTS, pos_2, err_2)
print(f"Look-ahead 2: tracking check "
      f"{'PASS' if ok_tr else 'FAIL'} - {msg_tr}")
print("  (expect PASS - the errors were measured,")
print("  not guessed)")
g2, c2, fb2, fd2 = check_pavement(pos_2)
print(f"Look-ahead 2: pavement - grass {g2}, "
      f"curb {c2}")
print("  (expect 0 grass, 0 curb - the follower")
print("  stays on the pavement, like the plan.)")
# --- CELL ---


# The checker must also CATCH bad reports.
# 1. A doctored total: claim the loop cost 10 less
#    than it does - as if the exit were cheaper
#    than the driver measured.
fake_cost = LOOP_COST - 10
ok_f1, msg_f1 = check_route(
    BLOCKED, LOOP_CELLS, B7, BLACK_DOT, fake_cost)
print(f"Doctored total: route check "
      f"{'PASS' if ok_f1 else 'FAIL'} - {msg_f1}")
print("  (expect FAIL - the checker re-adds the")
print("  cost itself, and the claim is short.)")
# 2. A jumping route: cut 50 steps out of the
#    middle of the loop - from the apron straight
#    to the gate road, skipping the east side.
fake_loop = LOOP_CELLS[:100] + LOOP_CELLS[150:]
ok_f2, msg_f2 = check_route(
    BLOCKED, fake_loop, B7, BLACK_DOT,
    price_path(fake_loop))
print(f"Jumping route: route check "
      f"{'PASS' if ok_f2 else 'FAIL'} - {msg_f2}")
print("  (expect FAIL - the truck cannot teleport")
print("  across the yard.)")
# 3. A doctored biggest error: write 0.00 at the
#    worst step of the follower run - as if the
#    truck claimed to be exactly on the plan
#    when it was not.
fake_err = list(err_2)
worst_2 = max(range(len(err_2)),
              key=lambda k: err_2[k])
fake_err[worst_2] = 0.0
ok_f3, msg_f3 = check_tracking(LOOP_PTS, pos_2,
                               fake_err)
print(f"Doctored biggest error: tracking check "
      f"{'PASS' if ok_f3 else 'FAIL'} - {msg_f3}")
print("  (expect FAIL - the truck was off the plan")
print("  at that step, and the checker measured it.)")

# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. The callback fires after the planner finishes.
#    Why not call the planner and wait - what does
#    the truck (or the system) do while the planner
#    is working? (Clue: the request is data, not a
#    call. The manager works the queue one at a
#    time, and the truck waits at the bay - it does
#    not stand in the planner's way.)
# 2. A* finds the cheapest route from B7 to the
#    black dot. The loop costs more. What does the
#    loop buy for the extra cost - and what does
#    A*'s shortcut ignore? (Clue: the loop is the
#    facing and the job made visible. A* moves
#    cells; it has no heading and no trailer.)
# 3. The follower drives the loop, not the planner's
#    route. Why - what would happen if the follower
#    drove A*'s diagonal instead? (Clue: the truck
#    pulls out of the bay facing north, with the
#    trailer behind it. A diagonal across the apron
#    is a point's route, not a combo's.)
# 4. The checker catches a doctored total and a
#    jumping route. What would each fake hide if it
#    passed? (Clue: the total is the price of the
#    exit. The jump skips the east side - the
#    whole swing the driver actually drives.)
# 5. Hybrid found NO drivable exit from STOP. The
#    loop is the facing plus the job made visible.
#    What would the goal have to say for a planner
#    to find the loop? (Clue: the goal today is a
#    cell. The loop says: the black dot, heading
#    west, having left B7.)
# Then change one thing yourself and predict
# before you run it: move the loop's top waypoint
# from (170, 32) to (170, 36) - join the gate road
# further east, so the loop turns onto the road
# sooner. Does the loop get shorter or longer, and
# does the gap to A* shrink? (Clue: the west leg
# grows by the same steps the east side loses.
# Count them before you run it.)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
print("Done. This layer closes when you can")
print("explain, in your own words: what the callback")
print("delivers, why the loop costs more than the")
print("cheapest route, and why the follower drives")
print("the loop and not the planner's route - and")
print("what the goal would have to say for a planner")
print("to find the loop on its own.")
