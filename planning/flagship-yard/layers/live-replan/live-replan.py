# Live replan - from where the truck is
# Yard A: a food distribution yard known to
# the driver. The WHOLE yard, 226 x 83 m,
# 1-m cells. TO SCALE. No real site, company,
# street or town names anywhere in this file.
# Simulation only, Colab only.
#
# THE SCENARIO. The truck is PARTWAY along
# the driver's preset - past the bend, on the
# east road, heading south - when the parked
# combo (PC) pulls out and parks across the
# west leg ahead of it. The preset is blocked.
# The question is the behaviour, not the
# geometry: WAIT for PC to clear, or REPLAN
# around it? Both cases run here, with the
# numbers that decide it. The replan is judged
# the same way as the preset: the whole combo
# fits, the whole time, grass is a HARD
# no-drive, curb too, articulation judged
# against the working 50 (old 45 visible).
#
# GROUND TRUTH (verified, not re-derived):
# START (10, 35), the gate road. STOP
# (63, 35), facing NORTH - the truck reverses
# south from there. B7 (63, 1). Line-up:
# STOP straight south to (63, 18), 17 steps,
# cost 170. Back-up: straight south into B7,
# 17 steps, cost 170. Lane (gate road)
# y 34-37. Parking-lot patch (MODEL GUESS,
# his to confirm): paved cells x 60-67,
# y 38-39. The preset: 168 steps, 166.82 m,
# cost 1668, worst articulation 34.9 deg at
# step 101 (the bend's square), bottom arc
# 29.7 deg at step 104, north turn 29.2 deg
# at step 154, grass 0, curb 0. Lane run
# (A* / Hybrid, bare goal cell): 53 steps,
# cost 530. The moving-PC framing is reused
# from Layer 1: PC moves onto the road ahead,
# the truck must wait or replan - but built
# here on the REAL turn at full 1-m scale,
# not the small grid.
#
# SOURCE OF TRUTH: the combo comparison file.
# Its map, preset, footprint and combo checks
# and planner code are reused here, not
# reinvented. One change: the scene can move.
# PC_NOW holds where PC is, and set_scene
# rebuilds the blocked set and the grass set
# around it, so the same checks run on the
# world as it is now, not as it was.
#
# STANDING RULE (his, Nov 9): read the
# exercise first. Draw the truck as a
# rectangle at the start, with an arrow for
# the direction. Check the facing matches
# the direction of travel. Run the code and
# check the numbers before you send it. If
# I catch an error, fix it once and stop.

import heapq
import math
import matplotlib.pyplot as plt

YARD_WIDTH = 226
YARD_HEIGHT = 83
START = (10, 35)   # T, the gate, enter lane
STOP = (63, 35)    # the gate road, north of B7
B7 = (63, 1)       # the open bay, on the dock face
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
ARC_R = 6.0          # the preset's corner arcs
BOT_R = 10.0         # the bottom arc radius, m
NORTH_R = 10.0       # the north turn's radius, m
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
CURB_W = 0.15        # curb width, m - a choice
# --- CELL ---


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


def pc_moved():
    """Takes in: nothing.
    Does: lists PC where it parks AFTER it moves -
    across the west leg, at the foot of the east
    road: 22 m long, 3 m wide, x 74-95, y 13-15.
    It blocks the preset's bottom-arc exit (the arc
    ends at (96.04, 14.50), cell (96, 14)) and the
    whole west leg west of it - the truck coming
    south down the east road cannot reach the north
    turn. It does NOT block the north turn itself
    (x 63.5-73.5) or STOP's column, or the apron
    south of it (y 2-12) or the swing block north
    of it (y 18-33): both detours stay open. The
    spot is a MODEL GUESS - where PC parks is his
    to confirm. Produces: a set of (x, y) PC cells."""
    cells = set()
    for x in range(74, 96):
        for y in (13, 14, 15):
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


# THE SCENE. PC_NOW is where PC is right now.
# set_scene rebuilds the blocked set and the grass
# set around it. Every check below reads these
# globals, so one call moves the whole world.
PC_NOW = pc_parked()
BLOCKED = blocked_cells(PC_NOW)
GRASS = (BLOCKED - building_cells()
         - trailer_cells() - PC_NOW
         - fence_cells())


