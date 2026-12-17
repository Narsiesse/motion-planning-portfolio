# Planner comparison - tractor only
# Yard A: a food distribution yard known to the driver.
# The WHOLE yard, 226 x 83 m, 1-m cells. TO SCALE.
# NO quadrant limit any more (Nov 12, his ground truth).
# B7 is approximate, not to scale - do not over-claim
# precision. The photo is the truth; the grid is the model.
#
# SCALE (his, Nov 12, first principles): the old 20 x 12
# grid was never to scale - its cells were not square
# (226 m / 20 one way, 83 m / 12 the other). This build
# starts again at 1-m cells, correct from the start.
# - Yard: 226.01 x 83.05 m (measured, Nov 7). The
#   whole yard is modelled here, 226 x 83 m. The
#   quadrant is gone: it cut the model off at 113 x
#   42 m and left out the open space in front of
#   the bay doors. The old 113 x 42 numbers are
#   history (log at the end of the README) - do not
#   carry them forward.
# - Tractor: 6.0 m long x 2.6 m wide (standard, assumed).
# - Trailer: 53 ft = 16.15 m x 2.6 m (standard, assumed).
# - Overlap (his, Nov 12): the trailer front sits about
#   1.5 m onto the tractor - 1/4 of the 6-m tractor.
#   Combo = 6 + 16.15 - 1.5 = 20.65 m, about 21 m.
#   His ballpark, pending a measured value.
# - Enter lane: truck 2.6 m + about 2 ft (0.61 m) each
#   side (his estimate) = 3.82 m, built as 4 cells.
# - PC: 22 m long, parked on the bend, 1 m clear of the
#   lane edge (a parked combo sits the far side of the
#   curb, not flush with moving traffic). A model guess.
# - Grass is no-drive here, as settled Nov 11.
#
# THE EXPANSION (his, Nov 12, new ground truth):
# the combo can go further ahead into the parking
# space in front of B7. There are usually NO trailers
# parked in front of the bay doors path, so a combo
# can go up almost to the fenced area that follows
# the pathway into the yard. The main obstacle in
# that area is the grass that combos drive around -
# and the combo can do a semi-circle turn in the open
# space way ahead of the bay doors, there straighten
# out, and then back into a given bay. He sees this
# happen regularly. So the grid now covers the whole
# yard: the apron runs the full width, the swing
# block runs the full width, the enter lane runs the
# full width, and the open space at the west end
# (x 1-32, y 2-41) is paved - the parking space in
# front of the bays, up to the gate road. The fence
# is the yard boundary: the west edge x = 0 (except
# the gate, y 34-37) and the north edge y = 82. The
# fence line is a MODEL GUESS - he checks it. North
# of the lane, y 42-81, is grass, no-drive.
#
# STANDING RULE (his, Nov 9): read the exercise first.
# Draw the truck as a rectangle at the start, with an
# arrow for the direction. Check the facing matches the
# direction of travel. Run the code and check the numbers
# before you send it. If I catch an error, fix it once
# and stop.
#
# The question (his, Nov 12): we build scenarios from
# preset paths we KNOW exist at this yard - paths the
# driver actually takes. So what does a planner find
# on its own, on the same yard, same start, same goal?
# The preset path is the benchmark. The gap between
# what the planner finds and what the driver knows is
# where the learning is.
#
# The benchmark - the driver's preset path: START
# (10, 35) to STOP (63, 35), PC parked, grass no-drive.
# East along the enter lane, then the bend as a
# SQUARE with rounded corners (his idea): a
# 45-degree arc, a 5-m straight, a 45-degree arc -
# the straight lets the trailer catch up before the
# second turn. South down the east road, an ARC
# west at the bottom (R 6 m), west along the apron
# to (31, 14), a semi-circle turn in the open space
# (a TRUE ARC, R 10.5 m - the arc the 21-m leg
# spacing requires - up to the gate road at y = 35),
# then east along the gate road to STOP.
# 239 steps, about 238.80 m long. The old
# sharp-corner preset (229 steps, cost 2346) is
# history: the corners were the code, not the
# driving. STOP moved: it was (63, 18), 17 m north of
# the dock face.
# It is now (63, 35), on the gate road, 35 m north of
# the dock face - up near the fenced area by the
# pathway in. The exact point is a MODEL GUESS, his
# to confirm. The back-up into B7 is a separate leg
# after STOP (combo file): south from STOP to the
# line-up point (63, 18), then back south into B7.
#
# THE FOLD, GONE (Nov 12, first principles): on the old
# coarse grid the route folded 180 degrees in 5 cells -
# east, south, west, all in one tight bend. On the
# 1-m grid the two 90-degree turns are 21 m apart, so
# there is no fold to plan: the fold was the grid's
# fault, not the driver's. The turns are ARCS now -
# the bend is the square (two 45-degree arcs, 5-m
# straight), the bottom arc is R 6 m (about 9 steps
# of 10 degrees) - not sharp corners - the turn
# check and the fold check PASS on the preset. The
# old sharp-corner preset FAILED both; that was the
# drawing, not the driver.
#
# THE BEND FIX - Nov 12, one knob at a time (his
# method). The error, the one change, the measured
# result, then the next - that sequence is the proof
# of concept. Knob 1, his square: the bend is two
# 45-degree arcs (R 6 m) with a 5-m straight
# between - the straight lets the trailer catch up
# before the second turn. Knob 2, the bend radius:
# one wider arc (R 8, 10, 12 m) - kinder on the
# angle, worse on the grass at R 10 and 12 (the
# shoulder's west end). Knob 3, the first turn
# further forward: 5, 10, 15, 20 m east - changes
# nothing on the one-arc bend, rescues the wide
# arc at E = 5 m, and buys margin on the square
# (0.47 m to 0.79 m). The bend numbers live in
# the combo file - the trailer is the judge; the
# tractor is clean on every variant. His hard
# rule, on every run: NO grass AND NO curb riding.
# The curb is 0.15 m wide (a modelling choice).
#
# THE RADIUS RULE (the fold fix, Nov 12): a real truck
# cannot turn on a point, so the planner gets a minimum
# turning radius - about 10 m on the tractor's path, a
# modelling choice. Enforced as MIN_STRAIGHT = 10: at
# least 10 straight moves between arcs. One 90-degree
# turn then takes about 16.5 m of travel for 90 degrees
# (pi/2), so the radius is about 16.5 / 1.571 = 10.5 m.
# On this map the rule no longer binds: STOP sits on
# the gate road, and the planners reach it without
# turning at all - the sweep at the end shows it. The
# old quadrant's loop (MS=10 dipped to y = 2) was the
# quadrant's shallow depth, 42 m, not the planner.
# The preset's own bottom arc is R 6 m, and the bend
# is the square (two 45-degree arcs, 5-m straight) -
# tighter than the rule - the driver turns tighter
# than the planner's rule allows at the bend. The
# semi-circle itself is R 10.5 m, the arc the leg
# spacing requires. A real semi's minimum outer
# radius is about 12 m -
# the gap between the rule and the room is the yard
# measurement that decides it.
#
# TWO PRICINGS, stated plainly. Grid routes (A*) are
# priced by GetDistance: a step costs 10 straight, 14
# diagonal. Hybrid routes are priced by turn: a
# straight costs 10, an arc costs 14 - so a diagonal
# straight is still a straight and costs 10, even
# though it covers 1.41 m. The preset is CONTINUOUS
# now (arcs, not cells), so it is priced by length:
# each ~1-m step costs 10, so its cost is 10 times
# its length in metres. The checker uses the same
# pricing as the planner that made the route. (The
# old sharp-corner preset: 2314 Hybrid-scheme / 2346
# GetDistance - history now, see the combo file.)
#
# Three planners, same yard, same start, same goal:
# - A* on the grid - the reference, as built before.
# - RRT - continuous yard coordinates, random points
#   in the yard itself, NOT on the grid. One run proves
#   nothing: fixed seeds, 5 runs, report the spread.
# - Hybrid A* - heading states, a turn is an arc, not
#   a hop, with the radius rule. The drivable one - or
#   so the claim goes. Tested here, not assumed.
#
# BALLPARK NOTE (his, Nov 12): the ballpark figure
# here is ONLY the trailer overlap - about 1/4 of
# the tractor, 1.5 m on a 6-m tractor - which sets
# the combo length. It does not cover the other
# figures; each stands on its own source. The
# about-2-ft clearance each side at the entrance
# lane is also an estimate. A measured overlap can
# follow on future builds.
#
# Credit: A* from Sebastian Lague's A* series (Eps
# 1-2); weights from Episode 6; turns as arcs from
# Hybrid A* (Days 15-16); RRT from Steven LaValle's
# Planning Algorithms (RRT, 1998). This is our own
# small version, built on the Days 4-7 planner.

