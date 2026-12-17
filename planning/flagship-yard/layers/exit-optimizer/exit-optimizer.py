# Exit optimizer
# Yard A: a food distribution yard known to the
# driver. NEVER use real company, site, street
# or town names anywhere in this file. Whole
# yard 226 x 83 m, 1-m cells. TO SCALE.
#
# THE PROBE. The truck has pulled out of B7 and
# sits at STOP (63, 35), facing NORTH. This file
# asks one question: what route does the best
# planner find from STOP out the gate - and how
# does it compare with the driver's exit,
# straight west on the far lane? The driver will
# show the real path out later. That showing is
# the ground truth this gets measured against.
# Until then the optimizer's route is a
# PREDICTION, not the answer. If the optimizer
# finds a route the driver would not take, this
# file says so.
#
# THE OPTIMIZER IS HYBRID A*. Hybrid A* leads
# this experiment: it moves a truck with a
# heading, and a turn is an arc, not a hop. Plain
# A* stays ONLY as the baseline - what the
# cheapest-only planner does, moving cells with
# no heading at all. A* finds the driver's exit
# exactly (63 steps, cost 634). That is the
# baseline to beat, not the result. The result
# is what Hybrid finds - and Hybrid, given a
# facing to arrive with, finds NO drivable exit
# from STOP as modelled.
#
# THE FACING GOAL. A drivable exit needs a
# facing, not just a cell: the truck must arrive
# at the gate heading WEST, out the gate. So the
# Hybrid goal is EXIT (0, 36) heading WEST. The
# cell-only goal (any heading) runs beside it,
# to ask: is the facing the blocker, or is the
# yard? Both find no path - so the facing is
# NOT the blocker. The yard is.
#
# THE TARGET. The gate is the gap in the west
# fence, x = 0, y 34-37 - the only opening the
# map models. The map does NOT pin which half
# of the 4-m lane is the exit lane: it models
# one lane, no divider, no marked exit side.
# So the target is a MODEL CHOICE, his to
# confirm: EXIT (0, 36). Why this cell: the
# enter side is the south half - START (10, 35)
# sits there, eastbound on the right. The exit
# side, westbound on the right, is the north
# half, y 36-37. (0, 36) is the exit-half cell
# at the gate whose tractor footprint stays on
# lane pavement. (0, 37) does NOT: its corners
# reach y 38.8, and y 38 at x 0-3 is grass.
# If he says the exit lane is the south half,
# the target moves to (0, 34) and the A* cost
# is the same, 634 - the map is symmetric.
#
# THE PULL-OUT, CORRECTED. An earlier note said
# B7 to STOP is 5 steps. That is the small-grid
# Layer 5 number, where STOP sat 5 cells north
# of B7. On THIS map STOP is 34 cells north of
# B7: line-up 17 steps STOP to (63, 18), plus
# back-up 17 steps to B7. The pull-out is the
# same line run backwards: 34 steps, not 5.
# This file checks that straight line (34
# steps, PASS) and takes the exit from STOP.
#
# THE BENCHMARK. The driver's preset, in from
# the gate to STOP: 178 steps, 176.82 m, cost
# 1768, worst articulation 34.9 deg at step 106
# (the bend's square). The lane run (A* /
# Hybrid, bare goal cell): 53 steps, cost 530.
# The exit is the other half of the trip: STOP
# back out the gate. Articulation working
# limit 50 deg, old 45 shown - never hidden.
# Grass is a HARD no-drive, curb too.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the
# start, with an arrow for the direction. Check
# the facing matches the direction of travel.
# Run the code and check the numbers before you
# send it. If I catch an error, fix it once
# and stop.
#
# SOURCE OF TRUTH: the comparison file - its
# map, preset, footprint/combo checks and
# planner code are reused here, not reinvented.
# Credit: A* from Sebastian Lague's A* series
# (Eps 1-2); weights from Episode 6; turns as
# arcs from Hybrid A* (Days 15-16); RRT from
# Steven LaValle's Planning Algorithms (1998).
# This is our own small version, built on the
# Days 4-7 planner.
#
import heapq
import math
import matplotlib.pyplot as plt

YARD_WIDTH = 226
YARD_HEIGHT = 83
START = (10, 35)   # T, the gate, enter lane
STOP = (63, 35)    # the gate road, north of B7
B7 = (63, 1)       # the open bay, on the dock face
EXIT = (0, 36)     # the gate, exit half - MODEL
                   # CHOICE, his to confirm (see
                   # header: the map does not pin
                   # which half is the exit lane)
MIN_STRAIGHT = 10  # radius rule: straights per arc
TRACTOR_LEN = 6.0
TRACTOR_WID = 2.6
OVERLAP = 1.5      # trailer front onto the tractor
TRAILER_LEN = 16.15
TRAILER_WID = 2.6
ARTIC_LIMIT = 50.0   # the working limit, his call
ARTIC_OLD = 45.0     # the old limit, kept visible
COUPLING_LO = 45.0   # fifth wheels allow 45-60 deg
COUPLING_HI = 60.0
CURB_W = 0.15        # curb width, m - a choice
# --- CELL ---


