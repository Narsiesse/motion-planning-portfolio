# Planner finds the turn, trailer straight - Yard A
# The question this file
# asks: can the planner find a route that arrives
# with the trailer STRAIGHT - the goal says the
# cell AND the facing AND the trailer straight?
#
# Plain words:
# - the goal cell = STOP (63, 35), on the gate
#   road, north of B7's column. The bare goal
#   says only "end here". It does not say which
#   way the truck faces - and the lane run it
#   finds ends facing EAST, down the lane.
# - the facing = north. The truck reverses south
#   from STOP into B7, so it must ARRIVE facing
#   north. Facing is part of the goal, not a
#   decoration on it.
# - the trailer straight = the trailer straight
#   behind the tractor at arrival, articulation
#   near 0 degrees - not folded. The facing route
#   (54 steps, cost 556) arrives folded 47.5
#   degrees: tractor 90, trailer 42.5. The
#   preset arrives straight (0.0 degrees),
#   because its last 11 m are straight north.
# - the job = STOP, then line-up (63, 18), then
#   B7 (63, 1). The drive to STOP is only the
#   first leg. The line-up and the back-up are
#   reverses, 17 steps each, cost 170 each.
# - the preset = the driver's own manoeuvre, the
#   benchmark: 158 steps, 156.82 m, cost 1568,
#   worst articulation 34.9 degrees at step 96
#   (the bend's square). The planners are judged
#   against it - not against each other.
#
# The stages, in order:
# 1. Bare goal cell - Hybrid A*, any heading.
#    The lane run: 53 steps, cost 530.
# 2. Facing goal - Hybrid A*, goal cell AND
#    facing north. The folded baseline: 54 steps,
#    cost 556, arrives folded 47.5 degrees.
# 3. Straight-trailer goal - Hybrid A*, goal cell
#    AND facing north AND the last 10 m straight
#    north. What the straight run adds: the
#    trailer has 9.575 m of lag, so 10 m of
#    straight north puts its centre on the
#    straight and the trailer pointing north.
#    Measure the arrival fold - do not assume it.
# 4. The job - the straight leg, then the two
#    reverses as a waypoint sequence. What the
#    job adds: 34 steps, cost 340 - and the
#    reverses are NOT planned, because this
#    planner has no reverse move. Stated, not
#    hidden.
#
# What this does NOT do (stated limit, not hidden):
# - The planner plans the TRACTOR only, forward
#   only. The trailer is a judge, not planned.
#   There is no reverse in this planner at all.
#   The straight run is a search-time rule for
#   the trailer's state at arrival - the arrival
#   fold is still MEASURED by the trailer judge,
#   not assumed from the rule.
# - The checker checks the MODEL, not the real
#   yard. The grid is rough, not a survey; the
#   north turn, the bottom arc, the parking lot
#   north of the lane at STOP, PC's spot, and
#   the fence line are model guesses, his to
#   confirm.
# - One yard, Yard A, whole yard 226 x 83 m,
#   1-m cells. Simulation only, Colab only.
#
# Credit: the map, the preset, the footprint and
# combo checks, and the Hybrid A* are the planner
# comparison (Stage 2, combo); the turn measure
# and the peak-claim check are the checker build.
# This file extends the Hybrid goal with a
# straight run - the one change - and chains the
# job legs from the straight leg.
#
# NOTE (Nov 13): the comparison file has since
# baked in the bend 5 m further forward (E 5),
# so ITS preset is now 168 steps, 166.82 m, cost
# 1668. This file PINS BEND_EAST = 0.0 and
# measures against the preset this task specified
# (158 steps, 156.82 m, cost 1568). The preset
# JOB below is reconciled against the baked
# preset (168/1668), not this pinned one.

import heapq
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

YARD_WIDTH = 226
YARD_HEIGHT = 83
START = (10, 35)   # T, the gate, enter lane
STOP = (63, 35)    # the gate road, north of B7
LINEUP = (63, 18)  # line-up point, 17 m north
B7 = (63, 1)       # the open bay, dock face
MIN_STRAIGHT = 10  # radius rule: straights per arc
GOAL_STRAIGHT = 10  # straight north at arrival, m
                    # the trailer lag is 9.575 m, so
                    # 10 m of straight north puts the
                    # trailer centre on the straight
                    # and the trailer pointing north.
                    # The arrival fold is MEASURED by
                    # the trailer judge - the rule
                    # does not assume it.
TRACTOR_LEN = 6.0
TRACTOR_WID = 2.6
OVERLAP = 1.5      # trailer front onto the tractor
TRAILER_LEN = 16.15
TRAILER_WID = 2.6
ARTIC_LIMIT = 50.0   # the working limit, his call
ARTIC_OLD = 45.0     # the old limit, kept visible
COUPLING_LO = 45.0   # fifth wheels allow 45-60 deg
COUPLING_HI = 60.0
ARC_R = 6.0          # the preset's corner arcs
BOT_R = 10.0         # the bottom arc radius, m
NORTH_R = 10.0       # the north turn's radius, m
BEND_STRAIGHT = 5.0  # the square's straight, m
BEND_EAST = 0.0      # PINNED: this file measures
                     # against the preset this task
                     # specified - bend at E 0, 158
                     # steps, 156.82 m, cost 1568.
                     # The comparison file has since
                     # baked in E 5 (168 steps,
                     # 166.82 m, cost 1668) - a
                     # separate build. The preset job
                     # below is reconciled against
                     # that baked preset.
CURB_W = 0.15        # curb width, m - a choice

def paved_cells():
    """Takes in: nothing.
    Does: lists the pavement - the enter lane in, the
    bend shoulder, the open swing block, the apron,
    and the open space at the west end, up to the
    gate road. The enter lane is 4 m wide: the truck
    is 2.6 m, plus about 2 ft (0.61 m) each side, his
    estimate. The bend shoulder (north of the lane at
    the bend) is where the trailer's rear swings in
    the turn. The swing block is the open paved area
    where the wide swing turns. The apron is 19 m
    deep: the back-up is 17 m (the trailer is 16.15
    m), so the line-up point sits 17 m north of the
    dock face. The west block (x 1-32, y 2-41) is the
    parking space in front of the bays, up to the
    gate road - the open space the driver swings
    through. What is not listed here is grass, no-drive.
    North of the lane, y 42-81, is grass. The fence
    is a boundary, not pavement - see fence_cells.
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
    Does: lists the warehouse, B, two rows deep on the
    south side - except the B7 bay opening itself.
    The dock face runs the full width in this model;
    the bays east of B7 are left open (no trailers
    placed there), a model choice: usually no trailers
    are parked in front of the bay doors path.
    Produces: a set of (x, y) building cells."""
    building = set()
    for x in range(32, 226):
        for y in (0, 1):
            if (x, y) != B7:
                building.add((x, y))
    return building