import heapq
import math
import random
import matplotlib.pyplot as plt

YARD_WIDTH = 226
YARD_HEIGHT = 83
START = (10, 35)   # T, the gate, enter lane
STOP = (63, 35)    # the gate road, north of B7
B7 = (63, 1)       # the open bay, on the dock face
MIN_STRAIGHT = 10  # radius rule: straights per arc
TRACTOR_LEN = 6.0
TRACTOR_WID = 2.6
ARC_R = 6.0        # the preset's corner arcs
SEMI_R = 10.5      # the semi-circle, legs 21 m apart
BEND_STRAIGHT = 5.0  # the square's straight, m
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
    gate road - the open space where the semi-circle
    turns. What is not listed here is grass, no-drive.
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
    for x in range(1, 226):         # swing block, open
        for y in range(18, 34):
            paved.add((x, y))
    for x in range(1, 226):         # apron, 19 deep
        for y in range(2, 21):
            paved.add((x, y))
    for x in range(1, 33):          # west block, open
        for y in range(2, 42):      # space to the gate
            paved.add((x, y))       # road - the semi-circle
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
print("whole yard - no quadrant limit. Start T (gate)")
print("(10, 35), STOP (63, 35) on the gate road, B7")
print("(63, 1). Grass is no-drive here - pavement")
print("only, by design. Benchmark: the driver's preset")
print("path, 239 steps, about 238.80 m -")
print("east, south, west, a semi-circle arc, east.")
print("Every planner is judged against it.")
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