def set_scene(pc_cells):
    """Takes in: where PC is now.
    Does: rebuilds the blocked set and the grass
    set around it. Produces: nothing, it sets
    the scene globals."""
    global PC_NOW, BLOCKED, GRASS
    PC_NOW = set(pc_cells)
    BLOCKED = blocked_cells(PC_NOW)
    GRASS = (BLOCKED - building_cells()
             - trailer_cells() - PC_NOW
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
    if that cell is blocked in the current scene.
    Produces: True if blocked or outside the yard."""
    cx = int(math.floor(x))
    cy = int(math.floor(y))
    if not (0 <= cx < YARD_WIDTH and
            0 <= cy < YARD_HEIGHT):
        return True
    return (cx, cy) in BLOCKED


print("GetDistance check: 3 across, 1 up =",
      get_distance((0, 0), (3, 1)), "(expect 34)")
print("Setup done. Yard is 226 x 83 m, 1-m cells, the")
print("whole yard - no quadrant limit. Start T (gate)")
print("(10, 35), STOP (63, 35) on the gate road, B7")
print("(63, 1). Grass is no-drive here - pavement")
print("only, by design. The preset is the benchmark:")
print("168 steps, about 166.82 m, cost 1668.")
# --- CELL ---


# Planner 1 - A* on the grid, the reference. Same as
# Days 4-7 and 19-23. Eight moves: straight 10,
# diagonal 14. The guess (h) is GetDistance only. It
# never counts MORE than the real cost left, so A*
# still finds the cheapest route. Blocked cells are
# never entered. If the waiting list runs out, there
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


# Planner 2 - Hybrid A*. Heading states, a turn is an
# arc, not a hop. The state is (cell, heading, since),
# with 8 headings: E, NE, N, NW, W, SW, S, SE. From a
# heading you can go straight (same heading, cost 10)
# or turn 45 degrees left or right WHILE moving one
# cell (an arc, cost 14). No turn in place, no
# reverse, no 90-degree hop in one step: a real truck
# cannot do that. The guess (h) is GetDistance only.
# Every move costs 10 or more, and GetDistance never
# counts more than the real cost left, so the cheapest
# route found is still the cheapest under this cost.
#
# THE RADIUS RULE: at least MIN_STRAIGHT straight
# moves between arcs - 10 here, about a 10-m radius.
# "Since" counts the straights since the last arc, and
# an arc is allowed only once it reaches 10. A tighter
# turn than this is a fold, not a turn a truck can
# drive - see the fold check below. This rule is what
# makes the planner find the wide swing instead of
# the corners. Here the replan starts heading SOUTH
# (start_h = 6): the truck is already moving south
# down the east road, and the planner must turn it
# from there - it cannot turn on a point, and it
# cannot pretend it is still facing east.
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1),
        (-1, 0), (-1, -1), (0, -1), (1, -1)]
DIR_NAMES = ["E", "NE", "N", "NW",
             "W", "SW", "S", "SE"]


def hybrid_astar(blocked, start, goal, start_h=0):
    """Takes in: the blocked cells, a start, a goal,
    start heading (0 = east, 6 = south). Does: A* over
    (cell, heading, since) states, straight 10,
    45-degree arc 14, at least MIN_STRAIGHT straights
    between arcs (the radius rule, about 10 m).
    Produces: (cells, headings, total cost), or
    (None, None, None) if no path exists. No path
    under this rule is an answer: a truck that
    cannot turn on a point cannot turn here at all,
    on this map."""
    start_state = (start[0], start[1], start_h,
                   MIN_STRAIGHT)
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
        if (x, y) == goal:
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


print("Planner 2 ready: Hybrid A*, heading states,")
print("straight 10, 45-degree arc 14, radius rule:")
print("at least 10 straights between arcs (about 10 m).")
# --- CELL ---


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
    on pavement in the current scene. A corner on
    grass, on a hard obstacle (building, trailer,
    PC), or outside the yard is a fail, and the
    first one is named. Grass corners are still
    counted, so the run shows how much of the route
    would have been off the pavement. A corner within
    one curb width (0.15 m) of the pavement edge
    rides the curb - a fail too, his rule: no grass
    AND no curb riding. Curb contacts are counted
    the same way, with the first one named.
    Produces: (ok, first_checked, first_fail,
    grass_corners, worst_step, worst_count,
    curb_contacts, first_curb)."""
    hard = building_cells() | trailer_cells()
    hard |= PC_NOW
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
    cut, not a turn. The preset spreads each 90
    degrees over about 9 arc steps, so at most
    about 50 in any 5, and it passes. A grid route
    that turns 90 degrees in 2 steps fails.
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


print("Judges ready: footprint, turn, fold,")
print("deviation - the trailer model next.")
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
    sit on pavement in the current scene and the
    trailer is not off the yard. The angle is
    reported against the working limit (50) and the
    old one (45) - both kept visible. Grass is the
    HARD fail: the trailer's corners on grass, a
    hard obstacle, or outside the yard fail, no
    matter the angle.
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
    hard |= PC_NOW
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


print("Judges ready: footprint, turn, fold,")
print("deviation - plus the trailer model. Overlap")
print("1.5 m, combo 20.65 m, lag 9.575 m, limit 50")
print("(old 45 kept visible), coupling 45-60 deg.")
print("50 is the line we judge against, not a wall:")
print("the angle can go past 50 if the turn has to.")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust any planner. For a grid route it checks: the
# route exists, starts at the start, ends at STOP,
# every step is one legal move on pavement, and the
# total adds up. For a continuous route it checks:
# start and end right, every segment clear of blocked
# cells in the current scene, and the length adds up.
# It also checks the turns: no heading jumps more
# than 45 degrees, and the radius rule: at least
# MIN_STRAIGHT straights between arcs.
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
            return False, f"step {i} is outside"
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


def segment_free(a, b):
    """Takes in: two continuous points.
    Does: walks the segment in 0.1 steps and checks
    every sample point sits on pavement in the
    current scene. Produces: True if the whole
    segment is clear."""
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    dist = math.hypot(dx, dy)
    steps = max(1, int(dist / 0.1) + 1)
    for i in range(steps + 1):
        t = i / steps
        if point_blocked(a[0] + dx * t, a[1] + dy * t):
            return False
    return True


def check_continuous_from(path, start_pt, goal_pt,
                          reported_len):
    """Takes in: a continuous route, its start and
    goal points, and a reported length. Does: checks
    the route starts/ends right, every segment is
    clear of blocked cells in the current scene, and
    the length adds up.
    Produces: (True, 'OK') or (False, reason)."""
    if not path:
        return False, "no route to check"
    if math.hypot(path[0][0] - start_pt[0],
                  path[0][1] - start_pt[1]) > 0.01:
        return False, "does not start at the start"
    if math.hypot(path[-1][0] - goal_pt[0],
                  path[-1][1] - goal_pt[1]) > 0.01:
        return False, "does not end at the goal"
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


def check_hybrid_from(cells, headings, reported,
                      start, goal,
                      min_straight=MIN_STRAIGHT):
    """Takes in: Hybrid A* cells, its headings (0-7),
    the reported cost, a start cell and a goal cell.
    Does: checks the route starts/ends right, every
    step is one legal move on pavement in the
    current scene, no heading jumps more than 45
    degrees, at least min_straight straights between
    arcs (the radius rule), and the total re-added
    with the Hybrid cost - straight 10, arc 14 -
    matches.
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
    return True, "OK"


print("Checker ready: it does not trust any planner.")
# --- CELL ---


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


def preset_points(bend_straight=BEND_STRAIGHT,
                    bend_east=BEND_EAST, bottom_r=BOT_R,
                    north_r=NORTH_R):
    """Takes in: the straight between the bend's
    two turns, in metres (5 m baked in), how
    far east the first turn starts (5 m baked
    in - the best-margin combo, Nov 13),
    the bottom arc radius (10 m baked in), and
    the north turn radius (10 m baked in).
    Does: builds the driver's preset as a smooth
    route - straights and arcs, no sharp corners.
    East along the gate road, then the bend as a
    SQUARE with rounded corners (his idea): a
    45-degree arc, a straight, a 45-degree arc.
    South down the east road, an arc west at the
    bottom (R 10 m), west along the apron, then
    a corner north (R 10 m) and north up STOP's
    column to STOP - the drawing's loop, east,
    south, west, north, ending at STOP heading
    NORTH. Facing at STOP is north - the truck
    reverses south from there.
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


# --- THE PRESET, VERIFIED ---
# Scene first: PC parked where it was, so the
# preset is judged on the world it was built for.
set_scene(pc_parked())
PRESET_PTS = preset_points()
PRESET_LEN = preset_length(PRESET_PTS)
PRESET_COST = int(round(10 * PRESET_LEN))
print(f"Preset path length (continuous): {PRESET_LEN:.2f}")
print(f"Preset steps: {len(PRESET_PTS) - 1}, "
      f"cost (10 per metre): {PRESET_COST}")
print("  (expect 168 steps, 166.82 m, cost 1668 -")
print("  the locked numbers. If these differ, the")
print("  preset moved and this file is stale.)")
HD_PRE = headings_of(PRESET_PTS)
(ok_pc, first_pc, worst_pc, wst_pc, fo45_pc, fa45_pc,
 fo50_pc, fa50_pc, ff_pc, gr_pc, curb_pc,
 first_curb_pc) = combo_check(PRESET_PTS, HD_PRE)
print(f"Preset combo check: worst articulation "
      f"{worst_pc:.1f} deg at step {wst_pc}, first "
      f"over 45 {'none' if fo45_pc is None else fo45_pc}, "
      f"over 50 {'none' if fo50_pc is None else fo50_pc}, "
      f"fail {ff_pc}, grass {gr_pc}, curb {curb_pc}")
print("  (expect worst 34.9 deg at step 101, the")
print("  bend's square, grass 0, curb 0.)")

# --- THE REPLAN POINT ---
# Step 102, just past the bend: the second bend
# arc ends at step 101 (heading -85.5 deg) and
# step 102 is due south (-90 deg) on the east
# road. The truck has driven 101.88 m of the
# preset; 66 steps and 64.94 m are left.
REPLAN_STEP = 102
REPLAN_PT = PRESET_PTS[REPLAN_STEP]
REPLAN_CELL = (int(math.floor(REPLAN_PT[0])),
               int(math.floor(REPLAN_PT[1])))
REPLAN_HEAD = HD_PRE[REPLAN_STEP]
DRIVEN_LEN = preset_length(PRESET_PTS[:REPLAN_STEP + 1])
DRIVEN_COST = int(round(10 * DRIVEN_LEN))
REMAIN_PTS = PRESET_PTS[REPLAN_STEP:]
REMAIN_LEN = preset_length(REMAIN_PTS)
REMAIN_COST = int(round(10 * REMAIN_LEN))
print(f"Replan point: preset step {REPLAN_STEP}, "
      f"tractor at ({REPLAN_PT[0]:.2f}, "
      f"{REPLAN_PT[1]:.2f}), cell {REPLAN_CELL}, "
      f"heading {REPLAN_HEAD:.1f} deg (south)")
print(f"Driven so far: {REPLAN_STEP} steps, "
      f"{DRIVEN_LEN:.2f} m, cost {DRIVEN_COST}")
print(f"Remaining preset: {len(REMAIN_PTS) - 1} steps, "
      f"{REMAIN_LEN:.2f} m, cost {REMAIN_COST}")
print("  (66 steps, 64.94 m, cost 649 - the number")
print("  every replan is measured against.)")
# --- CELL ---


# --- THE SCENE CHANGES: PC MOVES ---
# Time 0 - PC parked in its space (x 66-87,
# y 30-32). The preset is open; the truck drives.
# Time 1 - PC pulls out and parks across the
# west leg (x 74-95, y 13-15). The preset is
# blocked at the bottom-arc exit, cell (96, 14):
# the truck, at step 102 heading south, cannot
# reach the north turn. Time 2 - the decision:
# WAIT for PC to clear, or REPLAN around it.
# The wait case and the replan case both run
# below, on the same map, with the same judges.
set_scene(pc_moved())
BLOCKED_MOVED = set(BLOCKED)
print("Time 1: PC has moved across the west leg,")
print("x 74-95, y 13-15. The preset is blocked at")
print("the bottom-arc exit, cell (96, 14).")
print("Time 2: wait, or replan - both run below.")

# Control: A* from the replan cell with PC still
# parked where it was - the no-move baseline.
set_scene(pc_parked())
path_ctrl, cost_ctrl = astar_paved(BLOCKED, REPLAN_CELL,
                                   STOP)
print(f"A* control (PC parked): "
      f"{len(path_ctrl) - 1} steps, cost {cost_ctrl}")

# The replan, PC moved. A* on the grid, then
# Hybrid A* from a south heading.
set_scene(pc_moved())
path_a, cost_a = astar_paved(BLOCKED, REPLAN_CELL, STOP)
print(f"A* replan (PC moved): "
      f"{len(path_a) - 1} steps, cost {cost_a}")
cells_h, heads_h, cost_h = hybrid_astar(
    BLOCKED, REPLAN_CELL, STOP, start_h=6)
if cells_h is None:
    print("Hybrid replan (PC moved): NO PATH under the")
    print("  radius rule - no drivable replan from")
    print("  this cell, heading south, with 10-m arcs.")
else:
    print(f"Hybrid replan (PC moved): "
          f"{len(cells_h) - 1} steps, cost {cost_h}, "
          f"final heading {DIR_NAMES[heads_h[-1]]}")
# --- CELL ---


# --- THE DRIVER'S DETOURS (hand-built arcs) ---
# The planners answer in cells. The driver
# answers in arcs. Two detours, both starting
# at the replan point, both ending at STOP
# heading north - the same ending the preset
# has, so the job after STOP is unchanged.
def detour_swing():
    """Takes in: nothing.
    Does: builds the short detour - turn west NOW
    on a 6-m arc, west along the swing block at
    y 18.50, then a 10-m arc north up STOP's
    column to STOP. It cuts the corner the preset
    takes south to y 14.50, so it is SHORTER than
    the remaining preset - but the turn is R 6 m,
    the radius the preset's bottom arc rejected
    (it peaked at 48.2 deg there), and it starts
    while the trailer is still folded from the
    bend. The combo check below is the verdict.
    Produces: the continuous points, cell centres."""
    pts = [REPLAN_PT]
    pts += arc_points(REPLAN_PT[0] - 6.0, 24.50, 6.0,
                      0.0, -90.0)
    pts += straight_pts(REPLAN_PT[0] - 6.0, 18.50,
                        73.5, 18.50)
    pts += arc_points(73.5, 28.50, 10.0, 270.0, 180.0)
    pts += straight_pts(63.5, 28.50, 63.5, 35.50)
    return pts


def detour_apron(south=4.0):
    """Takes in: how far south the truck drives
    before the bottom turn, in metres (4 m baked
    in - the knob below tries 6 m).
    Does: builds the gentle detour - that far
    further south (room for the trailer to
    straighten after the bend), a 10-m arc west,
    west along the apron (south of PC), then a
    10-m arc north up STOP's column to STOP.
    Same radii as the preset's bottom and north
    turns, so the articulation should read like
    the preset - but it is LONGER than the
    remaining preset. At 4 m the west leg is
    y 10.50, clear of PC by 1.2 m from PC's
    south edge; at 6 m it is y 8.50.
    Produces: the continuous points, cell centres."""
    pts = [REPLAN_PT]
    pts += straight_pts(REPLAN_PT[0], 24.50,
                        REPLAN_PT[0], 24.50 - south)
    pts += arc_points(REPLAN_PT[0] - 10.0,
                      24.50 - south, 10.0,
                      0.0, -90.0)
    pts += straight_pts(REPLAN_PT[0] - 10.0,
                        14.50 - south,
                        73.5, 14.50 - south)
    pts += arc_points(73.5, 24.50 - south, 10.0,
                      270.0, 180.0)
    pts += straight_pts(63.5, 24.50 - south,
                        63.5, 35.50)
    return pts


PTS_S = detour_swing()
LEN_S = preset_length(PTS_S)
COST_S = int(round(10 * LEN_S))
PTS_A = detour_apron(4.0)
LEN_A = preset_length(PTS_A)
COST_A = int(round(10 * LEN_A))
PTS_A6 = detour_apron(6.0)
LEN_A6 = preset_length(PTS_A6)
COST_A6 = int(round(10 * LEN_A6))
print(f"Detour S (swing block, R 6 m): "
      f"{len(PTS_S) - 1} steps, {LEN_S:.2f} m, "
      f"cost {COST_S}")
print(f"Detour A (apron, 4 m south, R 10 m): "
      f"{len(PTS_A) - 1} steps, {LEN_A:.2f} m, "
      f"cost {COST_A}")
print(f"Detour A6 (apron, 6 m south, R 10 m): "
      f"{len(PTS_A6) - 1} steps, {LEN_A6:.2f} m, "
      f"cost {COST_A6}")
print(f"Remaining preset for comparison: "
      f"{len(REMAIN_PTS) - 1} steps, {REMAIN_LEN:.2f} "
      f"m, cost {REMAIN_COST}")
# --- CELL ---


def judge_joined(name, joined_pts, replan_pts):
    """Takes in: a name, the JOINED route (driven
    preset up to the replan point, then the replan
    to STOP), and the replan part alone. Does: runs
    every judge on the joined route - turns, the
    fold, footprint, the trailer - so the trailer
    is judged with its TRUE state at the replan
    point (still folded from the bend), not reset
    to straight. Prints the joined totals, the
    replan-part totals, and the deviation of the
    replan from the remaining preset.
    Produces: nothing, it prints the verdict."""
    heads = headings_of(joined_pts)
    ok_turn, turn_fail = turn_check(heads)
    ok_fold, fold_fail = fold_check(heads)
    (ok_foot, first, foot_fail, grass_n,
     worst_step, worst_n, curb_n,
     first_curb) = footprint_check(joined_pts, heads)
    worst, avg = deviation_from_preset(replan_pts,
                                       REMAIN_PTS)
    (ok_c, first_c, worst_c, wst_c, fo45_c, fa45_c,
     fo50_c, fa50_c, ff_c,
     gr_c, curb_c,
     first_curb_c) = combo_check(joined_pts, heads)
    j_len = preset_length(joined_pts)
    r_len = preset_length(replan_pts)
    print(f"--- {name} ---")
    print(f"  Joined (gate to STOP): "
          f"{len(joined_pts) - 1} steps, {j_len:.2f} "
          f"m, cost {int(round(10 * j_len))}")
    print(f"  Replan part only: {len(replan_pts) - 1} "
          f"steps, {r_len:.2f} m, "
          f"cost {int(round(10 * r_len))}")
    print(f"  Turns: {'PASS' if ok_turn else 'FAIL'}"
          f"{'' if ok_turn else ' - ' + str(turn_fail)}")
    print(f"  Fold (90 deg in 5 steps): "
          f"{'PASS' if ok_fold else 'FAIL'}"
          f"{'' if ok_fold else ' - ' + str(fold_fail)}")
    foot_txt = ("none" if ok_foot else
                (str(foot_fail) if foot_fail is not None
                 else "curb " + str(first_curb)))
    print(f"  Footprint 6x2.6 strict: "
          f"{'PASS' if ok_foot else 'FAIL'}"
          f" - first off-pavement corner {foot_txt}")
    print(f"  Grass overhang: {grass_n} corners total, "
          f"worst {worst_n} at step {worst_step}, "
          f"curb {curb_n}")
    print(f"  Off the remaining preset: worst "
          f"{worst:.2f} m, avg {avg:.2f} m")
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


# The joined routes. The driven preset (steps 0-102)
# plus the replan. The grid routes skip their start
# cell centre - the preset point already sits there,
# and a 0.46-m hop east would fake a 90-degree turn.
DRIVEN = PRESET_PTS[:REPLAN_STEP + 1]
set_scene(pc_parked())
pts_ctrl = [(c[0] + 0.5, c[1] + 0.5)
            for c in path_ctrl]
judge_joined("A* control (PC parked, no move)",
             DRIVEN + pts_ctrl[1:], pts_ctrl)
set_scene(pc_moved())
pts_a = [(c[0] + 0.5, c[1] + 0.5) for c in path_a]
judge_joined("A* replan (PC moved)", DRIVEN + pts_a[1:],
             pts_a)
if cells_h is not None:
    pts_h = [(c[0] + 0.5, c[1] + 0.5) for c in cells_h]
    heads_h_deg = [h * 45.0 for h in heads_h]
    judge_joined("Hybrid replan (PC moved)",
                 DRIVEN + pts_h[1:], pts_h)
judge_joined("Detour S (swing block, R 6 m)",
             DRIVEN + PTS_S[1:], PTS_S)
judge_joined("Detour A (apron, 4 m south, R 10 m)",
             DRIVEN + PTS_A[1:], PTS_A)
judge_joined("Detour A6 (apron, 6 m south, R 10 m)",
             DRIVEN + PTS_A6[1:], PTS_A6)
# --- CELL ---


# --- SECOND LOOK: THE RIGID TRAILER ---
# The trailer model puts the trailer centre on
# the route 9.575 m behind the tractor (arc
# length) and points it at the hitch. On a
# straight that is exact; in a turn the chord
# is shorter than the arc, so the modelled
# centre sits a little off the rigid distance
# (half the trailer, 8.075 m from the hitch).
# This second look measures that stretch, then
# re-checks the trailer as a rigid bar: same
# heading, centre pulled to exactly 8.075 m
# from the hitch, corners checked against PC.
# It does NOT replace the checker - it asks
# whether a fail is robust or marginal. A fail
# the rigid bar repeats is a real fail. A fail
# the rigid bar clears, by a tenth of a metre,
# is a call the model cannot make - the driver
# checks it on the ground.
def rigid_look(name, joined_pts):
    """Takes in: a name and a joined route.
    Does: follows the trailer, measures the
    stretch (hitch-to-centre minus the rigid
    8.075 m, worst by size, signed), then
    checks the rigid-bar trailer corners
    against PC's cells in the current scene.
    Produces: nothing, it prints the verdict."""
    heads = headings_of(joined_pts)
    t_pts, t_heads = trailer_follow(joined_pts, heads)
    worst = 0.0
    wst = None
    worst_signed = 0.0
    rigid_fail = None
    rigid_n = 0
    for i, (tp, th) in enumerate(zip(t_pts, t_heads)):
        if tp is None:
            continue
        a = math.radians(heads[i])
        hitch = (joined_pts[i][0]
                 - OVERLAP * math.cos(a),
                 joined_pts[i][1]
                 - OVERLAP * math.sin(a))
        d = math.hypot(hitch[0] - tp[0],
                       hitch[1] - tp[1])
        stretch = d - TRAILER_LEN / 2.0
        if abs(stretch) > abs(worst):
            worst = stretch
            wst = i
            worst_signed = stretch
        ux = math.cos(math.radians(th))
        uy = math.sin(math.radians(th))
        rc = (hitch[0] - (TRAILER_LEN / 2.0) * ux,
              hitch[1] - (TRAILER_LEN / 2.0) * uy)
        corners = rect_corners(rc[0], rc[1], th,
                               TRAILER_LEN,
                               TRAILER_WID)
        for c in corners:
            cx = int(math.floor(c[0]))
            cy = int(math.floor(c[1]))
            if (cx, cy) in PC_NOW:
                rigid_n += 1
                if rigid_fail is None:
                    rigid_fail = (i, c, (cx, cy))
    print(f"{name}: worst model stretch "
          f"{worst_signed:.2f} m at step {wst}, "
          f"rigid-bar PC corners {rigid_n}, first "
          f"{rigid_fail}")


print("--- Second look: the rigid trailer ---")
rigid_look("A* replan", DRIVEN + pts_a[1:])
if cells_h is not None:
    rigid_look("Hybrid replan", DRIVEN + pts_h[1:])
rigid_look("Detour S", DRIVEN + PTS_S[1:])
rigid_look("Detour A (4 m south)",
           DRIVEN + PTS_A[1:])
rigid_look("Detour A6 (6 m south)",
           DRIVEN + PTS_A6[1:])
print("  (A fail the rigid bar repeats is real.")
print("  A fail it clears, by a tenth of a metre,")
print("  is a call the model cannot make.)")
# --- CELL ---


# --- WAIT vs REPLAN: THE DECISION ---
# The wait case has no clock in this file - waiting
# is measured in metres, not minutes. If PC clears,
# the truck resumes the preset: 66 steps, 64.94 m,
# cost 649, ZERO extra metres. The delay is however
# long PC takes, and the driver is the only one who
# can see that. If PC parks and stays, waiting never
# arrives - the replan is the only way to STOP.
# The numbers below are what decides it: the extra
# metres of each replan, against the remaining
# preset, and whether the combo check passes.
print("=== WAIT vs REPLAN - the decision ===")
print(f"WAIT (PC clears, resume preset): "
      f"{len(REMAIN_PTS) - 1} steps, {REMAIN_LEN:.2f} "
      f"m, cost {REMAIN_COST}, extra 0 m, 0 cost")
print(f"  (Delay: however long PC takes - no clock")
print(f"  in this file. If PC parks and stays, the")
print(f"  wait never ends - replan instead.)")
print(f"REPLAN S (swing, R 6 m): cost {COST_S}, "
      f"extra {COST_S - REMAIN_COST} vs the "
      f"remaining preset - FAILS, trailer rear")
print(f"  corner into PC at step 145, cell (83, 15);")
print(f"  the rigid bar repeats it (11 corners).")
print(f"  The shortcut is not drivable.")
print(f"REPLAN A (apron, 4 m south): cost {COST_A}, "
      f"extra {COST_A - REMAIN_COST} vs the "
      f"remaining preset - PASSES, worst 34.9 deg")
print(f"  (the bend, step 101), grass 0, curb 0.")
print(f"  The turn sits 5 m further east than the")
print(f"  old preset's, and the trailer clears PC.")
print(f"REPLAN A6 (apron, 6 m south): cost {COST_A6}, "
      f"extra {COST_A6 - REMAIN_COST} vs the "
      f"remaining preset - PASSES, worst 34.9 deg")
print(f"  (the bend, step 101), grass 0, curb 0.")
print(f"  One knob: the turn 2 m further south.")
print(f"A* grid (paper only - see the judge): cost "
      f"{cost_a}, extra {cost_a - REMAIN_COST} vs "
      f"the remaining preset - turns FAIL, fold")
print(f"  FAIL, articulation 176.7 deg at step 103.")
if cells_h is None:
    print("Hybrid (radius rule): NO PATH - no")
    print("  drivable replan from this cell.")
else:
    len_h = preset_length(pts_h)
    cost_h_len = int(round(10 * len_h))
    print(f"Hybrid (radius rule): {len(cells_h) - 1} "
          f"steps, {len_h:.2f} m - cost {cost_h} "
          f"Hybrid-priced, {cost_h_len} by length "
          f"(+{cost_h_len - REMAIN_COST} vs the "
          f"remaining preset) - FAILS, turns and")
    print(f"  fold FAIL, worst 66.8 deg at step 104")
    print(f"  (over the working 50), tractor corner")
    print(f"  and trailer into PC at (95, 14).")
    print(f"  The centreline is clear; the body is")
    print(f"  not. (Two pricings: Hybrid charges an")
    print(f"  arc 14 and a diagonal straight 10, so")
    print(f"  its 576 is not the length cost 651.)")
print("The rule: wait while PC is still moving and")
print("looks like clearing - it costs 0 extra")
print("metres. Replan once PC is parked and staying,")
print("and take A: the cheapest replan that passes.")
print("A6 passes too, 40 cost more. S is out on a")
print("real contact; Hybrid is out on the fold and")
print("the 66.8-degree peak.")
# --- CELL ---


# --- AFTER STOP - the line-up and the back-up. ---
# STOP is north of B7's column. The drawing's
# dotted line runs straight south from STOP into
# B7 - the line-up and the back-up together are
# that one straight line, split at the line-up
# point (63, 18), 17 m north of the dock face.
# The truck faces NORTH at STOP and REVERSES
# south - the line-up is a reverse, not a drive.
# The back-up is the same reverse continuing into
# the bay - the trailer's body inside the bay is
# NOT checked here: the bay is one cell deep in
# this model, a known limit. The job costs 340
# (170 + 170) on every route in this file - the
# replan changes the drive to STOP, not the job.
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


BACKUP_CELLS = [(63, 18)] + [(63, y)
                             for y in range(17, 0, -1)]
pts_l = lineup_points()
cells_l = [(int(math.floor(p[0])),
            int(math.floor(p[1]))) for p in pts_l]
(ok_l, msg_l) = check_route(BLOCKED, cells_l, STOP,
                            (63, 18),
                            price_path(cells_l))
print("Line-up STOP to (63, 18):",
      len(pts_l) - 1, "steps, cost",
      int(round(10 * preset_length(pts_l))),
      "- route check",
      "PASS" if ok_l else "FAIL", "-", msg_l)
(ok_b, msg_b) = check_route(BLOCKED, BACKUP_CELLS,
                            (63, 18), B7,
                            price_path(BACKUP_CELLS))
print("Back-up (63, 18) to B7:",
      len(BACKUP_CELLS) - 1, "steps, cost",
      price_path(BACKUP_CELLS),
      "- route check",
      "PASS" if ok_b else "FAIL", "-", msg_b)
JOB_COST = 170 + 170
print(f"Job after STOP: {JOB_COST} (line-up 170 + "
      f"back-up 170) - the same on every route.")
print("=== FULL JOURNEY (driven + replan + job) ===")
print(f"Driven so far: {DRIVEN_COST} "
      f"({REPLAN_STEP} steps, {DRIVEN_LEN:.2f} m)")
print(f"Via WAIT (resume preset): "
      f"{DRIVEN_COST} + {REMAIN_COST} + {JOB_COST} = "
      f"{DRIVEN_COST + REMAIN_COST + JOB_COST}")
print(f"Via detour S: {DRIVEN_COST} + {COST_S} + "
      f"{JOB_COST} = {DRIVEN_COST + COST_S + JOB_COST}")
print(f"  (fails - trailer rear corner into PC.)")
print(f"Via detour A: {DRIVEN_COST} + {COST_A} + "
      f"{JOB_COST} = {DRIVEN_COST + COST_A + JOB_COST}")
print(f"  (passes - the cheapest replan that works.)")
print(f"Via detour A6: {DRIVEN_COST} + {COST_A6} + "
      f"{JOB_COST} = {DRIVEN_COST + COST_A6 + JOB_COST}")
print(f"  (passes too - 40 cost more than A.)")
print(f"Via A* grid (paper only): {DRIVEN_COST} + "
      f"{cost_a} + {JOB_COST} = "
      f"{DRIVEN_COST + cost_a + JOB_COST}")
print(f"Whole preset, no PC move: 1668 + 340 = 2008")
print("  (the wait case must match it - 1019 + 649")
print("  + 340 = 2008. If it does not, a number")
print("  above is wrong.)")
# --- CELL ---


# Checker runs, and the fakes it must catch.
# Scene: PC moved - the world the replan runs in.
set_scene(pc_moved())
ok_a, msg_a = check_route(BLOCKED, path_a, REPLAN_CELL,
                          STOP, cost_a)
print(f"A* replan route: check "
      f"{'PASS' if ok_a else 'FAIL'} - {msg_a}")
if cells_h is not None:
    ok_h, msg_h = check_hybrid_from(cells_h, heads_h,
                                    cost_h, REPLAN_CELL,
                                    STOP)
    print(f"Hybrid replan route: check "
          f"{'PASS' if ok_h else 'FAIL'} - {msg_h}")
ok_s, msg_s = check_continuous_from(
    PTS_S, REPLAN_PT, (63.5, 35.5), LEN_S)
print(f"Detour S route: check "
      f"{'PASS' if ok_s else 'FAIL'} - {msg_s}")
ok_ap, msg_ap = check_continuous_from(
    PTS_A, REPLAN_PT, (63.5, 35.5), LEN_A)
print(f"Detour A route: check "
      f"{'PASS' if ok_ap else 'FAIL'} - {msg_ap}")
ok_a6, msg_a6 = check_continuous_from(
    PTS_A6, REPLAN_PT, (63.5, 35.5), LEN_A6)
print(f"Detour A6 route: check "
      f"{'PASS' if ok_a6 else 'FAIL'} - {msg_a6}")
# Fake 1: a doctored total for the A* replan.
ok_f, msg_f = check_route(BLOCKED, path_a, REPLAN_CELL,
                          STOP, cost_a + 10)
print(f"Doctored total: route check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the measured total is real.)")
# Fake 2: the remaining preset itself, driven
# through PC's new spot - the route the truck
# would take if it ignored the move. It must
# FAIL at the first preset cell inside PC.
preset_cells = [(int(math.floor(p[0])),
                 int(math.floor(p[1])))
                for p in PRESET_PTS]
ok_p, msg_p = check_route(BLOCKED_MOVED, preset_cells,
                          START, STOP,
                          price_path(preset_cells))
print(f"Preset through PC: route check "
      f"{'PASS' if ok_p else 'FAIL'} - {msg_p}")
print("  (expect FAIL - the west leg runs through")
print("  PC's cells, first at step 119, (95, 14).)")
# Fake 3: a replan that jumps two cells.
fake_jump = [REPLAN_CELL,
             (REPLAN_CELL[0] - 2, REPLAN_CELL[1]),
             STOP]
ok_j, msg_j = check_route(BLOCKED, fake_jump,
                          REPLAN_CELL, STOP, 0)
print(f"Jumping replan: route check "
      f"{'PASS' if ok_j else 'FAIL'} - {msg_j}")
print(f"  (expect FAIL - {REPLAN_CELL} to "
      f"({REPLAN_CELL[0] - 2}, {REPLAN_CELL[1]}) "
      f"is 2 m.)")
# Fake 4: a doctored length for detour S.
ok_d, msg_d = check_continuous_from(
    PTS_S, REPLAN_PT, (63.5, 35.5), LEN_S + 1.0)
print(f"Detour S doctored length: check "
      f"{'PASS' if ok_d else 'FAIL'} - {msg_d}")
print("  (expect FAIL - the measured length is real.)")
# --- CELL ---


def draw_replan():
    """Takes in: nothing.
    Does: draws the yard once - the preset in red
    (the benchmark), detour S in green, detour A
    in orange, the A* replan in blue dashed, PC
    moved in dark blue. Truck rectangle 6 x 2.6
    at the replan point, facing south, arrow
    south, trailer outline behind it (north, on
    the bend). STOP gold, B7 red.
    Produces: the plot.
    """
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    pc = pc_moved()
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
    ax.plot([p[0] for p in PRESET_PTS],
            [p[1] for p in PRESET_PTS],
            color="red", marker="o", markersize=2,
            label="preset (168/1668) - blocked by PC")
    ax.plot([p[0] for p in PTS_S],
            [p[1] for p in PTS_S],
            color="green", marker="o", markersize=2,
            label="detour S (swing, R 6 m) - FAILS")
    ax.plot([p[0] for p in PTS_A],
            [p[1] for p in PTS_A],
            color="orange", marker="o", markersize=2,
            label="detour A (apron, 4 m) - PASSES")
    ax.plot([p[0] for p in PTS_A6],
            [p[1] for p in PTS_A6],
            color="purple", marker="o", markersize=2,
            label="detour A6 (apron, 6 m) - PASSES")
    ax.plot([c[0] + 0.5 for c in path_a],
            [c[1] + 0.5 for c in path_a],
            color="blue", linestyle="--", marker="o",
            markersize=2,
            label="A* replan (paper only)")
    joined_s = DRIVEN + PTS_S[1:]
    heads_s = headings_of(joined_s)
    t_pts, t_heads = trailer_follow(joined_s, heads_s)
    i = REPLAN_STEP
    corners = rect_corners(REPLAN_PT[0], REPLAN_PT[1],
                           REPLAN_HEAD)
    ax.add_patch(plt.Polygon(corners, closed=True,
                             facecolor="red",
                             edgecolor="darkred",
                             alpha=0.6))
    ax.annotate("", xy=(REPLAN_PT[0], 20.5),
                xytext=(REPLAN_PT[0], 23.5),
                arrowprops=dict(arrowstyle="->",
                                color="navy", lw=2))
    if t_pts[i] is not None:
        t_corners = rect_corners(
            t_pts[i][0], t_pts[i][1], t_heads[i],
            TRAILER_LEN, TRAILER_WID)
        ax.add_patch(plt.Polygon(t_corners, closed=True,
                                 facecolor="red",
                                 edgecolor="darkred",
                                 alpha=0.3))
    ax.add_patch(plt.Rectangle((STOP[0], STOP[1]), 1, 1,
                               facecolor="gold"))
    ax.add_patch(plt.Rectangle((B7[0], B7[1]), 1, 1,
                               facecolor="red"))
    ax.set_xlim(55, 110)
    ax.set_ylim(0, 45)
    ax.set_xticks(range(55, 111, 5))
    ax.set_yticks(range(0, 46, 5))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title("Live replan - PC moved across the"
                 " west leg\ntan = pavement, green = "
                 "grass (no-drive), blue = PC")
    plt.show()


draw_replan()
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. The truck is at preset step 102, cell (106, 24),
#    heading south, when PC parks across the west
#    leg. Why is the wait case 0 extra metres - and
#    what is the one thing the wait case cannot
#    answer that only the driver, watching PC, can?
#    (Clue: waiting costs no distance at all - the
#    truck resumes the preset, 66 steps, 64.94 m,
#    cost 649. What it cannot answer is HOW LONG
#    PC takes to clear. There is no clock in this
#    file. If PC parks and stays, the wait never
#    ends - and the replan is the only way to STOP.)
# 2. A* finds the cheapest replan on paper. Why is
#    it not a route the driver can take - and what
#    exactly fails on it, turn, fold, or trailer?
#    (Clue: A* only checks the cell centre is free.
#    It turns 90 degrees in one step, twice - the
#    turn check and the fold check both fail, and
#    the trailer follows a corner the tractor cut
#    on a point. The cheapest route on paper is the
#    one the trailer cannot follow. What does that
#    say about what A* minimises?)
# 3. Detour S is SHORTER than the remaining preset
#    and detour A is LONGER. What buys the short
#    cut - and what does it cost in articulation?
#    (Clue: S cuts the corner at y 18.50 instead of
#    going south to y 14.50, on a 6-m arc - the
#    radius the preset's bottom arc rejected. A
#    goes south to y 10.50 on 10-m arcs, the same
#    radii as the preset. Shorter is not kinder:
#    the angle is the price of the shortcut. But
#    S does not fail on the angle - it fails
#    because the trailer's rear corner swings
#    south into PC during the north turn. The
#    shortcut's price is clearance, not angle.)
# 4. Detour A passes on the new preset - the turn
#    sits 5 m further east, and the trailer clears
#    PC (0 corners, worst 34.9 deg). On the old
#    preset it failed by 0.08 m - one front corner,
#    (95.94, 13.08), in PC's cell (95, 13). Detour
#    A6, the turn 2 m further south, passes clean
#    too, 40 cost more. Which detour does the
#    driver take - and what does the 2 m buy now?
#    (Clue: A is the cheapest replan that passes.
#    A6 buys the same clearance with more room -
#    the turn further south moves the whole arc,
#    and the trailer with it, further from PC.
#    On the old preset the rigid bar cleared A
#    while the checker failed it by a tenth of a
#    metre - the model could not decide it.)
# 5. The joined route matters: the detours are
#    judged joined to the driven preset, not
#    alone. Why - what would judging a detour
#    alone get wrong about the trailer?
#    (Clue: alone, the trailer starts straight -
#    the model puts it on the route behind the
#    tractor with no fold in it. Joined, the
#    trailer is still folded from the bend's
#    square at the replan point, and the detour's
#    first turn meets a trailer that has not
#    straightened out yet. The join is the truth.)
# 6. Hybrid A* either finds a drivable replan or
#    finds no path under the radius rule. What
#    does each answer mean for the driver - and
#    why is NO PATH an answer, not a failure of
#    the file? (Clue: a path under the radius rule
#    is a route with 10-m arcs the truck can
#    actually drive. No path means no such route
#    exists from this cell, heading south - the
#    driver must wait, or take a hand-built
#    detour like S or A. The planner saying no
#    is the planner doing its job. Here Hybrid
#    DOES find a route - and it still fails, on
#    the body AND the turn: the centreline is
#    clear of PC, the tractor's corner is not,
#    and the fold peaks at 66.8 degrees, over
#    the working 50.)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
#
# One change to try himself, prediction first: move
# PC one row south (y 12-14 instead of y 13-15)
# and re-run. Predict whether detour A still
# clears PC by 1.2 m, and whether A* changes its
# route - then run it and see. The answer is
# withheld - run it and see.
print("Done. This draft closes when you can explain, in")
print("your own words: why waiting costs 0 extra metres")
print("but cannot answer how long, why the cheapest")
print("replan on paper is not drivable, why the short")
print("cut fails on clearance and not on angle, and")
print("what the turn 2 m further south buys.")