def paved_cells():
    """Takes in: nothing.
    Does: lists the pavement - the enter lane in,
    the bend shoulder, the open swing block, the
    apron, and the open space at the west end, up
    to the gate road. What is not listed here is
    grass, no-drive. North of the lane, y 42-81,
    is grass. The parking lot north of the lane
    at STOP (x 60-67, y 38-39) is a MODEL GUESS
    - the satellite shows pavement there, he
    checks it.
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
            paved.add((x, y))       # STOP - a MODEL GUESS
    for x in range(1, 226):         # swing block, open
        for y in range(18, 34):
            paved.add((x, y))
    for x in range(1, 226):         # apron, 19 deep
        for y in range(2, 21):
            paved.add((x, y))
    for x in range(1, 33):          # west block, open
        for y in range(2, 42):      # space to the gate
            paved.add((x, y))       # road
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
    3 m wide, two rows deep. B7 itself is open.
    Produces: a set of (x, y) trailer cells."""
    cells = set()
    for c in (55, 59, 67, 71):
        for x in (c - 1, c, c + 1):
            for y in (0, 1):
                cells.add((x, y))
    return cells


def pc_parked():
    """Takes in: nothing.
    Does: lists PC parked in its space on the bend
    - 22 m long, 3 m wide, 1 m clear of the lane
    edge. The 1 m is a model guess: a parked combo
    sits the far side of the curb. Its exact spot
    and offset are his to confirm.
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
    in. North edge y = 82, the full width. The
    fence line is a MODEL GUESS - he checks it.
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
    trailers, PC. B7 is kept open: it is the bay,
    not a wall.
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


# PC parked: the preset scenario. The road is open.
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
print("Setup done. Yard is 226 x 83 m, 1-m cells, the")
print("whole yard - no quadrant limit. STOP (63, 35)")
print("facing north, B7 (63, 1), EXIT (0, 36) - the")
print("gate, exit half, a MODEL CHOICE: the map does")
print("not pin which half of the lane is the exit")
print("lane. Benchmark: the driver's preset in, 178")
print("steps, 176.82 m, cost 1768 - worst 34.9 deg")
print("at step 106 (the bend's square). The exit is")
print("the probe: STOP out the gate.")
# --- CELL ---


# Planner 1 - A* on the grid, the baseline.
# The cheapest-only planner, Days 4-7 and 19-23.
# Eight moves: straight 10, diagonal 14. The
# guess (h) is GetDistance only. It never counts
# MORE than the real cost left, so A* still finds
# the cheapest route. Blocked cells are never
# entered. If the waiting list runs out, there
# is no path - and that is an answer.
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


print("Planner 1 ready: A* on the grid, eight moves.")
# --- CELL ---


# THE OPTIMIZER - Hybrid A*. Heading states, a turn
# is an arc, not a hop. The state is (cell, heading,
# since), with 8 headings: E, NE, N, NW, W, SW, S,
# SE. From a heading you can go straight (same
# heading, cost 10) or turn 45 degrees left or
# right WHILE moving one cell (an arc, cost 14).
# No turn in place, no reverse, no 90-degree hop
# in one step: a real truck cannot do that. Start
# heading north, at STOP - the truck faces north
# there, and the exit turns left. Goal is the EXIT
# cell heading WEST - a drivable exit needs a
# facing, and the truck leaves the gate facing
# west, not sideways. The cell-only goal (any
# heading) runs beside it, to ask whether the
# facing is the blocker. The guess (h) is
# GetDistance only. Every move costs 10 or more,
# and GetDistance never counts more than the real
# cost left, so the cheapest route found is still
# the cheapest under this cost.
#
# THE RADIUS RULE: at least min_straight straight
# moves between arcs - 10 here, about a 10-m radius.
# "Since" counts the straights since the last arc, and
# an arc is allowed only once it reaches 10. The
# start counts as already straight: the truck has
# been driving in from the bays. A tighter turn than
# this is a fold, not a turn a truck can drive - see
# the fold check below. This rule is what makes the
# planner find the wide swing instead of the corners.
# The sweep below runs the rule from 9 down to 2,
# then the diagnostic run sets it to 1, to ask:
# is the rule the blocker, or is the yard?
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1),
        (-1, 0), (-1, -1), (0, -1), (1, -1)]
DIR_NAMES = ["E", "NE", "N", "NW",
             "W", "SW", "S", "SE"]


def hybrid_astar(blocked, start, goal, start_h,
                 min_straight=MIN_STRAIGHT,
                 goal_h=None):
    """Takes in: the blocked cells, a start, a goal,
    a start heading (0 = east, 2 = north), the
    straights needed between arcs (10, the radius
    rule - about a 10-m radius), and the heading
    the truck must have at the goal (4 = west, or
    None for any heading - the cell-only goal).
    Does: A* over (cell, heading, since) states,
    straight 10, 45-degree arc 14, at least
    min_straight straights between arcs.
    Produces: (cells, headings, total cost), or
    (None, None, None) if no path exists. No path
    under this rule is an answer: a truck that
    cannot turn on a point cannot turn here at
    all, on this map."""
    start_state = (start[0], start[1], start_h,
                   min_straight)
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
        x, y, h, since = state
        if (x, y) == goal and (goal_h is None
                               or h == goal_h):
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
            if is_arc and since < min_straight:
                continue
            since2 = (0 if is_arc else
                      min(since + 1, min_straight))
            dx, dy = DIRS[step_h]
            nxt = (x + dx, y + dy, step_h, since2)
            if not (0 <= nxt[0] < YARD_WIDTH):
                continue
            if not (0 <= nxt[1] < YARD_HEIGHT):
                continue
            if (nxt[0], nxt[1]) in blocked:
                continue
            new_g = g_score[state] + cost
            if nxt not in g_score or new_g < g_score[nxt]:
                g_score[nxt] = new_g
                came_from[nxt] = state
                counter += 1
                f = new_g + get_distance(
                    (nxt[0], nxt[1]), goal)
                heapq.heappush(open_list,
                               (f, counter, nxt))
    return None, None, None


print("Lead planner ready: Hybrid A*, heading states,")
print("straight 10, 45-degree arc 14, radius rule:")
print("at least 10 straights between arcs (about 10 m).")
print("Goal takes a facing: EXIT heading WEST.")
# --- CELL ---

def headings_of(path):
    """Takes in: a list of cells or points.
    Does: works out the heading the route took INTO
    each cell, in degrees - east is 0, north is 90.
    That is the heading the truck HAS at that cell,
    not the direction of the next step. The first
    cell takes the first step's heading - it has
    not moved yet. So the turn from facing north
    at STOP into the first diagonal is read from
    that first step, not modelled on its own.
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
    same way, with the first one named. NOTE: at
    the gate the truck is LEAVING, so its nose is
    past x = 0 by design - corners past the gate
    read as outside the yard, and the judge below
    reports them as the exit, not as a fail.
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
    cut, not a turn. The exit turns 90 degrees over
    2 steps (north to north-west to west) - 90 in
    the first 5-step window when the true start
    heading (north, at STOP) is counted, so the
    exit turn FAILS this check. That is the
    finding, not a bug: the standing turn at STOP
    is tighter than the rule, which was written
    for driving turns. His showing decides how
    the real turn spreads.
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