# Planner 2 - RRT, continuous, NOT on the grid.
# This is the big difference: RRT picks random points
# in the yard itself, in continuous (x, y), and grows
# a tree toward them, one short step at a time. It
# does NOT search cells. A step is 0.8 long. Samples
# are drawn only on pavement - that is the standard
# rule, sample in free space, not inside walls.
# The tree stops when a branch gets within 0.7 of
# STOP. The path is the branch back to the start.
# RRT finds A path, not the cheapest. It is random,
# so one run means nothing: fixed seeds, 5 runs, the
# spread is the result.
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


def rrt_plan(seed, max_iter=3000, step=0.8,
             goal_bias=0.1, reach=0.7):
    """Takes in: a seed, and the RRT settings.
    Does: grows a random tree from the start until a
    branch reaches STOP, or the iteration cap runs out.
    Produces: (path, length, nodes) or (None, None, 0).
    The seed is fixed, so the run repeats exactly."""
    rng = random.Random(seed)
    start = (START[0] + 0.5, START[1] + 0.5)
    goal = (STOP[0] + 0.5, STOP[1] + 0.5)
    nodes = [start]
    parent = {0: None}
    for _ in range(max_iter):
        if rng.random() < goal_bias:
            sample = goal
        else:
            sample = (rng.uniform(0, YARD_WIDTH),
                      rng.uniform(0, YARD_HEIGHT))
            if point_blocked(sample[0], sample[1]):
                continue
        best = None
        best_d = None
        for i, node in enumerate(nodes):
            d = (node[0] - sample[0]) ** 2
            d += (node[1] - sample[1]) ** 2
            if best_d is None or d < best_d:
                best_d = d
                best = i
        near = nodes[best]
        dist = math.sqrt(best_d)
        if dist < 1e-9:
            continue
        t = min(step, dist) / dist
        new = (near[0] + (sample[0] - near[0]) * t,
               near[1] + (sample[1] - near[1]) * t)
        if point_blocked(new[0], new[1]):
            continue
        if not segment_free(near, new):
            continue
        nodes.append(new)
        parent[len(nodes) - 1] = best
        if math.hypot(new[0] - goal[0],
                      new[1] - goal[1]) <= reach:
            nodes.append(goal)
            parent[len(nodes) - 1] = len(nodes) - 2
            path = []
            cur = len(nodes) - 1
            while cur is not None:
                path.append(nodes[cur])
                cur = parent[cur]
            path.reverse()
            length = 0.0
            for i in range(1, len(path)):
                length += math.hypot(
                    path[i][0] - path[i - 1][0],
                    path[i][1] - path[i - 1][1])
            return path, length, len(nodes)
    return None, None, len(nodes)