def trailer_cells():
    """Takes in: nothing.
    Does: lists the other parked trailers in bays near
    B7 - two to the west of B7, two to the east. Bay
    pitch 4 m (assumed); each trailer 3 m wide, two
    rows deep at the dock face. B7 itself is open.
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
    Does: builds the no-drive set - everything that is
    not pavement, plus the building, the trailers, PC.
    B7 is kept open: it is the bay, not a wall.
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


# Grass only: the no-drive cells that are not a
# hard obstacle - the pavement/grass edge the
# curb check measures against. A wall, a trailer
# or PC is a hard obstacle, not a curb.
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


print("GetDistance check: 3 across, 1 up =",
      get_distance((0, 0), (3, 1)), "(expect 34)")
print("GetDistance check: 2 across, 2 up =",
      get_distance((0, 0), (2, 2)), "(expect 28)")
print("Setup done. Yard A, 226 x 83 m, 1-m cells,")
print("the whole yard. Start T (gate) (10, 35),")
print("STOP (63, 35), line-up (63, 18), B7 (63, 1).")
print("Grass is no-drive here - pavement only, by")
print("design. Benchmark: the driver's preset, 158")
print("steps, about 156.82 m - east, south, west,")
print("north, ending at STOP heading NORTH.")
# --- CELL ---


# Planner - Hybrid A*, with the goal EXTENDED.
# Heading states, a turn is an arc, not a hop.
# The state is (cell, heading, since), with 8
# headings: E, NE, N, NW, W, SW, S, SE. From a
# heading you can go straight (same heading, cost
# 10) or turn 45 degrees left or right WHILE moving
# one cell (an arc, cost 14). No turn in place, no
# reverse, no 90-degree hop in one step: a real
# truck cannot do that. Start heading east, down
# the enter lane.
#
# THE ONE CHANGE: the goal takes a heading.
# goal_h = None means the bare goal cell - any
# heading counts, as before. goal_h = 2 means
# the goal cell AND facing north: only a state
# at STOP with heading N counts as done. The
# guess (h) is still GetDistance only - it never
# counts MORE than the real cost left, so the
# cheapest route found is still the cheapest
# under this cost, facing included.
#
# THE RADIUS RULE: at least MIN_STRAIGHT straight
# moves between arcs - 10 here, about a 10-m
# radius. "Since" counts the straights since the
# last arc, and an arc is allowed only once it
# reaches 10. The start counts as already
# straight: the tractor has been driving in from
# the gate.
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1),
        (-1, 0), (-1, -1), (0, -1), (1, -1)]
DIR_NAMES = ["E", "NE", "N", "NW",
             "W", "SW", "S", "SE"]


def hybrid_astar(blocked, start, goal, start_h=0,
                 goal_h=None, goal_straight=None):
    """Takes in: blocked cells, a start, a goal,
    start heading (0 = east), the goal heading
    (None = any heading, the bare goal cell;
    2 = north, the facing goal), and the goal
    straight run (None = no straight rule;
    10 = the last 10 m straight in the goal
    heading).
    Does: A* over (cell, heading, since, run)
    states, straight 10, 45-degree arc 14,
    at least MIN_STRAIGHT straights between
    arcs (the radius rule, about 10 m). Run
    counts consecutive steps in the goal
    heading - an arc into it counts as 1, a
    straight in it adds 1, any other heading
    resets it to 0. Only the goal heading is
    tracked: any other heading has run 0.
    Produces: (cells, headings, total cost),
    or (None, None, None) if no path exists.
    With goal_h set, only a state at the goal
    cell WITH that heading counts as done.
    With goal_straight set, only a state with
    run at least goal_straight counts as done
    - the tractor drove the last 10 m straight
    in the goal heading, so the trailer (lag
    9.575 m) sits on the straight and points
    the same way. The arrival fold is still
    MEASURED by the trailer judge after."""
    start_state = (start[0], start[1], start_h,
                   MIN_STRAIGHT, 0)
    open_list = []
    counter = 0
    heapq.heappush(open_list,
                   (get_distance(start, goal), 0,
                    start_state))
    came_from = {start_state: None}
    g_score = {start_state: 0}
    closed = set()
    while open_list:
        f, _, state = heapq.heappop(open_list)
        if state in closed:
            continue
        closed.add(state)
        x, y, h, since, run = state
        if (x, y) == goal and (goal_h is None or
                               h == goal_h) and \
                (goal_straight is None or
                 run >= goal_straight):
            cells = []
            heads = []
            cur = state
            while cur is not None:
                cells.append((cur[0], cur[1]))
                heads.append(cur[2])
                cur = came_from[cur]
            cells.reverse()
            heads.reverse()
            return cells, heads, g_score[state]
        for step_h, cost in ((h, 10),
                             ((h + 1) % 8, 14),
                             ((h - 1) % 8, 14)):
            is_arc = step_h != h
            if is_arc and since < MIN_STRAIGHT:
                continue
            since2 = (0 if is_arc else
                      min(since + 1, MIN_STRAIGHT))
            if goal_straight is None or \
                    goal_h is None:
                run2 = 0
            elif step_h == goal_h:
                run2 = (1 if is_arc else
                        min(run + 1, goal_straight))
            else:
                run2 = 0
            dx, dy = DIRS[step_h]
            nxt = (x + dx, y + dy, step_h, since2,
                   run2)
            if not (0 <= nxt[0] < YARD_WIDTH):
                continue
            if not (0 <= nxt[1] < YARD_HEIGHT):
                continue
            if (nxt[0], nxt[1]) in blocked:
                continue
            new_g = g_score[state] + cost
            if nxt not in g_score or \
                    new_g < g_score[nxt]:
                g_score[nxt] = new_g
                came_from[nxt] = state
                counter += 1
                f = new_g + get_distance(
                    (nxt[0], nxt[1]), goal)
                heapq.heappush(open_list,
                               (f, counter, nxt))
    return None, None, None


print("Planner ready: Hybrid A*, heading states,")
print("straight 10, 45-degree arc 14, radius rule:")
print("at least 10 straights between arcs (about")
print("10 m). Goal takes a heading now: None = bare")
print("goal cell, 2 = facing north at STOP. The")
print("straight goal adds: the last 10 m straight")
print("north, so the trailer arrives straight.")
# --- CELL ---


# The judges, tractor side. Footprint: every
# 6 x 2.6 corner on pavement, no grass, no hard
# obstacle, no curb riding (0.15 m). Turns: no
# heading jump over 45 degrees in one step. Fold:
# no 90 degrees inside 5 steps. Flow: no driving
# against the lane. Deviation: how far the route
# sits from the preset. Copied from the
# comparison build - the same judges, so the
# numbers compare.

def headings_of(path):
    """Takes in: a list of cells or points.
    Does: works out the heading the route took INTO
    each cell, in degrees - east is 0, north is 90.
    That is the heading the truck HAS at that cell,
    not the direction of the next step: using the
    next step would swing the hitch one step early
    and make the trailer point the wrong way at
    every arc. The first cell takes the first
    step's heading - it has not moved yet.
    Produces: a list of headings, one per cell."""
    heads = []
    for i in range(1, len(path)):
        dx = path[i][0] - path[i - 1][0]
        dy = path[i][1] - path[i - 1][1]
        heads.append(math.degrees(math.atan2(dy, dx)))
    if not heads:
        return []
    return [heads[0]] + heads

def heading_indices(path_cells):
    """Takes in: a list of cells.
    Does: works out the heading of each step as an
    index, 0 to 7 (E, NE, N, NW, W, SW, S, SE), the
    form the Hybrid checker reads.
    Produces: a list of indices, one per cell."""
    heads = []
    for i in range(len(path_cells) - 1):
        dx = path_cells[i + 1][0] - path_cells[i][0]
        dy = path_cells[i + 1][1] - path_cells[i][1]
        heads.append(DIRS.index((dx, dy)))
    if heads:
        heads.append(heads[-1])
    return heads

def rect_corners(cx, cy, heading_deg,
                 length=TRACTOR_LEN, width=TRACTOR_WID):
    """Takes in: a centre, a heading in degrees, and
    the rectangle size. Does: works out the four
    corners, pulled 0.05 toward the centre.
    Produces: the four corner points."""
    a = math.radians(heading_deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    hl, hw = length / 2.0, width / 2.0
    corners = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            ox = s1 * hl * ux + s2 * hw * px
            oy = s1 * hl * uy + s2 * hw * py
            corners.append((cx + ox * 0.975,
                            cy + oy * 0.975))
    return corners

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

def footprint_check(points, headings,
                    length=TRACTOR_LEN,
                    width=TRACTOR_WID):
    """Takes in: route points (continuous) and their
    headings in degrees. Does: checks every 6 x 2.6
    rectangle corner. STRICT: every corner must sit
    on pavement. A corner on grass, on a hard
    obstacle (building, trailer, PC), or outside the
    yard is a fail, and the first one is named.
    Grass corners are still counted, so the run
    shows how much of the route would have been
    off the pavement. A corner within one curb
    width (0.15 m) of the pavement edge rides the
    curb - a fail too, his rule: no grass AND no
    curb riding. Curb contacts are counted the
    same way, with the first one named.
    Produces: (ok, first_checked, first_fail,
    grass_corners, worst_step, worst_count,
    curb_contacts, first_curb)."""
    hard = building_cells() | trailer_cells()
    hard |= pc_parked()
    first = None
    grass = 0
    worst_step = None
    worst_count = 0
    first_fail = None
    first_curb = None
    curb = 0
    for i, (pt, hd) in enumerate(zip(points, headings)):
        corners = rect_corners(pt[0], pt[1], hd,
                               length, width)
        if first is None:
            first = i
        step_grass = 0
        for c in corners:
            cx = int(math.floor(c[0]))
            cy = int(math.floor(c[1]))
            if not (0 <= cx < YARD_WIDTH and
                    0 <= cy < YARD_HEIGHT):
                if first_fail is None:
                    first_fail = (i, c, "outside the yard")
                continue
            if (cx, cy) in hard:
                if first_fail is None:
                    first_fail = (i, c, (cx, cy))
                continue
            if point_blocked(c[0], c[1]):
                step_grass += 1
                if first_fail is None:
                    first_fail = (i, c, "grass")
            else:
                d = edge_distance(c[0], c[1])
                if d >= -CURB_W - 1e-9:
                    curb += 1
                    if first_curb is None:
                        first_curb = (i, c, round(-d, 2))
        grass += step_grass
        if step_grass > worst_count:
            worst_count = step_grass
            worst_step = i
    ok = first_fail is None and curb == 0
    return (ok, first, first_fail, grass, worst_step,
            worst_count, curb, first_curb)

def turn_check(headings):
    """Takes in: headings in degrees, one per step.
    Does: checks no heading changes by more than 45
    degrees in one step - a turn is an arc, and a
    90-degree hop is not a turn a truck can drive.
    Produces: (True, None) or (False, (step, jump))."""
    for i in range(1, len(headings)):
        jump = headings[i] - headings[i - 1]
        while jump > 180:
            jump -= 360
        while jump <= -180:
            jump += 360
        if abs(jump) > 45.0 + 1e-9:
            return False, (i, jump)
    return True, None

def fold_check(headings, limit=90.0, window=5):
    """Takes in: headings in degrees, one per step.
    Does: adds up the heading change over every
    window of 5 steps. On this scale the fold is a
    90-degree turn inside 5 steps (5 m) - a corner
    cut, not a turn. The OLD preset turned 90
    degrees in 1 step, so it failed; the NEW preset
    spreads each 90 degrees over about 9 arc steps,
    so at most about 50 in any 5, and it passes.
    The old wide swing turned 45 degrees per 4 to 6
    straights, so at most 45 in any 5 - it passed by
    one straight, at the arcs 4 apart. Three
    straights apart would read as a 90-degree fold
    and fail. 90 sits between them, a modelling
    choice.
    Produces: (True, None) or (False, (step, total))."""
    changes = []
    for i in range(1, len(headings)):
        d = headings[i] - headings[i - 1]
        while d > 180:
            d -= 360
        while d <= -180:
            d += 360
        changes.append(abs(d))
    for w in range(0, max(0, len(changes) - window + 1)):
        total = sum(changes[w:w + window])
        if total >= limit - 1e-9:
            return False, (w + 1, total)
    return True, None

def flow_check(points):
    """Takes in: route points (continuous).
    Does: counts steps driven AGAINST the flow - west
    along the top road (the enter lane runs east), or
    north up the east road (that road runs south).
    Produces: the count of against-flow steps."""
    count = 0
    for i in range(1, len(points)):
        px, py = points[i - 1]
        x, y = points[i]
        if (int(math.floor(py)) == 35 and
                int(math.floor(y)) == 35 and x < px - 0.01):
            count += 1
        if (int(math.floor(px)) == 97 and
                int(math.floor(x)) == 97 and y > py + 0.01):
            count += 1
    return count

def deviation_from_preset(points, preset_pts):
    """Takes in: route points and the preset points.
    Does: measures how far each point sits from the
    nearest preset point.
    Produces: (biggest, average) distance, in metres."""
    worst = 0.0
    total = 0.0
    for pt in points:
        d = min(math.hypot(pt[0] - c[0], pt[1] - c[1])
                for c in preset_pts)
        worst = max(worst, d)
        total += d
    return worst, total / max(1, len(points))
# --- CELL ---


# The trailer model, and the turn measure. The
# trailer is a judge, not a planner: its centre
# rides the route 9.575 m behind the tractor's
# centre (1.5 m overlap + half the 16.15-m
# trailer), and articulation is the angle between
# the two headings. The working limit is 50
# degrees, the old 45 kept visible. The measure
# re-adds the turn itself - length, cost, peak,
# grass, curb - so a report cannot just claim
# numbers. Copied from the comparison and
# checker builds.

def arc_lengths(points):
    """Takes in: route points (continuous).
    Does: adds up the length along the route.
    Produces: the distance of each point from the
    start, in metres."""
    out = [0.0]
    for i in range(1, len(points)):
        out.append(out[-1] + math.hypot(
            points[i][0] - points[i - 1][0],
            points[i][1] - points[i - 1][1]))
    return out

def point_at_arc(points, arcs, s):
    """Takes in: route points, their arc lengths, and
    a distance along the route.
    Does: finds the point that far along, on the
    straight line between the two nearest route
    points, and its heading.
    Produces: (point, heading_degrees)."""
    if s <= 0:
        return points[0], headings_of(points)[0]
    for i in range(1, len(points)):
        if arcs[i] >= s:
            seg_len = arcs[i] - arcs[i - 1]
            t = 0.0 if seg_len == 0 else \
                (s - arcs[i - 1]) / seg_len
            x = points[i - 1][0] + \
                (points[i][0] - points[i - 1][0]) * t
            y = points[i - 1][1] + \
                (points[i][1] - points[i - 1][1]) * t
            h = math.degrees(math.atan2(
                points[i][1] - points[i - 1][1],
                points[i][0] - points[i - 1][0]))
            return (x, y), h
    return points[-1], headings_of(points)[-1]

def trailer_follow(points, headings,
                   trailer_len=TRAILER_LEN):
    """Takes in: route points (continuous), their
    headings, and the trailer length (16.15 m; the
    one-change sets it to 6.0 - run it and see
    whether shorter is better).
    Does: for each step, puts the trailer centre on
    the route a lag behind the tractor. The hitch is
    OVERLAP m behind the tractor centre, and the
    trailer centre is half a trailer behind the hitch.
    The trailer heading is the direction from its
    centre toward the hitch.
    Produces: (trailer points, trailer headings) -
    None where the trailer has not entered yet."""
    arcs = arc_lengths(points)
    lag = OVERLAP + trailer_len / 2.0
    out_pts = []
    out_heads = []
    for i, pt in enumerate(points):
        if arcs[i] < lag - 1e-9:
            out_pts.append(None)
            out_heads.append(None)
            continue
        t_centre, t_head = point_at_arc(points, arcs,
                                        arcs[i] - lag)
        a = math.radians(headings[i])
        hitch = (pt[0] - OVERLAP * math.cos(a),
                 pt[1] - OVERLAP * math.sin(a))
        dx = hitch[0] - t_centre[0]
        dy = hitch[1] - t_centre[1]
        out_pts.append(t_centre)
        out_heads.append(math.degrees(math.atan2(dy, dx)))
    return out_pts, out_heads

def articulation(tractor_head, trailer_head):
    """Takes in: the tractor and trailer headings.
    Does: measures the angle between them.
    Produces: the angle, in degrees. The limit is
    NOT in this function: the caller compares the
    measured angle to the working limit (50) and
    the old one (45), keeping both visible.
    The wrap is a fold, not a subtraction: a raw
    difference over 360 (trailer headings run to
    -180) used to come back negative, which read
    as under the limit. Fixed Nov 12 - wrap into
    0 to 360 first, then fold to 0 to 180."""
    d = abs(tractor_head - trailer_head) % 360.0
    if d > 180.0:
        d = 360.0 - d
    return d

def combo_check(points, headings,
                trailer_len=TRAILER_LEN):
    """Takes in: route points, their headings, and the
    trailer length. Does: follows the trailer along
    the route. Once the tractor is one lag into the
    yard, measures the articulation at every step,
    and checks at every step that all trailer corners
    sit on pavement and the trailer is not off the
    yard. The angle is reported against the working
    limit (50) and the old one (45) - both kept
    visible. Grass is the HARD fail: the trailer's
    corners on grass, a hard obstacle, or outside
    the yard fail, no matter the angle.
    Produces: (ok, first_checked_step, worst_angle,
    worst_step, first_over_45_step, first_over_45,
    first_over_50_step, first_over_50, first_fail,
    grass_corners, curb_contacts, first_curb).
    ok is: no fail AND no curb AND under 50.
    The 50 line is a judgment, not a wall: the
    angle is reported as measured, even past 50.
    Curb contacts are counted the same way as
    grass: a trailer corner within one curb
    width (0.15 m) of the pavement edge."""
    t_pts, t_heads = trailer_follow(points, headings,
                                    trailer_len)
    first = None
    worst = 0.0
    worst_step = None
    fo45 = None
    fa45 = None
    fo50 = None
    fa50 = None
    first_fail = None
    first_curb = None
    grass = 0
    curb = 0
    hard = building_cells() | trailer_cells()
    hard |= pc_parked()
    for i, (tp, th) in enumerate(zip(t_pts, t_heads)):
        if tp is None:
            continue
        if first is None:
            first = i
        ang = articulation(headings[i], th)
        if ang > worst:
            worst = ang
            worst_step = i
        if ang > ARTIC_OLD + 1e-9 and fo45 is None:
            fo45 = i
            fa45 = ang
        if ang > ARTIC_LIMIT + 1e-9 and fo50 is None:
            fo50 = i
            fa50 = ang
        corners = rect_corners(tp[0], tp[1], th,
                               trailer_len,
                               TRAILER_WID)
        for c in corners:
            cx = int(math.floor(c[0]))
            cy = int(math.floor(c[1]))
            if not (0 <= cx < YARD_WIDTH and
                    0 <= cy < YARD_HEIGHT):
                if first_fail is None:
                    first_fail = ("trailer outside yard",
                                  (i, c))
                continue
            if (cx, cy) in hard:
                if first_fail is None:
                    first_fail = ("trailer hard contact",
                                  (i, c, (cx, cy)))
                continue
            if point_blocked(c[0], c[1]):
                grass += 1
                if first_fail is None:
                    first_fail = ("trailer grass",
                                  (i, c, (cx, cy)))
            else:
                d = edge_distance(c[0], c[1])
                if d >= -CURB_W - 1e-9:
                    curb += 1
                    if first_curb is None:
                        first_curb = (i, c, round(-d, 2))
    ok = (first_fail is None and fo50 is None
          and curb == 0)
    return (ok, first, worst, worst_step, fo45, fa45,
            fo50, fa50, first_fail, grass, curb,
            first_curb)

def measure_turn(points, headings):
    """Takes in: the turn's points and headings.
    Does: measures the turn - its length and cost,
    its worst articulation and where, its first
    step over the old 45 and the working 50, its
    trailer grass corners and curb contacts, and
    its tractor grass and curb.
    Produces: a dict of the measured numbers."""
    length = preset_length(points)
    (ok_c, first_c, worst_c, wst_c, fo45_c,
     fa45_c, fo50_c, fa50_c, ff_c, gr_c,
     curb_c, first_curb_c) = combo_check(points,
                                         headings)
    (ok_ft, first_ft, foot_fail, gr_ft, ws_ft,
     wn_ft, curb_ft, first_curb_ft) = \
        footprint_check(points, headings)
    return {"length": length,
            "cost": int(round(10 * length)),
            "worst": worst_c, "worst_step": wst_c,
            "first_over_45": fo45_c,
            "first_over_45_deg": fa45_c,
            "first_over_50": fo50_c,
            "first_over_50_deg": fa50_c,
            "trailer_fail": ff_c,
            "trailer_grass": gr_c,
            "trailer_curb": curb_c,
            "first_curb": first_curb_c,
            "tractor_grass": gr_ft,
            "tractor_curb": curb_ft,
            "combo_ok": ok_c,
            "foot_ok": ok_ft}

def check_turn(points, headings, reported_len,
               reported_cost):
    """Takes in: the turn's points and headings,
    and the reported length and cost.
    Does: the continuous check first (start, end,
    segments, length), then the turn check (no
    90-degree hop), the fold check (no 90 in 5
    steps), then the measured turn: the cost must
    match 10 per metre, the articulation must
    stay under the working 50, and there must be
    no grass and no curb - tractor or trailer.
    Produces: (True, report) or (False, reason),
    where the report names the measured numbers."""
    ok, msg = check_continuous(points, reported_len)
    if not ok:
        return False, "continuous: " + msg
    ok_t, fail_t = turn_check(headings)
    if not ok_t:
        return False, "turn: " + str(fail_t)
    ok_f, fail_f = fold_check(headings)
    if not ok_f:
        return False, "fold: " + str(fail_f)
    m = measure_turn(points, headings)
    if m["cost"] != reported_cost:
        return False, (f"cost {reported_cost}, "
                       f"measured {m['cost']}")
    if m["first_over_50"] is not None:
        return False, (f"over the working 50 at step "
                       f"{m['first_over_50']} "
                       f"({m['first_over_50_deg']:.1f} "
                       "deg)")
    if m["trailer_fail"] is not None:
        return False, f"trailer: {m['trailer_fail']}"
    if m["trailer_curb"] > 0 or m["tractor_curb"] > 0:
        return False, f"curb: {m['first_curb']}"
    if m["tractor_grass"] > 0:
        return False, "tractor grass"
    report = (f"OK - {len(points) - 1} steps, "
              f"length {m['length']:.2f} m, cost "
              f"{m['cost']}, worst articulation "
              f"{m['worst']:.1f} deg at step "
              f"{m['worst_step']}, grass "
              f"{m['trailer_grass']}, curb "
              f"{m['trailer_curb']}")
    return True, report

def check_articulation(points, headings, claimed):
    """Takes in: the turn's points and headings,
    and a claimed worst articulation.
    Does: measures the worst articulation itself
    and compares it to the claim. A report that
    says the peak is lower than it really is
    does not pass - the checker re-measures.
    Produces: (True, 'OK') or (False, reason)."""
    m = measure_turn(points, headings)
    if abs(m["worst"] - claimed) > 0.05:
        return False, (f"claimed peak {claimed:.1f} "
                       f"deg, measured "
                       f"{m['worst']:.1f} deg at step "
                       f"{m['worst_step']}")
    return True, (f"OK - peak {m['worst']:.1f} deg at "
                  f"step {m['worst_step']}")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust any planner. For a grid route it checks:
# the route exists, starts at the start, ends at
# STOP, every step is one legal move on pavement,
# no heading jump over 45 degrees, at least
# MIN_STRAIGHT straights between arcs, and the
# total adds up. The facing check adds one more:
# the last heading must be the goal heading.
# The job check re-adds the whole job: the facing
# leg plus the two reverses at 170 each. Copied
# from the comparison and checker builds, plus
# the facing and job checks, which are new here.

def check_route(blocked, path, start, goal, reported):
    """Takes in: blocked cells, a route, a start, a goal,
    and a reported total cost.
    Does: checks the route starts/ends right, every step
    is one legal move on pavement, and the total adds up.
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