def exit_flow_check(points):
    """Takes in: route points (continuous).
    Does: counts steps driven AGAINST the exit
    flow - east along the gate road. The exit
    runs west, out the gate, so east is against
    it. The entry flow ran east; the exit is the
    other direction, and this check reads it
    that way round.
    Produces: the count of against-flow steps."""
    count = 0
    for i in range(1, len(points)):
        px, py = points[i - 1]
        x, y = points[i]
        if (34 <= int(math.floor(py)) <= 37 and
                34 <= int(math.floor(y)) <= 37 and
                x > px + 0.01):
            count += 1
    return count


print("Judges ready: footprint, turn, fold, exit flow.")
# --- CELL ---


# --- THE TRAILER MODEL ---
# The trailer is a rectangle that follows the route
# the tractor takes. It is a judge, not a planner.
# The trailer's centre rides the route a fixed
# distance behind the tractor's centre: the lag.
# The hitch is OVERLAP metres behind the tractor's
# centre - because the trailer front sits OVERLAP m
# onto the tractor, as he said. The trailer's centre
# is one trailer half-length behind the hitch. So:
# lag = OVERLAP + TRAILER_LEN / 2
#     = 1.5 + 16.15 / 2 = 9.575 m
# The trailer heading points from its centre toward
# the hitch, and articulation is the angle between
# the tractor's heading and the trailer's heading.
# The model assumes the trailer centres itself on
# the route behind the tractor; it does NOT swing
# the trailer around the corner separately. That
# is the simplification; on a corner the real
# trailer's rear swings wider, so this model is
# friendly, and a fail here is a real fail.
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
    headings, and the trailer length (16.15 m).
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
    the yard fail, no matter the angle. NOTE: the
    trailer never reaches the gate on the exit - the
    route ends at EXIT while the trailer is still
    9.575 m back - so no outside-yard trailer corner
    is expected here at all.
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


print("Judges ready: footprint, turn, fold, flow,")
print("deviation - plus the trailer model. Overlap")
print("1.5 m, combo 20.65 m, lag 9.575 m, limit 50")
print("(old 45 kept visible), coupling 45-60 deg.")
print("50 is the line we judge against, not a wall:")
print("the angle can go past 50 if the turn has to.")
# --- CELL ---

# The driver's exit, as modelled - and the checker.
# The driver runs the FAR lane out the gate: turn
# left at STOP onto y 36, then straight west to
# the gate. One diagonal step (the left turn),
# then 62 straights west. This is the model of
# his exit until he shows the real path out -
# the showing is the ground truth, this is the
# prediction it gets measured against.
def driver_exit_cells():
    """Takes in: nothing.
    Does: builds the driver's exit as modelled -
    turn left at STOP onto the far lane (y 36),
    then straight west to EXIT. One diagonal
    step, then 62 straights west.
    Produces: the cells, STOP to EXIT."""
    cells = [STOP, (62, 36)]
    cells += [(x, 36) for x in range(61, -1, -1)]
    return cells


def deviation_from_driver(points, ref_pts):
    """Takes in: route points and the driver's exit
    points. Does: measures how far each point sits
    from the nearest driver-exit point.
    Produces: (biggest, average) distance, in
    metres."""
    worst = 0.0
    total = 0.0
    for pt in points:
        d = min(math.hypot(pt[0] - c[0], pt[1] - c[1])
                for c in ref_pts)
        worst = max(worst, d)
        total += d
    return worst, total / max(1, len(points))