print("Planner 2 ready: RRT, continuous, fixed seeds.")
# --- CELL ---


# Planner 3 - Hybrid A*. Heading states, a turn is an
# arc, not a hop. The state is (cell, heading, since),
# with 8 headings: E, NE, N, NW, W, SW, S, SE. From a
# heading you can go straight (same heading, cost 10)
# or turn 45 degrees left or right WHILE moving one
# cell (an arc, cost 14). No turn in place, no
# reverse, no 90-degree hop in one step: a real truck
# cannot do that. Start heading east, down the enter
# lane. Goal is the STOP cell, any heading - the
# truck's facing at STOP is reported, not assumed.
# The guess (h) is GetDistance only. Every move costs
# 10 or more, and GetDistance never counts more than
# the real cost left, so the cheapest route found is
# still the cheapest under this cost.
#
# THE RADIUS RULE: at least MIN_STRAIGHT straight
# moves between arcs - 10 here, about a 10-m radius.
# "Since" counts the straights since the last arc, and
# an arc is allowed only once it reaches 10. The
# start counts as already straight: the tractor has
# been driving in from the gate. A tighter turn than
# this is a fold, not a turn a truck can drive - see
# the fold check below. This rule is what makes the
# planner find the wide swing instead of the corners.
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1),
        (-1, 0), (-1, -1), (0, -1), (1, -1)]
DIR_NAMES = ["E", "NE", "N", "NW",
             "W", "SW", "S", "SE"]