def price_path(path):
    """Takes in: a path.
    Does: adds up GetDistance for every step.
    Produces: the total cost."""
    total = 0
    for i in range(1, len(path)):
        total += get_distance(path[i - 1], path[i])
    return total

def check_hybrid(cells, headings, reported,
                 min_straight=MIN_STRAIGHT):
    """Takes in: Hybrid A* cells, its headings (0-7),
    and the reported cost. Does: checks the route
    starts/ends right, every step is one legal move
    on pavement, no heading jumps more than 45
    degrees, at least min_straight straights between
    arcs (the radius rule), and the total re-added
    with the Hybrid cost - straight 10, arc 14 -
    matches.
    Produces: (True, 'OK') or (False, reason)."""
    if not cells:
        return False, "no route to check"
    if cells[0] != START:
        return False, f"starts at {cells[0]}, not {START}"
    if cells[-1] != STOP:
        return False, f"ends at {cells[-1]}, not {STOP}"
    total = 0
    since = min_straight
    for i in range(1, len(cells)):
        px, py = cells[i - 1]
        x, y = cells[i]
        if (x, y) in BLOCKED:
            return False, f"step {i} {(x, y)} is blocked"
        dx, dy = x - px, y - py
        if abs(dx) > 1 or abs(dy) > 1:
            return False, (
                f"step {i} jumps from {cells[i-1]} to "
                f"{cells[i]} - not one cell"
            )
        turn = headings[i] - headings[i - 1]
        while turn > 4:
            turn -= 8
        while turn <= -4:
            turn += 8
        if abs(turn) > 1:
            return False, (
                f"step {i} turns {turn * 45} degrees - "
                "not an arc"
            )
        if turn != 0 and since < min_straight:
            return False, (
                f"step {i} arcs after only {since} "
                f"straights - radius rule needs "
                f"{min_straight}"
            )
        since = (0 if turn != 0 else
                 min(since + 1, min_straight))
        total += 10 if turn == 0 else 14
    if total != reported:
        return False, (f"total {reported}, measured "
                       f"{total}")
    return True, "OK"