def judge_exit(name, points, headings, is_grid,
               ref_pts, cost=None, length=None):
    """Takes in: a route, how it was made, the
    driver's exit points, and its cost or length.
    Does: runs every judge on it - turns, the fold,
    footprint, exit flow, deviation from the
    driver's exit - AND the trailer: articulation,
    trailer corners, the whole combo. The footprint
    verdict reads the gate right: corners past x = 0
    are the truck leaving, not a fail - the nose is
    out by design, and the trailer never gets there.
    Produces: nothing, it prints the verdict."""
    ok_turn, turn_fail = turn_check(headings)
    ok_fold, fold_fail = fold_check(headings)
    (ok_foot, first, foot_fail, grass_n,
     worst_step, worst_n, curb_n,
     first_curb) = footprint_check(points,
                                   headings)
    against = exit_flow_check(points)
    worst, avg = deviation_from_driver(points,
                                       ref_pts)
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
              f"length: {length:.2f}")
    print(f"  Turns: {'PASS' if ok_turn else 'FAIL'}"
          f"{'' if ok_turn else ' - ' + str(turn_fail)}")
    print(f"  Fold (90 deg in 5 steps): "
          f"{'PASS' if ok_fold else 'FAIL'}"
          f"{'' if ok_fold else ' - ' + str(fold_fail)}")
    if foot_fail is None and curb_n == 0:
        foot_txt = "none"
    elif foot_fail is not None and foot_fail[2] == \
            "outside the yard":
        foot_txt = ("nose past the gate (x < 0) at step "
                    f"{foot_fail[0]} - the truck "
                    "leaving, not a fail")
    else:
        foot_txt = str(foot_fail)
    curb_txt = ("none" if first_curb is None
                else str(first_curb))
    print(f"  Footprint 6x2.6 strict: "
          f"{'PASS' if ok_foot else 'SEE NOTE'}"
          f" - first off-pavement corner {foot_txt}")
    print(f"  Grass overhang: {grass_n} corners total, "
          f"worst {worst_n} at step {worst_step}")
    print(f"  Curb (0.15 m): {curb_n} contacts, "
          f"first {curb_txt}")
    print(f"  Against the exit flow: {against} steps")
    print(f"  Off the driver exit: worst {worst:.2f} m, "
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


# The checker - a second pair of eyes. It does NOT
# trust any planner. For a grid route it checks: the
# route exists, starts at STOP, ends at EXIT, every
# step is one legal move on pavement, and the total
# adds up. For a Hybrid route it also checks: no
# heading jumps more than 45 degrees, at least
# min_straight straights between arcs (the radius
# rule), and the total re-added with the Hybrid cost
# - straight 10, arc 14 - matches.
def check_exit_route(blocked, path, start, goal,
                     reported):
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


def price_hybrid(cells):
    """Takes in: Hybrid A* cells.
    Does: adds up the Hybrid price - a straight costs
    10, an arc costs 14, charged by turn, not by step
    length. A diagonal straight is still a straight.
    Produces: the total cost, Hybrid pricing."""
    heads = heading_indices(cells)
    total = 0
    for i in range(1, len(cells)):
        total += 10 if heads[i] == heads[i - 1] else 14
    return total


def check_exit_hybrid(cells, headings, reported,
                      start, goal,
                      min_straight=MIN_STRAIGHT,
                      goal_h=None):
    """Takes in: Hybrid A* cells, its headings (0-7),
    the reported cost, a start, a goal, the
    straights needed between arcs, and the heading
    the truck must have at the goal (4 = west, or
    None - any heading counts).
    Does: checks the route starts/ends right, every
    step is one legal move on pavement, no heading
    jumps more than 45 degrees, at least min_straight
    straights between arcs (the radius rule), the
    final heading when one is asked for, and the
    total re-added with the Hybrid cost - straight
    10, arc 14 - matches.
    Produces: (True, 'OK') or (False, reason)."""
    if not cells:
        return False, "no route to check"
    if cells[0] != start:
        return False, f"starts at {cells[0]}, not {start}"
    if cells[-1] != goal:
        return False, f"ends at {cells[-1]}, not {goal}"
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
    if goal_h is not None and headings[-1] != goal_h:
        return False, (
            f"ends heading {DIR_NAMES[headings[-1]]}, "
            f"not {DIR_NAMES[goal_h]} - the wrong "
            "facing at the gate")
    return True, "OK"


def check_straight(blocked, cells, start, goal):
    """Takes in: blocked cells, a straight line of
    cells, a start, and a goal.
    Does: checks the line starts/ends right, stays
    on the same x, moves one cell north per step,
    and never lands on a blocked cell.
    Produces: (True, 'OK') or (False, reason)."""
    if not cells:
        return False, "no pull-out to check"
    if cells[0] != start:
        return False, f"starts at {cells[0]}, not {start}"
    if cells[-1] != goal:
        return False, f"ends at {cells[-1]}, not {goal}"
    for i in range(1, len(cells)):
        px, py = cells[i - 1]
        x, y = cells[i]
        if x != px:
            return False, (
                f"step {i} moves sideways to x={x} - "
                "that is drift, not a straight pull-out"
            )
        if y != py + 1:
            return False, f"step {i} is not one cell north"
        if (x, y) in blocked:
            return False, f"step {i} {(x, y)} is blocked"
    return True, (
        f"OK - straight pull-out, {len(cells) - 1} steps, "
        "no angle, no drift")


print("Checker ready: it does not trust any planner.")
print("Driver exit (modelled): left at STOP, west on")
print("the far lane to the gate - the prediction the")
print("real showing gets measured against.")
# --- CELL ---

# THE EXPERIMENT - Hybrid A* leads. Same yard, same
# start, same goal: STOP (63, 35), facing north, to
# EXIT (0, 36). The Hybrid goal takes a FACING: the
# truck must arrive heading WEST, out the gate. The
# cell-only goal runs beside it, to ask whether the
# facing is the blocker or the yard is. Plain A*
# runs LAST, as the baseline only - what the
# cheapest-only planner does.
print("=== Hybrid A*, goal: EXIT heading WEST ===")
print("  (THE optimizer. A drivable exit needs a")
print("  facing, not just a cell.)")
cells_hw, heads_hw, cost_hw = hybrid_astar(
    BLOCKED, STOP, EXIT, start_h=2, goal_h=4)
if cells_hw is None:
    print("  NO PATH under the radius rule.")
    print("  The 90-degree left turn needs two")
    print("  45-degree arcs, with 10 straights")
    print("  between them - and the yard does not")
    print("  give 10 straights anywhere out of STOP.")
    print("  See the ray probe below for the count.")
else:
    print("  Steps:", len(cells_hw) - 1, "Cost:", cost_hw)
    print("  Route:", cells_hw)
    print("  Final heading:", DIR_NAMES[heads_hw[-1]])

print("=== Hybrid A*, goal: EXIT, any heading ===")
print("  (Same run, no facing asked. If this one")
print("  finds a path and the facing one does not,")
print("  the facing is the blocker. If neither")
print("  does, the yard is.)")
cells_h, heads_h, cost_h = hybrid_astar(
    BLOCKED, STOP, EXIT, start_h=2)
if cells_h is None:
    print("  NO PATH under the radius rule - either.")
    print("  So the facing is NOT the blocker: the")
    print("  cell alone cannot be reached, at any")
    print("  heading. The yard is the blocker.")
else:
    print("  Steps:", len(cells_h) - 1, "Cost:", cost_h)
    print("  Route:", cells_h)
    print("  Final heading:", DIR_NAMES[heads_h[-1]])

print("=== Sweep: the radius rule, 9 down to 2 ===")
print("  (One question: how loose must the rule get")
print("  before ANY route appears? Each line is two")
print("  full Hybrid runs, facing WEST and cell-only.)")
for ms in (9, 8, 7, 6, 5, 4, 3, 2):
    c_fw, _, _ = hybrid_astar(BLOCKED, STOP, EXIT,
                              start_h=2, goal_h=4,
                              min_straight=ms)
    c_co, _, _ = hybrid_astar(BLOCKED, STOP, EXIT,
                              start_h=2,
                              min_straight=ms)
    fw_txt = "PATH" if c_fw is not None else "NO PATH"
    co_txt = "PATH" if c_co is not None else "NO PATH"
    print(f"  rule {ms}: facing W {fw_txt}, cell-only "
          f"{co_txt}")

print("=== The ray probe: what room has the turn? ===")
print("  (Straight runs out of STOP, in cells, on")
print("  pavement - the room the turn has to work")
print("  with. The rule needs 10 straights between")
print("  the turn's two arcs.)")


def ray_len(start, step):
    """Takes in: a start cell and a step.
    Does: walks that way while the cells stay on
    pavement and inside the yard.
    Produces: how many cells the run lasts."""
    n = 0
    x, y = start
    while True:
        x, y = x + step[0], y + step[1]
        if not (0 <= x < YARD_WIDTH and
                0 <= y < YARD_HEIGHT):
            break
        if (x, y) in BLOCKED:
            break
        n += 1
    return n


ray_n = ray_len(STOP, (0, 1))
ray_ne = ray_len(STOP, (1, 1))
ray_nw = ray_len(STOP, (-1, 1))
ray_w = ray_len(STOP, (-1, 0))
ray_e = ray_len(STOP, (1, 0))
print(f"  north: {ray_n} cells, north-east: {ray_ne},")
print(f"  north-west: {ray_nw}, west: {ray_w}, east:")
print(f"  {ray_e} (the lane, both ways).")
print("  After the first arc: north-west gives",
      f"{ray_len((62, 36), (-1, 1))} straights,")
print("  north-east gives",
      f"{ray_len((64, 36), (1, 1))} straights.")
print("  The turn needs 10 straights between its")
print("  two arcs. The best diagonal gives 3. The")
print("  shortfall is 7 m - the lane (4 m wide)")
print("  plus the lot (2 m deep) cannot hold a")
print("  10-m straight diagonal. North gives 4")
print("  straights, but both arcs off its end are")
print("  blocked: (62, 40) and (64, 40) are grass.")

print("=== Hybrid A*, rule relaxed to 1, cell-only ===")
print("  (DIAGNOSTIC only - not a planner result.")
print("  One question: is the rule the blocker,")
print("  or is the yard? If a route appears with")
print("  the rule let go, the rule was the block.)")
cells_r, heads_r, cost_r = hybrid_astar(
    BLOCKED, STOP, EXIT, start_h=2, min_straight=1)
if cells_r is None:
    print("  NO PATH even with the rule relaxed to 1.")
else:
    print("  Steps:", len(cells_r) - 1, "Cost:", cost_r)
    print("  Route:", cells_r)
    print("  Final heading:", DIR_NAMES[heads_r[-1]])

print("=== Hybrid A*, rule relaxed to 1, facing WEST ===")
print("  (DIAGNOSTIC only - the same let-go rule,")
print("  but the truck must arrive heading WEST.")
print("  The facing is the point of Hybrid: does")
print("  asking for it fix the exit, or break it")
print("  further? The judges below answer.)")
cells_fw, heads_fw, cost_fw = hybrid_astar(
    BLOCKED, STOP, EXIT, start_h=2, goal_h=4,
    min_straight=1)
if cells_fw is None:
    print("  NO PATH even with the rule relaxed to 1.")
else:
    print("  Steps:", len(cells_fw) - 1, "Cost:", cost_fw)
    print("  Route:", cells_fw)
    print("  Final heading:", DIR_NAMES[heads_fw[-1]])

print("=== BASELINE ONLY: A* on the grid, STOP to EXIT ===")
print("  (What the cheapest-only planner does. It")
print("  moves cells, no heading - the baseline the")
print("  Hybrid result is read against, not a rival.)")
path_a, cost_a = astar_paved(BLOCKED, STOP, EXIT)
print("  Steps:", len(path_a) - 1, "Cost:", cost_a)
print("  Route:", path_a)

DRIVER_EXIT = driver_exit_cells()
DRIVER_PTS = [(c[0] + 0.5, c[1] + 0.5)
              for c in DRIVER_EXIT]
print("Driver exit (modelled):",
      len(DRIVER_EXIT) - 1, "steps, cost",
      price_path(DRIVER_EXIT), "- left at STOP,")
print("  straight west on the far lane (y 36).")

pts_a = [(c[0] + 0.5, c[1] + 0.5) for c in path_a]
# TRUE headings: the truck faces NORTH at STOP, so
# the heading list starts at 90, not at the first
# step's north-west. headings_of alone drops the
# first 45 degrees of the turn - the fold check
# would read 45 where the real turn is 90.
heads_a_true = [90.0] + headings_of(path_a)[1:]

if cells_hw is not None:
    pts_hw = [(c[0] + 0.5, c[1] + 0.5)
              for c in cells_hw]
    heads_hw_deg = [h * 45.0 for h in heads_hw]
    judge_exit("Hybrid A*, facing WEST", pts_hw,
               heads_hw_deg, True, DRIVER_PTS,
               cost=cost_hw)

if cells_h is not None:
    pts_h = [(c[0] + 0.5, c[1] + 0.5) for c in cells_h]
    heads_h_deg = [h * 45.0 for h in heads_h]
    judge_exit("Hybrid A*, cell-only", pts_h,
               heads_h_deg, True, DRIVER_PTS,
               cost=cost_h)

if cells_fw is not None:
    pts_fw = [(c[0] + 0.5, c[1] + 0.5)
              for c in cells_fw]
    heads_fw_deg = [h * 45.0 for h in heads_fw]
    judge_exit("Hybrid A*, facing WEST, rule relaxed"
               " to 1", pts_fw, heads_fw_deg, True,
               DRIVER_PTS, cost=cost_fw)

if cells_r is not None:
    pts_r = [(c[0] + 0.5, c[1] + 0.5) for c in cells_r]
    heads_r_deg = [h * 45.0 for h in heads_r]
    judge_exit("Hybrid A*, cell-only, rule relaxed"
               " to 1", pts_r, heads_r_deg, True,
               DRIVER_PTS, cost=cost_r)

judge_exit("A* grid (BASELINE ONLY)", pts_a,
           heads_a_true, True, DRIVER_PTS, cost=cost_a)

judge_exit("Driver exit (modelled)", DRIVER_PTS,
           [90.0] + headings_of(DRIVER_EXIT)[1:], True,
           DRIVER_PTS, cost=price_path(DRIVER_EXIT))
# --- CELL ---


# Checker runs, and the fakes it must catch.
ok_a, msg_a = check_exit_route(BLOCKED, path_a, STOP,
                               EXIT, cost_a)
print(f"A* route: check {'PASS' if ok_a else 'FAIL'}"
      f" - {msg_a}")
if cells_r is not None:
    ok_r, msg_r = check_exit_hybrid(
        cells_r, heads_r, cost_r, STOP, EXIT,
        min_straight=1)
    print(f"Relaxed cell-only Hybrid route: check "
          f"{'PASS' if ok_r else 'FAIL'} - {msg_r}")
if cells_fw is not None:
    ok_fw, msg_fw = check_exit_hybrid(
        cells_fw, heads_fw, cost_fw, STOP, EXIT,
        min_straight=1, goal_h=4)
    print(f"Relaxed facing-W Hybrid route: check "
          f"{'PASS' if ok_fw else 'FAIL'} - {msg_fw}")
ok_d, msg_d = check_exit_route(
    BLOCKED, DRIVER_EXIT, STOP, EXIT,
    price_path(DRIVER_EXIT))
print(f"Driver exit: check {'PASS' if ok_d else 'FAIL'}"
      f" - {msg_d}")

# Fake 1: a doctored total for the A* route.
ok_f, msg_f = check_exit_route(BLOCKED, path_a, STOP,
                               EXIT, cost_a + 10)
print(f"Doctored total: route check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the measured total is real.)")
# Fake 2: a route that jumps two cells.
fake_jump = [STOP, (61, 35), EXIT]
ok_j, msg_j = check_exit_route(BLOCKED, fake_jump, STOP,
                               EXIT, 0)
print(f"Jumping route: route check {'PASS' if ok_j else 'FAIL'}"
      f" - {msg_j}")
print("  (expect FAIL - (63, 35) to (61, 35) is 2 m.)")
# Fake 3: a route with a 90-degree hop - north, then
# west in one step. A truck cannot turn like that.
fake_turn = [(63, 35), (63, 36), (62, 36)]
ok_t, msg_t = turn_check(headings_of(fake_turn))
print(f"90-degree hop: turn check "
      f"{'PASS' if ok_t else 'FAIL'} - {msg_t}")
print("  (expect FAIL - heading jumps 90 degrees.)")
# Fake 4: the swing with a 90-degree turn - a broken
# trailer model. Jackknifing the trailer against
# the tractor is not a turn. The measured angle is
# 90 degrees - past the coupling range (45-60),
# past the working 50, and past the old 45. A
# jackknife past about 15 degrees is almost
# impossible to recover. The checker reports the
# angle; a route fails on grass, not on the angle.
fake_artic = articulation(0, 90)
fake45 = "yes" if fake_artic > ARTIC_OLD else "no"
fake50 = "yes" if fake_artic > ARTIC_LIMIT else "no"
print(f"Jackknife: articulation {fake_artic:.1f} deg, "
      f"over 45 {fake45}, over 50 {fake50}")
print("  (expect: 90 deg - past the coupling range.)")
# Fake 5: the A* route through the Hybrid checker,
# with the truck's TRUE headings - it starts facing
# NORTH at STOP, so the heading list is N, NW, W...
# Two arcs, 0 straights apart. The radius rule
# needs 10. This is WHY Hybrid finds no path: the
# route A* found is not a route Hybrid is allowed
# to drive, once the start heading is counted.
heads_a_idx = [2] + heading_indices(path_a)[:-1]
ok_hf, msg_hf = check_exit_hybrid(
    path_a, heads_a_idx, cost_a, STOP, EXIT)
print(f"A* route, true headings, Hybrid check: "
      f"{'PASS' if ok_hf else 'FAIL'} - {msg_hf}")
print("  (expect FAIL - two arcs, 0 straights apart.")
print("  The cells alone forget the truck faced north.")
# The same route, read from the cells alone (the
# headings the cells imply, starting north-west):
# one arc, and the checker PASSES it. The gap
# between the two readings is the gap between A*
# and Hybrid: A* moves cells, Hybrid moves a truck
# with a heading, and the heading starts north.
ok_hn, msg_hn = check_exit_hybrid(
    path_a, heading_indices(path_a), cost_a,
    STOP, EXIT)
print(f"A* route, cells-only Hybrid check: "
      f"{'PASS' if ok_hn else 'FAIL'} - {msg_hn}")
print("  (expect PASS - one arc, if the start heading")
print("  is forgotten. That forgetting is the trap.)")
# Fake 6: a doctored total for the relaxed
# cell-only Hybrid route, if it found one.
if cells_r is not None:
    ok_dh, msg_dh = check_exit_hybrid(
        cells_r, heads_r, cost_r + 10, STOP, EXIT,
        min_straight=1)
    print(f"Doctored relaxed cell-only total: check "
          f"{'PASS' if ok_dh else 'FAIL'} - {msg_dh}")
    print("  (expect FAIL - the measured total is real.)")
# Fake 7: a doctored total for the relaxed
# facing-W Hybrid route, if it found one.
if cells_fw is not None:
    ok_df, msg_df = check_exit_hybrid(
        cells_fw, heads_fw, cost_fw + 10, STOP, EXIT,
        min_straight=1, goal_h=4)
    print(f"Doctored relaxed facing-W total: check "
          f"{'PASS' if ok_df else 'FAIL'} - {msg_df}")
    print("  (expect FAIL - the measured total is real.)")
# Fake 8: the relaxed CELL-ONLY route ends heading
# SW - the right cell, the wrong facing. Checked
# against the facing-W goal, it must FAIL: an exit
# that arrives sideways is not an exit. The cells
# alone forget the facing, same trap as Fake 5.
if cells_r is not None:
    ok_wf, msg_wf = check_exit_hybrid(
        cells_r, heads_r, cost_r, STOP, EXIT,
        min_straight=1, goal_h=4)
    print(f"Relaxed cell-only route, facing-W check: "
          f"{'PASS' if ok_wf else 'FAIL'} - {msg_wf}")
    print("  (expect FAIL - ends heading SW, not W.")
    print("  The route is real; the facing is wrong.)")
# Fake 9: the undrivable relaxed facing-W route, as
# a fake that must FAIL the judges. It passes the
# route checker (the cells and the cost add up) and
# fails the driving judges: 56 grass corners, worst
# articulation 69.1 deg - past the coupling range
# 45-60. A route the judges fail is not a route the
# driver can take, however the checker reads it.
if cells_fw is not None:
    pts_fk = [(c[0] + 0.5, c[1] + 0.5)
              for c in cells_fw]
    heads_fk = [h * 45.0 for h in heads_fw]
    (ok_ff, _, ff_fk, gr_fk, _, _, curb_fk,
     _) = footprint_check(pts_fk, heads_fk)
    (ok_fc, _, worst_fc, _, _, _, _, _,
     _, gr_fc, curb_fc,
     _) = combo_check(pts_fk, heads_fk)
    print(f"Undrivable relaxed facing-W route: "
          f"footprint {'PASS' if ok_ff else 'FAIL'} "
          f"({gr_fk} grass, first {ff_fk}), combo "
          f"{'PASS' if ok_fc else 'FAIL'} (worst "
          f"{worst_fc:.1f} deg, trailer grass "
          f"{gr_fc}, curb {curb_fc})")
    print("  (expect FAIL, FAIL - the checker passes")
    print("  the route and the judges fail the driving.)")
# The gate shut: block EXIT itself. One gate, one
# way out - and it is shut. The planner must say
# no path, not find a longer route.
blocked_shut = BLOCKED | {EXIT}
path_s, cost_s = astar_paved(blocked_shut, STOP, EXIT)
print("Gate shut: A* route found:",
      path_s is not None)
if path_s is None:
    print("  Planner answer: no path. That is the wait.")
    print("  One gate, one way out - and it is shut.")
# The pull-out, checked on the real map: B7 (63, 1)
# straight north to STOP (63, 35) - 34 steps, not
# the small-grid 5. Same x, one cell north a step.
pull_out = [(63, y) for y in range(1, 36)]
ok_p, msg_p = check_straight(BLOCKED, pull_out, B7,
                             STOP)
print(f"Pull-out B7 to STOP: straight check "
      f"{'PASS' if ok_p else 'FAIL'} - {msg_p}")
print("  (expect PASS - 34 steps, the line-up plus")
print("  the back-up run backwards, on the real map.)")
# --- CELL ---


def draw_exit():
    """Takes in: nothing.
    Does: draws the exit region (x 0-75, y 15-45),
    once - A* blue, the driver's exit red, the
    relaxed facing-W Hybrid magenta, the relaxed
    cell-only Hybrid dashed violet. Truck rectangle
    6 x 2.6 at STOP, facing north, arrow north,
    trailer outline 16.15 x 2.6 behind it, south.
    Produces: the plot.
    """
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    pc = pc_parked()
    fig, ax = plt.subplots()
    for y in range(15, 46):
        for x in range(0, 76):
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
    ax.plot([p[0] for p in pts_a], [p[1] for p in pts_a],
            color="blue", marker="o",
            label="A* baseline (63/634)")
    ax.plot([p[0] for p in DRIVER_PTS],
            [p[1] for p in DRIVER_PTS],
            color="red", marker="s",
            label="driver exit, modelled (63/634)")
    if cells_fw is not None:
        pts_f2 = [(c[0] + 0.5, c[1] + 0.5)
                  for c in cells_fw]
        ax.plot([p[0] for p in pts_f2],
                [p[1] for p in pts_f2],
                color="magenta", marker="^",
                label="Hybrid facing W, rule 1 (63/654)")
    if cells_r is not None:
        pts_rr = [(c[0] + 0.5, c[1] + 0.5)
                  for c in cells_r]
        ax.plot([p[0] for p in pts_rr],
                [p[1] for p in pts_rr],
                color="darkviolet", marker="^",
                linestyle="--",
                label="Hybrid cell-only, rule 1 (63/642)")
    ax.add_patch(
        plt.Rectangle((STOP[0], STOP[1]), 1, 1,
                      facecolor="gold"))
    ax.add_patch(
        plt.Rectangle((EXIT[0], EXIT[1]), 1, 1,
                      facecolor="green"))
    ax.add_patch(
        plt.Rectangle((62.2, 32.5), 2.6, 6,
                      facecolor="orange",
                      edgecolor="darkorange",
                      linewidth=2, alpha=0.6))
    ax.add_patch(
        plt.Rectangle((62.2, 17.8), 2.6, 16.15,
                      facecolor="orange",
                      edgecolor="darkorange",
                      linewidth=1, alpha=0.25))
    ax.annotate("", xy=(63.5, 39.8),
                xytext=(63.5, 38.5),
                arrowprops=dict(arrowstyle="->",
                                color="navy", lw=2))
    ax.set_xlim(0, 75)
    ax.set_ylim(15, 45)
    ax.set_xticks(range(0, 76, 5))
    ax.set_yticks(range(15, 46, 5))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title("Exit probe: STOP to the gate"
                 "\ntan = pavement, green = grass"
                 " (no-drive), blue = PC")
    plt.show()


draw_exit()
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. Hybrid A*, goal EXIT heading WEST, finds NO PATH.
#    The cell-only goal finds NO PATH too. What does
#    that pair prove - is the facing the blocker, or
#    is the yard? (Clue: if the facing were the
#    blocker, the cell-only run would find a path.)
# 2. The sweep finds no path at any rule from 9 down
#    to 2, facing WEST or cell-only. The ray probe
#    says the turn needs 10 straights between its
#    two arcs. What does the yard give, on the best
#    diagonal - and what is the shortfall, in metres?
#    (Clue: the best diagonal gives 3 straights
#    after the first arc. The lane is 4 m wide and
#    the lot north of it is 2 m deep.)
# 3. Relaxed to 1, Hybrid facing WEST finds a route:
#    63 steps, cost 654. What does it do in its last
#    8 steps to arrive heading WEST - and what do
#    the footprint and combo checks say about it?
#    (Clue: it dives to y 34 and climbs back to
#    y 36, and the trailer folds to 69.1 degrees -
#    past the coupling range 45-60. Compare with
#    the cell-only relaxed route: 63 steps, cost
#    642, final heading SW.)
# 4. A* - the baseline only - finds the driver's
#    exit exactly: 63 steps, cost 634, deviation
#    0.00 m. What does that prove about A*, and
#    what does it NOT prove about a drivable exit?
#    (Clue: A* moves cells, no heading. Hybrid
#    moves a truck with a heading - and the truck
#    cannot make the turn the cells allow.)
# 5. EXIT (0, 36) is a MODEL CHOICE, not ground
#    truth. What does the map actually pin about
#    the gate - and what would you ask him to
#    confirm before this file claims the numbers?
#    (Clue: the gate gap is y 34-37, one lane, no
#    divider. Which half is the exit lane, and
#    where does the far lane sit - y 36, or y 37?)
# 6. The pull-out is 34 steps on this map, not 5.
#    Where did the 5 come from - and why is 34 the
#    number that belongs in this file?
#    (Clue: the small grid put STOP 5 cells north
#    of B7. This map puts it 34 cells north.)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
#
# One change to try himself, prediction first: move
# EXIT to (0, 34) - the south half, if he says the
# exit lane is the south side. Run Hybrid facing
# WEST again. Does the facing goal get easier from
# the south half - and does the A* baseline still
# cost 634? The answer is withheld - run it and
# see. (The map is symmetric north-south across
# the lane, so ask what symmetry buys - and what
# it does not.)
print("Done. This probe closes when you can explain, in")
print("your own words: why Hybrid finds no drivable")
print("exit from STOP, what the turn needs that the")
print("lane does not give it, and what is still a")
print("guess - the exit lane, and the real path out,")
print("which he shows next.")