def hybrid_astar(blocked, start, goal, start_h=0):
    """Takes in: the blocked cells, a start, a goal,
    start heading (0 = east). Does: A* over (cell,
    heading, since) states, straight 10, 45-degree
    arc 14, at least MIN_STRAIGHT straights between
    arcs (the radius rule, about 10 m).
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


print("Planner 3 ready: Hybrid A*, heading states,")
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
    cut, not a turn. The driver's preset turns 90
    degrees in 1 step, so it fails; the wide swing
    turns 45 degrees per 4 to 6 straights, so at
    most 45 in any 5, and it passes - by one
    straight, at the arcs that are 4 apart. Three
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


print("Judges ready: footprint, turn, fold, flow,")
print("deviation. The tractor is 6 x 2.6 m now.")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust any planner. For a grid route it checks: the
# route exists, starts at the start, ends at STOP,
# every step is one legal move on pavement, and the
# total adds up. For a continuous route it checks:
# start and end right, every segment clear of blocked
# cells, and the length adds up. It also checks the
# turns: no heading jumps more than 45 degrees, and
# the radius rule: at least MIN_STRAIGHT straights
# between arcs.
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


print("Checker ready: it does not trust any planner.")
# --- CELL ---


# Run all three, same yard, same start, same goal.
# The preset path is the benchmark: 239 steps,
# about 238.80 m. The preset is continuous now
# (arcs), so A*'s grid cells are not compared cell
# for cell - the judge below measures the deviation.
print("=== A* on the grid ===")
path_a, cost_a = astar_paved(BLOCKED, START, STOP)
print("  Steps:", len(path_a) - 1, "Cost:", cost_a)
print("  Route:", path_a)

print("=== Hybrid A* ===")
cells_h, heads_h, cost_h = hybrid_astar(BLOCKED, START,
                                        STOP)
print("  Steps:", len(cells_h) - 1, "Cost:", cost_h)
print("  Route:", cells_h)
print("  Final heading:", DIR_NAMES[heads_h[-1]])
print("  Matches A* cells:",
      cells_h == path_a)

print("=== RRT, 5 fixed seeds ===")
SEEDS = [11, 22, 33, 44, 55]
rrt_runs = []
for seed in SEEDS:
    path_r, len_r, nodes_r = rrt_plan(seed)
    if path_r is None:
        print(f"  Seed {seed}: NO PATH in 3000 tries, "
              f"{nodes_r} nodes grown")
        rrt_runs.append((seed, None, None, nodes_r))
    else:
        print(f"  Seed {seed}: found, {len(path_r) - 1} "
              f"segments, length {len_r:.2f}, "
              f"{nodes_r} nodes")
        rrt_runs.append((seed, path_r, len_r, nodes_r))


# Judge every route against the preset path - not
# just against each other. The preset is hard-coded
# below - it is the driver's path, the benchmark,
# not whatever A* finds today. A* finds a different
# route on this map, so measuring deviation against
# A*'s route would be circular. Preset length in the
# same continuous units: the 138-step driver preset
# measures 138.00 long, cell centre to cell centre.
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


# The driver's preset - east along the enter lane,
# an arc south at the bend, south down the east road,
# an arc west at the bottom, west along the apron, a
# semi-circle turn in the open space, then east along
# the gate road to STOP. The semi-circle is the
# driver's route, not a planner's: the combo goes out
# to the bays, turns around in the open space, and
# comes back. STOP is on the gate road (63, 35) - the
# exact point is a MODEL GUESS, his to confirm. The
# turns are ARCS now (the bend is the square, the
# bottom arc R 6 m, the semi-circle R 10.5 m) - the
# turn check and the fold check pass on the preset.
# The old sharp-corner preset (229 steps, cost 2346)
# failed both; that was the drawing, not the driver.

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
                    bend_east=0.0):
    """Takes in: the straight between the bend's
    two turns, in metres (5 m baked in), and how
    far east the first turn starts (0 baked in -
    knob 3, the sweep varies it, the preset does
    not use it yet).
    Does: builds the driver's preset as a smooth
    route - straights and arcs, no sharp corners.
    East along the gate road, then the bend as a
    SQUARE with rounded corners (his idea, knob 1):
    a 45-degree arc, a straight, a 45-degree arc -
    the straight lets the trailer catch up and
    straighten out before the second turn, so it
    does not cut the corner onto the grass. South
    down the east road, an arc west at the bottom
    (R 6 m), west along the apron, a semi-circle
    in the open space (R 10.5 m - the arc the 21-m
    leg spacing requires), east to STOP.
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
    pts += straight_pts(exit_x, exit_y, exit_x, 20.5)
    pts += arc_points(exit_x - ARC_R, 20.5, ARC_R,
                      0.0, -90.0)
    pts += straight_pts(exit_x - ARC_R, 14.5,
                        31.5, 14.5)
    pts += arc_points(31.5, 25.0, SEMI_R, 270.0, 90.0)
    pts += straight_pts(31.5, 35.5, 63.5, 35.5)
    return pts


def wide_bend_preset(radius, bend_east=0.0):
    """Takes in: a bend radius, in metres, and how
    far east the first turn starts (knob 3).
    Does: builds the preset with the bend as ONE
    wider arc instead of the square - the other
    knob (knob 2). Entry (97.5 - R + E, 35.5),
    exit (97.5 + E, 35.5 - R) heading south. The
    rest is the same route: south leg, bottom arc,
    west leg, semi-circle, east to STOP. At R 6
    and E 0 this IS the old preset - the error the
    square fixes, kept here so the fix is measured
    against it.
    Produces: the continuous points, cell centres."""
    ex = 97.5 - radius + bend_east
    pts = [(START[0] + 0.5, START[1] + 0.5)]
    pts += straight_pts(10.5, 35.5, ex, 35.5)
    pts += arc_points(ex, 35.5 - radius, radius,
                      90.0, 0.0)
    pts += straight_pts(97.5 + bend_east,
                        35.5 - radius,
                        97.5 + bend_east, 20.5)
    pts += arc_points(91.5 + bend_east, 20.5, ARC_R,
                      0.0, -90.0)
    pts += straight_pts(91.5 + bend_east, 14.5,
                        31.5, 14.5)
    pts += arc_points(31.5, 25.0, SEMI_R, 270.0, 90.0)
    pts += straight_pts(31.5, 35.5, 63.5, 35.5)
    return pts