def check_continuous(path, reported_len):
    """Takes in: a continuous route and a reported
    length. Does: checks the route starts at the gate
    and ends at STOP, every segment is clear of blocked
    cells, and the length adds up.
    Produces: (True, 'OK') or (False, reason)."""
    if not path:
        return False, "no route to check"
    if math.hypot(path[0][0] - (START[0] + 0.5),
                  path[0][1] - (START[1] + 0.5)) > 0.01:
        return False, "does not start at the gate"
    if math.hypot(path[-1][0] - (STOP[0] + 0.5),
                  path[-1][1] - (STOP[1] + 0.5)) > 0.01:
        return False, "does not end at STOP"
    for i in range(1, len(path)):
        if not segment_free(path[i - 1], path[i]):
            return False, f"segment {i} is blocked"
    length = 0.0
    for i in range(1, len(path)):
        length += math.hypot(path[i][0] - path[i - 1][0],
                             path[i][1] - path[i - 1][1])
    if abs(length - reported_len) > 0.01:
        return False, (f"length {reported_len:.2f}, "
                       f"measured {length:.2f}")
    return True, "OK"

def segment_free(a, b):
    """Takes in: two continuous points.
    Does: walks the segment in 0.1 steps and checks
    every sample point sits on pavement.
    Produces: True if the whole segment is clear."""
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    dist = math.hypot(dx, dy)
    steps = max(1, int(dist / 0.1) + 1)
    for i in range(steps + 1):
        t = i / steps
        if point_blocked(a[0] + dx * t, a[1] + dy * t):
            return False
    return True

def judge(name, points, headings, is_grid, cost=None,
          length=None):
    """Takes in: a route and how it was made.
    Does: runs every judge on it - turns, the fold,
    footprint, flow, deviation from the preset -
    AND the trailer: articulation, trailer corners,
    the whole combo.
    Produces: nothing, it prints the verdict."""
    ok_turn, turn_fail = turn_check(headings)
    ok_fold, fold_fail = fold_check(headings)
    (ok_foot, first, foot_fail, grass_n,
     worst_step, worst_n, curb_n,
     first_curb) = footprint_check(points,
                                   headings)
    against = flow_check(points)
    worst, avg = deviation_from_preset(points,
                                       PRESET_PTS)
    (ok_c, first_c, worst_c, wst_c, fo45_c, fa45_c,
     fo50_c, fa50_c, ff_c,
     gr_c, curb_c,
     first_curb_c) = combo_check(points, headings)
    print(f"--- {name} ---")
    if is_grid:
        print(f"  Steps: {len(points) - 1}, "
              f"cost: {cost}")
    else:
        print(f"  Segments: {len(points) - 1}, "
              f"length: {length:.2f} "
              f"(preset {PRESET_LEN:.2f})")
    print(f"  Turns: {'PASS' if ok_turn else 'FAIL'}"
          f"{'' if ok_turn else ' - ' + str(turn_fail)}")
    print(f"  Fold (90 deg in 5 steps): "
          f"{'PASS' if ok_fold else 'FAIL'}"
          f"{'' if ok_fold else ' - ' + str(fold_fail)}")
    foot_txt = ("none" if ok_foot else
                (str(foot_fail) if foot_fail is not None
                 else "curb " + str(first_curb)))
    curb_txt = ("none" if first_curb is None
                else str(first_curb))
    print(f"  Footprint 6x2.6 strict: "
          f"{'PASS' if ok_foot else 'FAIL'}"
          f" - first off-pavement corner "
          f"{foot_txt}"
          f" (first checked step {first})")
    print(f"  Grass overhang: {grass_n} corners total, "
          f"worst {worst_n} at step {worst_step}")
    print(f"  Curb (0.15 m): {curb_n} contacts, "
          f"first {curb_txt}")
    print(f"  Against the flow: {against} steps")
    print(f"  Off the preset: worst {worst:.2f} m, "
          f"avg {avg:.2f} m")
    if fo45_c is None:
        over45_txt = "none over the old 45"
    else:
        over45_txt = (f"first over 45 at step "
                      f"{fo45_c} ({fa45_c:.1f} deg)")
    if fo50_c is None:
        over50_txt = "none over the working 50"
    else:
        over50_txt = (f"first over 50 at step "
                      f"{fo50_c} ({fa50_c:.1f} deg)")
    print(f"  Combo 16.15 m trailer: "
          f"{'PASS' if ok_c else 'FAIL'} - worst "
          f"articulation {worst_c:.1f} deg at step "
          f"{wst_c}, {over45_txt}, {over50_txt}")
    print(f"    first checked step {first_c}, trailer "
          f"fail: {ff_c}, grass corners: {gr_c}, "
          f"curb: {curb_c}")



def check_hybrid_facing(cells, headings, reported,
                        goal_h=2,
                        min_straight=MIN_STRAIGHT):
    """Takes in: Hybrid A* cells, its headings
    (0-7), the reported cost, and the goal
    heading (2 = north). Does: the Hybrid check
    first - start, end, pavement, arcs, radius
    rule, total - then the facing: the last
    heading must be the goal heading. A route
    that ends at STOP facing east is the right
    cell with the wrong facing, and it FAILS.
    Produces: (True, 'OK') or (False, reason)."""
    if not cells:
        return False, "no route to check"
    if headings[-1] != goal_h:
        return False, (
            f"ends facing {DIR_NAMES[headings[-1]]}, "
            f"not {DIR_NAMES[goal_h]}")
    return check_hybrid(cells, headings, reported,
                        min_straight)



def check_hybrid_straight(cells, headings, reported,
                          goal_h=2, goal_straight=10,
                          min_straight=MIN_STRAIGHT):
    """Takes in: Hybrid A* cells, its headings
    (0-7), the reported cost, the goal heading
    (2 = north), and the goal straight run.
    Does: the facing check first - start, end,
    pavement, arcs, radius rule, total, last
    heading the goal heading - then the
    straight run: the last goal_straight
    headings must all be the goal heading, so
    the tractor drove the last 10 m straight.
    Produces: (True, 'OK') or (False, reason)."""
    ok, msg = check_hybrid_facing(
        cells, headings, reported, goal_h,
        min_straight)
    if not ok:
        return False, msg
    if len(headings) < goal_straight:
        return False, "route shorter than the run"
    for h in headings[-goal_straight:]:
        if h != goal_h:
            return False, (
                "last straight run is not all "
                f"{DIR_NAMES[goal_h]}")
    return True, "OK"


def check_job_total(facing_cost, reported):
    """Takes in: the facing leg's cost and the
    reported whole-job cost. Does: re-adds the
    job - the facing leg plus the line-up and
    the back-up, each 170 (17 steps at 10).
    Produces: (True, 'OK') or (False, reason)."""
    lu = price_path(LINEUP_CELLS)
    bu = price_path(BACKUP_CELLS)
    expect = facing_cost + lu + bu
    if reported != expect:
        return False, (f"job total {reported}, "
                       f"measured {expect}")
    return True, "OK"


def heading_runs(heads):
    """Takes in: Hybrid headings (0-7), one per
    cell. Does: compresses runs of the same
    heading, so the route's shape reads plainly:
    E 75, SE 11, S 11 is a dip, not a list.
    Produces: [(heading name, run length)]."""
    runs = []
    for h in heads[1:]:
        name = DIR_NAMES[h]
        if runs and runs[-1][0] == name:
            runs[-1][1] += 1
        else:
            runs.append([name, 1])
    return [(n, c) for n, c in runs]


print("Checker ready: it does not trust any planner.")
# --- CELL ---