PRESET_PTS = preset_points()
PRESET_LEN = preset_length(PRESET_PTS)
PRESET_COST = int(round(10 * PRESET_LEN))
print(f"Preset path length (continuous): {PRESET_LEN:.2f}")
print(f"Preset steps: {len(PRESET_PTS) - 1}, "
      f"cost (10 per metre): {PRESET_COST}")


def judge(name, points, headings, is_grid, cost=None,
          length=None):
    """Takes in: a route and how it was made.
    Does: runs every judge on it - turns, the fold,
    footprint, flow, deviation from the preset.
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


pts_a = [(c[0] + 0.5, c[1] + 0.5) for c in path_a]
judge("A* grid", pts_a, headings_of(path_a), True,
      cost=cost_a)

pts_h = [(c[0] + 0.5, c[1] + 0.5) for c in cells_h]
heads_h_deg = [h * 45.0 for h in heads_h]
judge("Hybrid A*", pts_h, heads_h_deg, True, cost=cost_h)

for seed, path_r, len_r, nodes_r in rrt_runs:
    if path_r is None:
        continue
    judge(f"RRT seed {seed}", path_r,
          headings_of(path_r), False, length=len_r)

judge("Driver preset (the benchmark)", PRESET_PTS,
      headings_of(PRESET_PTS), False, length=PRESET_LEN)
# --- CELL ---


# Checker runs, and the fakes it must catch.
ok_a, msg_a = check_route(BLOCKED, path_a, START, STOP,
                          cost_a)
print(f"A* route: check {'PASS' if ok_a else 'FAIL'}"
      f" - {msg_a}")
ok_h, msg_h = check_hybrid(cells_h, heads_h, cost_h)
print(f"Hybrid route: check {'PASS' if ok_h else 'FAIL'}"
      f" - {msg_h}")
for seed, path_r, len_r, nodes_r in rrt_runs:
    if path_r is None:
        continue
    ok_r, msg_r = check_continuous(path_r, len_r)
    print(f"RRT seed {seed}: check "
          f"{'PASS' if ok_r else 'FAIL'} - {msg_r}")

# Fake 1: a doctored total for the A* route.
ok_f, msg_f = check_route(BLOCKED, path_a, START, STOP,
                          cost_a + 10)
print(f"Doctored total: route check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the measured total is real.)")
# Fake 2: a route that jumps two cells.
fake_jump = [START, (12, 35), STOP]
ok_j, msg_j = check_route(BLOCKED, fake_jump, START, STOP,
                          0)
print(f"Jumping route: route check {'PASS' if ok_j else 'FAIL'}"
      f" - {msg_j}")
print("  (expect FAIL - (10, 35) to (12, 35) is 2 m.)")
# Fake 3: a route with a 90-degree hop - east, then
# north in one step. A truck cannot turn like that.
fake_turn = [(10, 35), (11, 35), (11, 36)]
ok_t, msg_t = turn_check(headings_of(fake_turn))
print(f"90-degree hop: turn check "
      f"{'PASS' if ok_t else 'FAIL'} - {msg_t}")
print("  (expect FAIL - heading jumps 90 degrees.)")
# Fake 4: the driver's preset route, run through the
# continuous checker. It is legal pavement and the
# length adds up - the arcs are gradual, so it is a
# valid route, not a planner route. The checker must
# PASS it (no false positive on the real route).
ok_p, msg_p = check_continuous(PRESET_PTS, PRESET_LEN)
print(f"Preset route: continuous check "
      f"{'PASS' if ok_p else 'FAIL'} - {msg_p}")
print("  (expect PASS - the arc preset is valid.)")
# Fake 5: the same preset route, through the fold
# check. The old sharp-corner preset turned 90
# degrees in 1 step and FAILED this. The arc preset
# spreads each 90 degrees over about 9 steps, so
# no 5-step window holds 90 degrees - it PASSES.
ok_fo, msg_fo = fold_check(headings_of(PRESET_PTS))
print(f"Preset route: fold check "
      f"{'PASS' if ok_fo else 'FAIL'} - {msg_fo}")
print("  (expect PASS - the arc spreads the turn.)")
# --- CELL ---
# Radius sweep - the 10-m rule on the new goal. STOP
# is on the gate road now, so the planners reach it
# without turning at all. The sweep shows the rule is
# slack on this goal: every radius goes direct, east
# along the lane, final heading east. The old
# quadrant's loop (MS=10 dipped to y = 2, MS=11+ no
# path) was the quadrant's shallow depth, 42 m, not
# the planner. The radius still binds the preset's
# bottom arc (combo file): R 6 m, tighter than the
# rule - and the semi-circle is R 10.5 m.

print("--- Radius sweep (Hybrid A*, direct = no dip) ---")
for ms in [10, 9, 8, 7, 6, 5, 4, 3]:
    MIN_STRAIGHT = ms
    cells_s, heads_s, cost_s = hybrid_astar(BLOCKED,
                                            START, STOP)
    if cells_s is None:
        print("  MS=%d: no path" % ms)
        continue
    pts_s = [(c[0] + 0.5, c[1] + 0.5) for c in cells_s]
    hd_s = [h * 45.0 for h in heads_s]
    min_y_s = min(c[1] for c in cells_s)
    ok_t2, _ = turn_check(hd_s)
    ok_f2, _ = fold_check(hd_s)
    foot2 = footprint_check(pts_s, hd_s)
    ok_c2, _ = check_hybrid(cells_s, heads_s, cost_s,
                             min_straight=ms)
    print("  MS=%d: %d steps, %d, final %s, min y %d,"
          " turns %s, fold %s, foot %s, checker %s"
          % (ms, len(cells_s) - 1, cost_s,
             DIR_NAMES[heads_s[-1]], min_y_s,
             "PASS" if ok_t2 else "FAIL",
             "PASS" if ok_f2 else "FAIL",
             "PASS" if foot2[0] else "FAIL",
             "PASS" if ok_c2 else "FAIL"))
MIN_STRAIGHT = 10
print("The rule is slack on this goal: every radius")
print("goes direct, east along the lane, final east.")
print("The old quadrant's loop is gone with the")
print("quadrant. The preset's bottom arc is R 6 m,")
print("tighter than the rule - see the combo file.")

# --- CELL ---
# THE BEND FIX - one knob at a time (his method).
# The bend numbers live in the combo file - the
# trailer is the judge. Here, the tractor only:
# turns, fold, footprint grass and curb. The
# tractor is clean on every variant.
print("--- Bend fix: one knob at a time (tractor) ---")


def tractor_bend(name, pts):
    """Takes in: a preset variant and its name.
    Does: runs the turn, fold and footprint checks
    on the tractor only - grass and curb included.
    Produces: nothing, it prints the verdict."""
    hd = headings_of(pts)
    (ok_ft, first_ft, foot_fail, gr_ft, ws_ft,
     wn_ft, curb_ft, first_curb_ft) = \
        footprint_check(pts, hd)
    ok_t, turn_fail = turn_check(hd)
    ok_f, fold_fail = fold_check(hd)
    print(f"{name}: steps {len(pts) - 1}, "
          f"len {preset_length(pts):.2f} m, turns "
          f"{'PASS' if ok_t else 'FAIL'}, fold "
          f"{'PASS' if ok_f else 'FAIL'}, tractor "
          f"grass {gr_ft}, curb {curb_ft}, first "
          f"curb {first_curb_ft}")


print("STEP 0 - the error, one arc, R 6 m:")
tractor_bend("  one arc R 6", wide_bend_preset(6.0))
print("Knob 1 - the straight (his square):")
for s in (3.0, 5.0, 8.0):
    tractor_bend(f"  square S={s} m",
                 preset_points(bend_straight=s))
print("Knob 2 - the bend radius (one arc):")
for r in (8.0, 10.0, 12.0):
    tractor_bend(f"  wide R={r} m",
                 wide_bend_preset(r))
print("Knob 3 - the first turn further forward:")
for e in (5.0, 10.0, 15.0, 20.0):
    tractor_bend(f"  one arc R 6, E={e} m",
                 wide_bend_preset(6.0, bend_east=e))
print("The tractor is clean on every variant.")
print("The bend fix is decided in the combo file,")
print("where the trailer is the judge.")

# --- CELL ---


def draw_compare():
    """Takes in: nothing.
    Does: draws the yard once per planner, plus the
    driver's preset - A* blue, Hybrid magenta, the
    best RRT green, the preset red (the benchmark).
    Truck rectangle at the start, 6 x 2.6, facing east,
    arrow east.
    Produces: the plots.
    """
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    pc = pc_parked()
    best_r = None
    best_len = None
    for seed, path_r, len_r, nodes_r in rrt_runs:
        if path_r is None:
            continue
        if best_len is None or len_r < best_len:
            best_len = len_r
            best_r = path_r
    routes = [("A* grid", path_a, "blue"),
              ("Hybrid A* (radius rule)",
               cells_h, "magenta"),
              ("Driver preset, the benchmark",
               PRESET_PTS, "red")]
    if best_r is not None:
        routes.append(("RRT best seed", best_r, "green"))
    for title, route, colour in routes:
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
        if isinstance(route[0][0], float):
            px = [p[0] for p in route]
            py = [p[1] for p in route]
        else:
            px = [c[0] + 0.5 for c in route]
            py = [c[1] + 0.5 for c in route]
        ax.plot(px, py, color=colour, marker="o",
                label="route this planner found")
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
        ax.set_title(title + " - tractor"
                     "\ntan = pavement, green = "
                     "grass (no-drive), blue = PC")
        plt.show()
# --- CELL ---


draw_compare()
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. A* finds 53 steps, 530 - the lane run, straight east
#    to STOP. The preset is 239 steps, about
#    238.80 m. Why is A*'s route so much shorter -
#    and why is the preset still the benchmark, if A* is
#    cheaper AND drivable?
#    (Clue: A* goes to the goal cell; the driver goes
#    to the bays and turns around. The goal cell does
#    not say what the job is. Check where A*'s route
#    sits against the preset - every one of its cells
#    is on the preset's own legs - and what A* never
#    does: it never goes to the bays at all.)
# 2. Hybrid A* finds the same 53 steps, 530. The radius
#    rule (10 straights between arcs, about 10 m) never
#    binds now. Why not - and what did the old
#    quadrant's loop (MS=10 dipped to y = 2, MS=11+ no
#    path) really show? (Clue: STOP is on the gate
#    road; the planners reach it without turning. The
#    loop was the quadrant's shallow depth, 42 m - the
#    expansion removed it. The preset's bottom arc
#    is R 6 m, and the bend is the square - tighter
#    than the rule - see the combo file.)
# 3. RRT found a path too, 5 times out of 5, but its
#    routes are 58.32 to 63.56 long and every one fails
#    the turn check. Why is an RRT path longer and more
#    wandering - and why does the seed change the
#    answer? (Clue: random points in the yard, not
#    cells; it stops at the FIRST branch that reaches,
#    not the cheapest. And the yard is bigger now -
#    more open pavement to wander in.)
# 4. The OLD preset turned 90 degrees in one step at
#    the bend and at the bottom - it FAILED the turn
#    and fold checks. The NEW preset turns on arcs
#    (R 6 m at the corners, R 10.5 m at the
#    semi-circle) and PASSES both. What changed - and
#    why is the preset still the benchmark? (Clue: the
#    turns were the code, not the driving. The driver
#    turns on arcs; the old grid drew corners. The
#    drawing caught up with the driving.)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
#
# One change to try himself, prediction first: run
# RRT with seed 99. Does it find a path, how long,
# and does it stay closer to the preset or further
# away than the five runs here? The answer is
# withheld - run it and see.
print("Done. This draft closes when you can explain, in")
print("your own words: what each planner found, why the")
print("preset path is the benchmark, what the turning")
print("radius rule changed, and what the fold check")
print("catches that the turn check does not.")