# The preset - the driver's manoeuvre, the
# benchmark. East along the gate road, the bend
# as his square (two 45-degree arcs, 5-m
# straight), south down the east road, the bottom
# arc (R 10 m), west along the apron, the corner
# north (R 10 m), north up STOP's column to STOP,
# heading NORTH. The turns are arcs, not sharp
# corners. Copied from the comparison build.
# PINNED: BEND_EAST = 0.0 here, so the preset is
# the 158-step one this task specified. The
# comparison file has since baked in E 5 (168
# steps) - the preset job below is reconciled
# against that baked preset, not this pinned one.
# The job legs are the drawing's dotted line:
# STOP straight south to the line-up point
# (63, 18), then straight south into B7.

def arc_points(cx, cy, r, a0, a1, step=1.0):
    """Takes in: centre, radius, start/end angles
    (degrees, 0 = east, 90 = north), step length.
    Does: walks the arc from a0 to a1, one point per
    step - the heading changes by the turn over the
    step count, not in one jump.
    Produces: the points AFTER the start, up to and
    including the end (the caller has the start)."""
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
    Produces: the points AFTER the start, up to and
    including the end."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    n = max(1, int(round(length / step)))
    return [(x0 + dx * k / n, y0 + dy * k / n)
            for k in range(1, n + 1)]

def preset_points(bend_straight=BEND_STRAIGHT,
                    bend_east=BEND_EAST, bottom_r=BOT_R,
                    north_r=NORTH_R):
    """Takes in: the straight between the bend's
    two turns, in metres (5 m baked in), how
    far east the first turn starts (5 m baked
    in - the best-margin combo, Nov 13; the
    bend sweep holds E = 0 to measure each knob
    alone, see below), the bottom arc radius
    (10 m baked in - the bottom fix, Nov 13;
    the sweep varies it, STEP 0 uses 6 m), and
    the north turn radius (10 m baked in - the
    turn into STOP, swept Nov 13).
    Does: builds the driver's preset as a smooth
    route - straights and arcs, no sharp corners.
    East along the gate road, then the bend as a
    SQUARE with rounded corners (his idea, knob 1):
    a 45-degree arc, a straight, a 45-degree arc -
    the straight lets the trailer catch up and
    straighten out before the second turn, so it
    does not cut the corner onto the grass. South
    down the east road, an arc west at the bottom
    (R 10 m - the turn starts earlier so the west
    leg stays at y = 14.5), west along the apron,
    then a corner north (R 10 m) and north up
    STOP's column to STOP - the drawing's loop,
    east, south, west, north, ending at STOP
    heading NORTH. The old end (a 180-degree
    semi-circle and east along the gate road) is
    gone: the drawing's final leg into STOP heads
    north, not east, and the truck is never on
    the gate road east of STOP. Facing at STOP is
    north - the truck reverses south from there.
    Produces: the continuous points, cell centres."""
    c45 = math.cos(math.radians(45.0))
    a1x = 91.5 + bend_east + ARC_R * c45
    a1y = 29.5 + ARC_R * c45
    d = bend_straight * c45
    sx = a1x + d
    sy = a1y - d
    cx2 = sx - ARC_R * c45
    cy2 = sy - ARC_R * c45
    exit_x = cx2 + ARC_R
    exit_y = cy2
    pts = [(START[0] + 0.5, START[1] + 0.5)]
    pts += straight_pts(10.5, 35.5, 91.5 + bend_east,
                        35.5)
    pts += arc_points(91.5 + bend_east, 29.5, ARC_R,
                      90.0, 45.0)
    pts += straight_pts(a1x, a1y, sx, sy)
    pts += arc_points(cx2, cy2, ARC_R, 45.0, 0.0)
    pts += straight_pts(exit_x, exit_y, exit_x,
                        14.5 + bottom_r)
    pts += arc_points(exit_x - bottom_r,
                      14.5 + bottom_r, bottom_r,
                      0.0, -90.0)
    pts += straight_pts(exit_x - bottom_r, 14.5,
                        63.5 + north_r, 14.5)
    pts += arc_points(63.5 + north_r,
                      14.5 + north_r, north_r,
                      270.0, 180.0)
    pts += straight_pts(63.5, 14.5 + north_r,
                        63.5, 35.5)
    return pts

def preset_length(path_pts):
    """Takes in: the preset points.
    Does: adds up the straight-line length between
    them. Produces: that length."""
    total = 0.0
    for i in range(1, len(path_pts)):
        total += math.hypot(
            path_pts[i][0] - path_pts[i - 1][0],
            path_pts[i][1] - path_pts[i - 1][1])
    return total

def lineup_points():
    """Takes in: nothing.
    Does: builds the line-up as the drawing shows
    it - straight south from STOP (63, 35) to
    the line-up point (63, 18), 17 steps. No turn
    in it at all: the truck faces north at STOP
    and reverses south, so the line-up is the
    drawing's dotted line, STOP to B7, straight
    south. The back-up continues the same line.
    Produces: the continuous points, cell centres,
    in the order driven (south)."""
    pts = [(STOP[0] + 0.5, STOP[1] + 0.5)]
    pts += straight_pts(63.5, 35.5, 63.5, 18.5)
    return pts


PRESET_PTS = preset_points()
PRESET_LEN = preset_length(PRESET_PTS)
PRESET_COST = int(round(10 * PRESET_LEN))
print(f"Preset path length (continuous): {PRESET_LEN:.2f}")
print(f"Preset steps: {len(PRESET_PTS) - 1}, "
      f"cost (10 per metre): {PRESET_COST}")
# The baked preset, for the preset-job comparison
# below: the same turn with the first turn 5 m
# further forward (E = 5), as the comparison file
# now bakes it in. Measured here, not assumed.
BAKED_PTS = preset_points(bend_east=5.0)
BAKED_LEN = preset_length(BAKED_PTS)
BAKED_COST = int(round(10 * BAKED_LEN))
BAKED_STEPS = len(BAKED_PTS) - 1
BAKED_WORST = combo_check(
    BAKED_PTS, headings_of(BAKED_PTS))[2]
print(f"Baked preset (E = 5): {BAKED_STEPS} steps, "
      f"{BAKED_LEN:.2f} m, cost {BAKED_COST}, worst "
      f"articulation {BAKED_WORST:.1f} deg")
LINEUP_CELLS = [(63, y) for y in range(35, 17, -1)]
BACKUP_CELLS = [(63, y) for y in range(18, 0, -1)]
print("Line-up cells:", len(LINEUP_CELLS) - 1,
      "steps, cost", price_path(LINEUP_CELLS))
print("Back-up cells:", len(BACKUP_CELLS) - 1,
      "steps, cost", price_path(BACKUP_CELLS))
# --- CELL ---


# Run the benchmark first, then the three stages.
# Predict first: the bare goal finds the lane run
# (53/530, facing east). The facing goal must come
# UP STOP's column, so it costs more - how much
# more, and what shape? The job adds the two
# reverses. Run it and see.
judge("Driver preset (the benchmark)", PRESET_PTS,
      headings_of(PRESET_PTS), False, length=PRESET_LEN)

print("=== Stage 1 - bare goal cell ===")
cells_b, heads_b, cost_b = hybrid_astar(
    BLOCKED, START, STOP)
print("  Steps:", len(cells_b) - 1, "Cost:", cost_b)
print("  Final heading:", DIR_NAMES[heads_b[-1]])
print("  Heading runs:", heading_runs(heads_b))
print("  Route:", cells_b)
pts_b = [(c[0] + 0.5, c[1] + 0.5) for c in cells_b]
heads_b_deg = [h * 45.0 for h in heads_b]
judge("Bare goal cell (the lane run)", pts_b,
      heads_b_deg, True, cost=cost_b)

print("=== Stage 2 - goal cell AND facing north ===")
cells_f, heads_f, cost_f = hybrid_astar(
    BLOCKED, START, STOP, goal_h=2)
print("  Steps:", len(cells_f) - 1, "Cost:", cost_f)
print("  Final heading:", DIR_NAMES[heads_f[-1]])
print("  Heading runs:", heading_runs(heads_f))
print("  Route:", cells_f)
pts_f = [(c[0] + 0.5, c[1] + 0.5) for c in cells_f]
heads_f_deg = [h * 45.0 for h in heads_f]
judge("Facing north at STOP", pts_f, heads_f_deg,
      True, cost=cost_f)
t_pts_f, t_heads_f = trailer_follow(pts_f, heads_f_deg)
arr_f = articulation(heads_f_deg[-1], t_heads_f[-1])
hd_p = headings_of(PRESET_PTS)
t_pts_p, t_heads_p = trailer_follow(PRESET_PTS, hd_p)
arr_p = articulation(hd_p[-1], t_heads_p[-1])
print(f"  At STOP: tractor {heads_f_deg[-1]:.0f} deg, "
      f"trailer {t_heads_f[-1]:.1f} deg, "
      f"articulation {arr_f:.1f} deg")
print(f"  Preset at STOP: tractor {hd_p[-1]:.0f} deg, "
      f"trailer {t_heads_p[-1]:.1f} deg, "
      f"articulation {arr_p:.1f} deg")
print("  The planner's route arrives folded: the last")
print("  arc (NE to N) folds the trailer, and only")
print("  one step of north follows it. The preset's")
print("  last 11 m are straight north, so its trailer")
print("  arrives straight - and the reverse can start.")

print("=== Stage 3 - goal cell AND facing north AND")
print("    trailer straight (last 10 m straight) ===")
cells_s, heads_s, cost_s = hybrid_astar(
    BLOCKED, START, STOP, goal_h=2,
    goal_straight=GOAL_STRAIGHT)
if cells_s is None:
    print("  NO ROUTE - the planner finds nothing")
    print("  with the trailer straight. That is the")
    print("  result, not a failure: the goal asks")
    print("  for 10 m of straight north into STOP,")
    print("  and no route on this grid meets it.")
    print("  The job cannot start - there is no")
    print("  straight leg to start it from.")
    pts_s = None
    heads_s_deg = None
    arr_s = None
else:
    print("  Steps:", len(cells_s) - 1, "Cost:", cost_s)
    print("  Final heading:", DIR_NAMES[heads_s[-1]])
    print("  Heading runs:", heading_runs(heads_s))
    print("  Route:", cells_s)
    pts_s = [(c[0] + 0.5, c[1] + 0.5)
             for c in cells_s]
    heads_s_deg = [h * 45.0 for h in heads_s]
    judge("Trailer straight at STOP", pts_s,
          heads_s_deg, True, cost=cost_s)
    t_pts_s, t_heads_s = trailer_follow(
        pts_s, heads_s_deg)
    arr_s = articulation(heads_s_deg[-1],
                         t_heads_s[-1])
    print(f"  At STOP: tractor {heads_s_deg[-1]:.0f} "
          f"deg, trailer {t_heads_s[-1]:.1f} deg, "
          f"articulation {arr_s:.1f} deg")
    print("  (the rule asked for 10 m straight north;")
    print("  the trailer judge MEASURED the arrival -")
    print("  the two must agree, or the rule is wrong.)")
    print("  The facing route arrives folded because")
    print("  its last arc (NE to N) is followed by")
    print("  only one step of north. This route turns")
    print("  onto STOP's column earlier and drives")
    print("  north 10 m, so the trailer straightens")
    print("  out before arrival - like the preset's")
    print("  last 11 m straight north.")

print("=== Stage 4 - the job (from the straight leg) ===")
print("  The straight leg ends at STOP heading north")
print("  with the trailer straight, so the job can")
print("  start: line-up, then back-up. Both are")
print("  reverses - the truck faces north and moves")
print("  south. This planner has no reverse move, so")
print("  the reverses are NOT planned: they are the")
print("  driver's straight lines, checked, not")
print("  found. The job is a waypoint sequence, and")
print("  the planner only finds its first leg.")
lu_cost = price_path(LINEUP_CELLS)
bu_cost = price_path(BACKUP_CELLS)
if cells_s is None:
    print("  Job: NO straight leg, so no job total.")
    job_steps = None
    job_cost = None
else:
    job_steps = (len(cells_s) - 1) + 17 + 17
    job_cost = cost_s + lu_cost + bu_cost
    print(f"  Job: straight leg {len(cells_s) - 1} "
          f"steps, cost {cost_s}, + line-up 17/"
          f"{lu_cost} + back-up 17/{bu_cost} = "
          f"{job_steps} steps, cost {job_cost}")
baked_job_steps = BAKED_STEPS + 17 + 17
baked_job_cost = BAKED_COST + lu_cost + bu_cost
print(f"  Preset job (baked E = 5): {BAKED_STEPS} + "
      f"17 + 17 = {baked_job_steps} steps, cost "
      f"{BAKED_COST} + 170 + 170 = {baked_job_cost}")
if cells_s is not None:
    ok_jf, msg_jf = check_hybrid_straight(
        cells_s, heads_s, cost_s, goal_h=2,
        goal_straight=GOAL_STRAIGHT)
    print(f"  Job leg 1 (drive to STOP, trailer "
          f"straight): {'PASS' if ok_jf else 'FAIL'}"
          f" - {msg_jf}")
ok_jl, msg_jl = check_route(
    BLOCKED, LINEUP_CELLS, STOP, LINEUP, lu_cost)
print(f"  Job leg 2 (line-up, reverse south): "
      f"{'PASS' if ok_jl else 'FAIL'} - {msg_jl}")
ok_jb, msg_jb = check_route(
    BLOCKED, BACKUP_CELLS, LINEUP, B7, bu_cost)
print(f"  Job leg 3 (back-up into B7): "
      f"{'PASS' if ok_jb else 'FAIL'} - {msg_jb}")
pts_l = lineup_points()
pts_lc = list(reversed(pts_l))
hd_lc = [90.0] * len(pts_lc)
(ok_lc, first_lc, worst_lc, wst_lc, fo45_lc,
 fa45_lc, fo50_lc, fa50_lc, ff_lc, gr_lc,
 curb_lc, first_curb_lc) = combo_check(pts_lc, hd_lc)
print(f"  Line-up reverse (facing north): worst "
      f"articulation {worst_lc:.1f} deg at step "
      f"{wst_lc}, first checked step {first_lc}, "
      f"fail {ff_lc}, grass corners {gr_lc}, "
      f"curb {curb_lc}")
print("  (expect 0.0 deg - a straight line has no")
print("  turn in it, so the trailer never swings.)")
print("  The bare lane run ends facing "
      f"{DIR_NAMES[heads_b[-1]]} - it cannot start "
      "the line-up reverse, which needs north.")
print("--- The stages, side by side ---")
print(f"  Bare goal: {len(cells_b) - 1} steps, cost "
      f"{cost_b}, ends {DIR_NAMES[heads_b[-1]]}")
print(f"  Facing north: {len(cells_f) - 1} steps, "
      f"cost {cost_f}, ends {DIR_NAMES[heads_f[-1]]}, "
      f"arrives folded 47.5 deg")
if cells_s is not None:
    print(f"  Trailer straight: {len(cells_s) - 1} "
          f"steps, cost {cost_s}, ends "
          f"{DIR_NAMES[heads_s[-1]]}, arrives "
          f"{arr_s:.1f} deg")
    print(f"  Job (straight + reverses): {job_steps} "
          f"steps, cost {job_cost}")
else:
    print("  Trailer straight: NO ROUTE")
    print("  Job (straight + reverses): no job")
print(f"  Preset (baked E = 5): {BAKED_STEPS} steps, "
      f"cost {BAKED_COST}, worst {BAKED_WORST:.1f}")
print(f"  Preset job (baked E = 5): {baked_job_steps} "
      f"steps, cost {baked_job_cost}")
# --- CELL ---


# The checker must also CATCH bad reports. Six fakes:
# 1. A doctored total for the straight route.
if cells_s is not None:
    ok_f1, msg_f1 = check_hybrid_straight(
        cells_s, heads_s, cost_s + 10, goal_h=2,
        goal_straight=GOAL_STRAIGHT)
    print(f"Fake 1 - doctored straight total: "
          f"{'PASS' if ok_f1 else 'FAIL'} - {msg_f1}")
    print("  (expect FAIL - the measured total is real.)")
else:
    print("Fake 1 - skipped, no straight route.")
# 2. A doctored peak for the facing route - the
#    claim is 0.0 degrees, as if the dip had no
#    turn in it at all.
ok_f2, msg_f2 = check_articulation(
    pts_f, heads_f_deg, 0.0)
print(f"Fake 2 - doctored peak (claims 0.0 deg): "
      f"{'PASS' if ok_f2 else 'FAIL'} - {msg_f2}")
print("  (expect FAIL - the checker re-measures the "
      "peak itself.)")
# 3. A route that cuts the grass - north across the
#    grass above the lane, east, then south to STOP.
fake_grass = ([(10, y) for y in range(35, 41)]
              + [(x, 40) for x in range(11, 64)]
              + [(63, y) for y in range(39, 34, -1)])
ok_f3, msg_f3 = check_route(
    BLOCKED, fake_grass, START, STOP,
    price_path(fake_grass))
print(f"Fake 3 - grass-cutting route: "
      f"{'PASS' if ok_f3 else 'FAIL'} - {msg_f3}")
print("  (expect FAIL - step 28, (33, 40), is grass:")
print("  north of the lane past the west block.)")
# 4. A route that jumps two cells.
fake_jump = [START, (12, 35), STOP]
ok_f4, msg_f4 = check_route(
    BLOCKED, fake_jump, START, STOP,
    price_path(fake_jump))
print(f"Fake 4 - jumping route: "
      f"{'PASS' if ok_f4 else 'FAIL'} - {msg_f4}")
print("  (expect FAIL - (10, 35) to (12, 35) is 2 m.)")
# 5. The bare lane run, claimed facing north.
ok_f5, msg_f5 = check_hybrid_facing(
    cells_b, heads_b, cost_b, goal_h=2)
print(f"Fake 5 - lane run claimed facing north: "
      f"{'PASS' if ok_f5 else 'FAIL'} - {msg_f5}")
print("  (expect FAIL - it ends facing east. The")
print("  cell is right and the facing is wrong.)")
# 6. A doctored job total.
if cells_s is not None:
    ok_f6, msg_f6 = check_job_total(
        cost_s, job_cost + 10)
    print(f"Fake 6 - doctored job total: "
          f"{'PASS' if ok_f6 else 'FAIL'} - {msg_f6}")
    print("  (expect FAIL - the job re-adds to "
          "straight + 170 + 170.)")
else:
    print("Fake 6 - skipped, no straight route.")
# Controls (must PASS): the real facing route, the
# real job total, the preset itself, and - when
# there is one - the real straight route and its
# measured peak.
ok_c1, msg_c1 = check_hybrid_facing(
    cells_f, heads_f, cost_f, goal_h=2)
print(f"Control - facing route as reported: "
      f"{'PASS' if ok_c1 else 'FAIL'} - {msg_c1}")
if cells_s is not None:
    ok_c2, msg_c2 = check_job_total(
        cost_s, job_cost)
    print(f"Control - job total as reported: "
          f"{'PASS' if ok_c2 else 'FAIL'} - {msg_c2}")
ok_c3, msg_c3 = check_continuous(PRESET_PTS, PRESET_LEN)
print(f"Control - preset route: "
      f"{'PASS' if ok_c3 else 'FAIL'} - {msg_c3}")
if cells_s is not None:
    ok_c4, msg_c4 = check_hybrid_straight(
        cells_s, heads_s, cost_s, goal_h=2,
        goal_straight=GOAL_STRAIGHT)
    print(f"Control - straight route as reported: "
          f"{'PASS' if ok_c4 else 'FAIL'} - {msg_c4}")
    worst_s = combo_check(pts_s, heads_s_deg)[2]
    ok_c5, msg_c5 = check_articulation(
        pts_s, heads_s_deg, worst_s)
    print(f"Control - straight peak as measured: "
          f"{'PASS' if ok_c5 else 'FAIL'} - {msg_c5}")
print("  (expect all PASS - the checker is not "
      "just failing everything.)")
# --- CELL ---


def draw_four():
    """Takes in: nothing.
    Does: draws the yard once, with all four
    routes on it - the bare lane run in blue,
    the facing-north route in magenta, the
    straight-trailer route in cyan, the driver
    preset in red, and the job legs (STOP to B7)
    as a green dotted line. Truck rectangle
    6 x 2.6 at the start, facing east, arrow
    east. Produces: the plot."""
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    pc = pc_parked()
    fig, ax = plt.subplots()
    for y in range(YARD_HEIGHT):
        for x in range(YARD_WIDTH):
            if (x, y) in trailers:
                shade = "black"
            elif (x, y) in building:
                shade = "dimgrey"
            elif (x, y) in pc:
                shade = "royalblue"
            elif (x, y) in paved:
                shade = "tan"
            else:
                shade = "lightgreen"
            ax.add_patch(
                plt.Rectangle((x, y), 1, 1,
                              facecolor=shade))
    ax.plot([p[0] for p in pts_b],
            [p[1] for p in pts_b],
            color="blue", marker="o", markersize=2,
            label="bare goal cell (lane run)")
    ax.plot([p[0] for p in pts_f],
            [p[1] for p in pts_f],
            color="magenta", marker="o", markersize=2,
            label="facing north at STOP (planner)")
    if pts_s is not None:
        ax.plot([p[0] for p in pts_s],
                [p[1] for p in pts_s],
                color="cyan", marker="o", markersize=2,
                label="trailer straight at STOP (planner)")
    ax.plot([p[0] for p in PRESET_PTS],
            [p[1] for p in PRESET_PTS],
            color="red", marker="o", markersize=2,
            label="driver preset (158/1568)")
    ax.plot([63.5, 63.5], [35.5, 1.5],
            color="green", linestyle="dotted",
            linewidth=2,
            label="job legs: line-up + back-up")
    ax.add_patch(
        plt.Rectangle((START[0], START[1]), 1, 1,
                      facecolor="green"))
    ax.add_patch(
        plt.Rectangle((STOP[0], STOP[1]), 1, 1,
                      facecolor="gold"))
    ax.add_patch(
        plt.Rectangle((B7[0], B7[1]), 1, 1,
                      facecolor="red"))
    ax.add_patch(
        plt.Rectangle((7.5, 34.2), 6, 2.6,
                      facecolor="orange",
                      edgecolor="darkorange",
                      linewidth=2, alpha=0.6))
    ax.annotate("", xy=(14.5, 35.5),
                xytext=(13.5, 35.5),
                arrowprops=dict(arrowstyle="->",
                                color="navy", lw=2))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xticks(range(0, YARD_WIDTH + 1, 10))
    ax.set_yticks(range(0, YARD_HEIGHT + 1, 10))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title("Yard A - bare vs facing vs straight vs preset"
                 "\ntan = pavement, green = "
                 "grass (no-drive), blue = PC")
    plt.show()


draw_four()
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. The facing route arrives folded 47.5 degrees;
#    the straight route arrives at 0.0 degrees.
#    What did the straight rule change about the
#    ROUTE - where does it go that the facing route
#    does not, and why does that straighten the
#    trailer? (Clue: the last 10 m straight north;
#    the trailer lag is 9.575 m.)
# 2. The straight route costs 646 against the facing
#    route's 556 - 90 more. What does the extra 90
#    buy - and why is it far cheaper than the
#    preset's own drive to STOP (168 steps, cost
#    1668)? (Clue: the preset buys the whole turn;
#    the straight route buys only the arrival.)
# 3. The worst articulation on the straight route is
#    still 47.5 degrees - at step 54, early in the
#    north run. The fix did NOT remove the fold.
#    What did it do instead? (Clue: the fold
#    happens, then the trailer straightens over the
#    10 m. The arrival is what the reverse needs.)
# 4. The checker has a new check (the straight run).
#    What does it check that the facing check does
#    not - and which fake would pass if it only
#    checked the facing? (Clue: a route that ends
#    facing north after 1 m of north - the facing
#    check passes it, the straight check fails it.)
# 5. The planner still plans the tractor only,
#    forward only. What would it need to plan the
#    reverse - and why is the straight arrival the
#    thing the reverse needs? (Clue: the reverse
#    assumes the trailer straight; a reverse needs
#    the trailer to LEAD, not follow.)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
#
# One change to try himself, prediction first: in
# the straight run, set GOAL_STRAIGHT to 5 instead
# of 10. Predict what the planner finds - does the
# trailer still arrive straight? (Clue: 5 m is less
# than the trailer lag of 9.575 m.) The answer is
# withheld - run it and see.
print("Done. This draft closes when you can explain, in")
print("your own words: what the straight run adds,")
print("what it costs, and why the trailer arrives")
print("straight at STOP this time.")
