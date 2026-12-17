# RRT* on the turn
# Yard A: a food distribution yard known to the driver.
# NEVER use real company, site, street or town names
# anywhere in this file. Whole yard 226 x 83 m,
# 1-m cells. START at the gate road. STOP at (63, 35)
# FACING NORTH (the truck reverses south from there).
# B7 is at (63, 1). Line-up: STOP straight south to
# (63, 18), 17 steps, cost 170. Back-up: straight
# south into B7, 17 steps, cost 170. Lane (gate road)
# y 34-37. Grass is a HARD no-drive, curb too.
# Parking-lot patch (MODEL GUESS, his to confirm):
# paved cells x 60-67, y 38-39.
#
# THE BENCHMARK. The driver's preset (the manoeuvre,
# east, south, west, north): 158 steps, 156.82 m,
# cost 1568, worst articulation 34.9 deg at step 96
# (the bend's square), bottom arc 29.7 deg at step 99,
# north turn 29.2 deg at step 144, grass 0, curb 0.
# The lane run (A* / Hybrid, bare goal cell): 53 steps,
# cost 530. Cost gap 1038 at every price; flip at
# grass 1 (47 -> 13 grass cells). Articulation working
# limit 50 deg (old 45 shown as the fail at 47.5 deg
# - show both, never hide the old fail).
#
# PLAIN RRT, ALREADY MEASURED (the comparison file,
# same yard, same start/goal, seeds 11, 22, 33, 44,
# 55): lengths 58.32-63.94 m, ALL failed the turn
# check, the fold check, and (seed 55) the footprint
# - the tractor's corner reached PC's cell (66, 32)
# at step 69. Every seed failed the combo check on
# the angle (worst 54.2-89.9 deg), trailer grass 0.
# NOTE: the brief for this build quoted 58.32-63.56 -
# that is the TRACTOR file's range. The combo file's
# range is 58.32-63.94 (seed 33 is 63.94 there - the
# parking-lot patch opened one cell it samples).
# This file re-measures plain RRT on the combo map
# and judges it again, so the comparison is live.
#
# WHAT RRT* IS. RRT* is RRT with two extra moves,
# both toward the cheapest route, not just any route:
# 1. CHEAPEST PARENT: when a new node lands, look at
#    every tree node within RADIUS (2.0 m here) and
#    join the one that gives the cheapest cost from
#    the start - not just the nearest one.
# 2. REWIRING: after joining, look at those same
#    neighbours again - if any of them is cheaper
#    through the NEW node than through its old parent,
#    re-parent it through the new node (and carry the
#    saving down to its whole subtree, so the costs
#    stay true). A rewire never breaks the tree: the
#    new edge is checked clear first, like any other.
# The sampler, the step (0.8 m), the goal bias (0.1),
# the reach (0.7 m) and the seeds are the SAME as plain
# RRT. Same seeds, same samples, same node positions -
# only the wiring differs. That is the controlled
# comparison: any change in the result is the wiring.
#
# THE STOPPING RULE - TWO NUMBERS PER RUN. Plain RRT
# stops the first time a branch reaches STOP. RRT*
# records that FIRST REACH (same rule, comparable),
# then KEEPS SAMPLING to the 3000-iteration cap and
# reports the FINAL BEST - the cheapest goal link in
# the finished tree. If rewiring is worth anything,
# the final should beat the first. If it does not,
# that is the finding, not a failure to hide.
# First reach comes at iteration 161-244, with only
# 89-121 nodes in the tree. The other ~2800 iterations
# are where rewiring gets its chance - or does not.
#
# THE HEADLINE, READ THE RUN BELOW, NOT THIS LIST:
# RRT* is shorter than plain RRT on every seed
# (first reach 55.61-59.46 m, final 55.49-59.26 m),
# and its failures are NARROWER - turn jumps of
# 46-62 deg instead of 73-87, fold totals of 91-104
# instead of 93-206. But it still FAILS the turn
# check on 4 of 5 seeds, the fold check on 4 of 5,
# and the combo check on 3 of 5 finals. Seed 11 is
# the exception: it PASSES turns, fold, footprint
# and combo - worst articulation 49.99 deg at step 36,
# 0.01 deg inside the working 50. One seed passing
# by 0.01 deg is luck, not a drivable planner.
# Seed 55 fails the footprint on both RRT and RRT*:
# the tractor's corner clips PC's cell (66, 32).
# And the rewiring itself: 0 rewires before first
# reach on ALL five seeds, 59-80 in the rest of the
# run - buying 0.00-1.20 m on the goal path. The
# cheapest-parent choice does the work; the rewiring
# does almost none of it, on this yard, at this size.
# RRT* still has no facing and no job in the goal:
# like the lane run, it finds a short trip to a cell,
# not the driver's manoeuvre to the bays.
#
# STANDING RULE (his, Nov 9): read the exercise first.
# Draw the truck as a rectangle at the start, with an
# arrow for the direction. Check the facing matches
# the direction of travel. Run the code and check the
# numbers before you send it. If I catch an error,
# fix it once and stop.
#
# Credit: RRT from Steven LaValle's Planning
# Algorithms (RRT, 1998); RRT* from Karaman and
# Frazzoli (Sampling-based Algorithms for Optimal
# Motion Planning, 2011). The map, the preset, the
# footprint/combo checks and the plain RRT are
# reused from the comparison file, unchanged.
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
CURB_W = 0.15        # curb width, m - a choice
RRT_STAR_RADIUS = 2.0  # rewiring radius, m - a
                       # new node looks for a cheaper
                       # parent, and for rewires,
                       # within this distance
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
print("path, 158 steps, about 156.82 m -")
print("east, south, west, north.")
print("Every planner is judged against it. Stage 2 adds")
print("the trailer.")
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

# RRT* - the rewiring variant. Same sampler, same
# step, same goal bias, same reach, same seeds as
# rrt_plan above - so the same seed draws the same
# samples in the same order, and the tree grows the
# same node positions. Only the wiring differs.
# Two extra moves per new node, both inside
# RRT_STAR_RADIUS (2.0 m): pick the cheapest parent
# among the neighbours (not just the nearest), then
# rewire any neighbour that is cheaper through the
# new node - carrying the saving down its whole
# subtree, so every node's cost stays true. The run
# records the FIRST REACH (same stopping rule as
# plain RRT) and then keeps sampling to the cap,
# reporting the FINAL BEST - the cheapest goal link
# in the finished tree, found by rescanning every
# node within reach of STOP with its final cost.
# (Rescan, not memory: rewiring after a goal link is
# first seen can cheapen an older node near STOP.)
def rrt_star_plan(seed, max_iter=3000, step=0.8,
                  goal_bias=0.1, reach=0.7,
                  radius=RRT_STAR_RADIUS):
    """Takes in: a seed, and the RRT* settings.
    Does: grows a random tree from the start with
    cheapest-parent choice and rewiring, records
    the first reach of STOP, then keeps sampling
    to the cap and keeps the cheapest goal link.
    Produces: (first, final, nodes, rewires), where
    first is (path, length, nodes, rewires, iters)
    at first reach (or None), and final is (path,
    length) for the cheapest goal link in the
    finished tree (or None). The seed is fixed,
    so the run repeats exactly."""
    rng = random.Random(seed)
    start = (START[0] + 0.5, START[1] + 0.5)
    goal = (STOP[0] + 0.5, STOP[1] + 0.5)
    nodes = [start]
    parent = {0: None}
    cost = {0: 0.0}
    children = {0: []}
    rewires = 0
    first = None
    for it in range(max_iter):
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
        neigh = []
        for i, node in enumerate(nodes):
            d = math.hypot(node[0] - new[0],
                           node[1] - new[1])
            if d <= radius:
                neigh.append((i, d))
        best_par = best
        best_c = cost[best] + math.hypot(
            new[0] - near[0], new[1] - near[1])
        for i, d in neigh:
            if i == best:
                continue
            if not segment_free(nodes[i], new):
                continue
            c = cost[i] + d
            if c < best_c - 1e-9:
                best_c = c
                best_par = i
        nodes.append(new)
        nid = len(nodes) - 1
        parent[nid] = best_par
        cost[nid] = best_c
        children[nid] = []
        children[best_par].append(nid)
        for i, d in neigh:
            if i == best_par:
                continue
            if cost[nid] + d < cost[i] - 1e-9:
                if segment_free(new, nodes[i]):
                    old = parent[i]
                    children[old].remove(i)
                    parent[i] = nid
                    children[nid].append(i)
                    delta = cost[nid] + d - cost[i]
                    cost[i] = cost[nid] + d
                    stack = [i]
                    while stack:
                        cur = stack.pop()
                        for ch in children[cur]:
                            cost[ch] += delta
                            stack.append(ch)
                    rewires += 1
        if first is None:
            dg = math.hypot(new[0] - goal[0],
                            new[1] - goal[1])
            if dg <= reach:
                path = []
                cur = nid
                while cur is not None:
                    path.append(nodes[cur])
                    cur = parent[cur]
                path.reverse()
                path.append(goal)
                length = 0.0
                for k in range(1, len(path)):
                    length += math.hypot(
                        path[k][0] - path[k - 1][0],
                        path[k][1] - path[k - 1][1])
                first = (path, length, len(nodes),
                         rewires, it + 1)
    best_goal = None
    best_cost = None
    for i, node in enumerate(nodes):
        dg = math.hypot(node[0] - goal[0],
                        node[1] - goal[1])
        if dg <= reach:
            cand = cost[i] + dg
            if best_cost is None or cand < best_cost:
                best_cost = cand
                best_goal = i
    if best_goal is None:
        return first, None, len(nodes), rewires
    path = []
    cur = best_goal
    while cur is not None:
        path.append(nodes[cur])
        cur = parent[cur]
    path.reverse()
    path.append(goal)
    length = 0.0
    for k in range(1, len(path)):
        length += math.hypot(
            path[k][0] - path[k - 1][0],
            path[k][1] - path[k - 1][1])
    return first, (path, length), len(nodes), rewires


def rrt_star_cost(length):
    """Takes in: a route length in metres.
    Does: prices it the way the preset is priced -
    10 per metre, so a continuous route and the
    preset compare on the same scale.
    Produces: that cost, rounded to a whole number."""
    return int(round(10 * length))


print("Planner 2* ready: RRT*, cheapest parent plus")
print("rewiring within 2.0 m, same sampler, same seeds.")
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


print("Judges ready: footprint, turn, fold, flow,")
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


# The north turn is a corner now, not a
# semi-circle: the drawing's final leg into
# STOP heads north, so the preset turns from
# west to north at STOP's column. The segment
# below isolates that corner, the same way the
# old semi-circle segment isolated the turn
# before it - so the radius sweep measures the
# corner alone, not the whole preset.
def north_segment(radius):
    """Takes in: the north turn radius, in metres.
    Does: builds the north corner only - 30 steps
    of west leg first (so the trailer has entered
    before the turn starts), the corner, then 10
    steps north. The heading changes gradually,
    about 10 degrees a step on the R 6 m corner.
    Produces: the continuous points, cell centres."""
    pts = [(93.5, 14.5)]
    pts += straight_pts(93.5, 14.5,
                        63.5 + radius, 14.5)
    pts += arc_points(63.5 + radius,
                      14.5 + radius, radius,
                      270.0, 180.0)
    pts += straight_pts(63.5, 14.5 + radius,
                        63.5, 24.5 + radius)
    return pts


# The driver's preset - east along the enter lane,
# an arc south at the bend, south down the east road,
# an arc west at the bottom, west along the apron, a
# corner north at STOP's column, north up STOP's
# column to STOP (63, 35). The turns are ARCS now
# (corner arcs R 6 m at the bend, R 10 m at the
# bottom and the north turn) - the turn check and
# the fold check pass on the preset. The old
# sharp-corner preset (229 steps, cost 2346) failed
# both; that was the drawing, not the driver.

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
                    bend_east=0.0, bottom_r=BOT_R,
                    north_r=NORTH_R):
    """Takes in: the straight between the bend's
    two turns, in metres (5 m baked in), how
    far east the first turn starts (0 baked in -
    knob 3, the sweep varies it, the preset does
    not use it yet), the bottom arc radius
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


def wide_bend_preset(radius, bend_east=0.0,
                     bottom_r=BOT_R, north_r=NORTH_R):
    """Takes in: a bend radius, in metres, how
    far east the first turn starts (knob 3), the
    bottom arc radius (10 m baked in - the
    bottom fix; the bend sweep passes 6 m, the
    old bottom, so it measures the bend knob
    alone), and the north turn radius (10 m).
    Does: builds the preset with the bend as ONE
    wider arc instead of the square - the other
    knob (knob 2). Entry (97.5 - R + E, 35.5),
    exit (97.5 + E, 35.5 - R) heading south. The
    rest is the same route: south leg, bottom arc
    (the turn starts earlier so the west leg stays
    at y = 14.5), west leg, corner north, north
    to STOP. At R 6 and E 0 this IS the old preset -
    the error the square fixes, kept here so the
    fix is measured against it.
    Produces: the continuous points, cell centres."""
    ex = 97.5 - radius + bend_east
    pts = [(START[0] + 0.5, START[1] + 0.5)]
    pts += straight_pts(10.5, 35.5, ex, 35.5)
    pts += arc_points(ex, 35.5 - radius, radius,
                      90.0, 0.0)
    pts += straight_pts(97.5 + bend_east,
                        35.5 - radius,
                        97.5 + bend_east,
                        14.5 + bottom_r)
    pts += arc_points(97.5 + bend_east - bottom_r,
                      14.5 + bottom_r, bottom_r,
                      0.0, -90.0)
    pts += straight_pts(97.5 + bend_east - bottom_r,
                        14.5, 63.5 + north_r, 14.5)
    pts += arc_points(63.5 + north_r,
                      14.5 + north_r, north_r,
                      270.0, 180.0)
    pts += straight_pts(63.5, 14.5 + north_r,
                        63.5, 35.5)
    return pts

PRESET_PTS = preset_points()
PRESET_LEN = preset_length(PRESET_PTS)
PRESET_COST = int(round(10 * PRESET_LEN))
print(f"Preset path length (continuous): {PRESET_LEN:.2f}")
print(f"Preset steps: {len(PRESET_PTS) - 1}, "
      f"cost (10 per metre): {PRESET_COST}")

# Run all three, same yard, same start, same goal.
# A* is the lane run. Plain RRT is re-measured here,
# live, on the combo map - so the comparison is not
# quoted from the other file. RRT* runs on the same
# five seeds, and reports two numbers per seed: the
# FIRST REACH (same stopping rule as plain RRT) and
# the FINAL BEST (cheapest goal link after the full
# 3000-iteration cap). The cost of a continuous route
# is 10 per metre, the preset's pricing.
print("=== A* on the grid ===")
path_a, cost_a = astar_paved(BLOCKED, START, STOP)
print("  Steps:", len(path_a) - 1, "Cost:", cost_a)
print("  Route:", path_a)

print("=== RRT, 5 fixed seeds (re-measured) ===")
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
              f"segments, length {len_r:.2f}, cost "
              f"{rrt_star_cost(len_r)}, "
              f"{nodes_r} nodes")
        rrt_runs.append((seed, path_r, len_r, nodes_r))

print("=== RRT*, 5 fixed seeds ===")
star_runs = []
for seed in SEEDS:
    first_s, final_s, nodes_s, rew_s = \
        rrt_star_plan(seed)
    if final_s is None:
        print(f"  Seed {seed}: NO PATH in 3000 tries, "
              f"{nodes_s} nodes grown, "
              f"{rew_s} rewires")
        star_runs.append((seed, None, None,
                          nodes_s, rew_s))
        continue
    fp, fl, fn, fr, fi = first_s
    lp, ll = final_s
    print(f"  Seed {seed}: FIRST reach, "
          f"{len(fp) - 1} segments, length {fl:.2f}, "
          f"cost {rrt_star_cost(fl)}, {fn} nodes, "
          f"{fr} rewires, iteration {fi}")
    print(f"  Seed {seed}: FINAL best, "
          f"{len(lp) - 1} segments, length {ll:.2f}, "
          f"cost {rrt_star_cost(ll)}, {nodes_s} nodes, "
          f"{rew_s} rewires, "
          f"gain {fl - ll:.2f} m after first reach")
    star_runs.append((seed, first_s, final_s,
                      nodes_s, rew_s))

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


pts_a = [(c[0] + 0.5, c[1] + 0.5) for c in path_a]
judge("A* grid", pts_a, headings_of(path_a), True,
      cost=cost_a)

for seed, path_r, len_r, nodes_r in rrt_runs:
    if path_r is None:
        continue
    judge(f"RRT seed {seed}", path_r,
          headings_of(path_r), False, length=len_r)

for seed, first_s, final_s, nodes_s, rew_s in \
        star_runs:
    if first_s is None:
        continue
    fp, fl, fn, fr, fi = first_s
    judge(f"RRT* seed {seed} FIRST reach", fp,
          headings_of(fp), False, length=fl)
    lp, ll = final_s
    judge(f"RRT* seed {seed} FINAL best", lp,
          headings_of(lp), False, length=ll)

judge("Driver preset (the benchmark)", PRESET_PTS,
      headings_of(PRESET_PTS), False, length=PRESET_LEN)

# The table, one line per seed, for the README.
# Lengths and costs are 10 per metre, the preset's
# pricing. The turns/fold/footprint/combo verdicts
# are in the judge blocks above; this table carries
# the lengths, the costs, the rewire counts, and
# what the final best gained over the first reach.
print("=== RRT* table (lengths, costs, rewires) ===")
print("Seed | RRT len/cost | RRT* FIRST len/cost | "
      "RRT* FINAL len/cost | rewires | gain")
for (seed, path_r, len_r, nodes_r), \
        (seed2, first_s, final_s, nodes_s, rew_s) \
        in zip(rrt_runs, star_runs):
    fp, fl, fn, fr, fi = first_s
    lp, ll = final_s
    print(f"{seed} | {len_r:.2f}/{rrt_star_cost(len_r)} "
          f"| {fl:.2f}/{rrt_star_cost(fl)} | "
          f"{ll:.2f}/{rrt_star_cost(ll)} | {rew_s} | "
          f"{fl - ll:.2f}")
print("Preset: 158 steps, 156.82 m, cost 1568. "
      "Lane run: 53 steps, cost 530.")
r_lo = min(len_r for _, _, len_r, _ in rrt_runs)
r_hi = max(len_r for _, _, len_r, _ in rrt_runs)
f_lo = min(first_s[1] for _, first_s, _, _, _
           in star_runs)
f_hi = max(first_s[1] for _, first_s, _, _, _
           in star_runs)
g_lo = min(final_s[1] for _, _, final_s, _, _
           in star_runs)
g_hi = max(final_s[1] for _, _, final_s, _, _
           in star_runs)
print(f"Plain RRT range: {r_lo:.2f}-{r_hi:.2f} m. "
      f"RRT* FIRST range: {f_lo:.2f}-{f_hi:.2f} m. "
      f"RRT* FINAL range: {g_lo:.2f}-{g_hi:.2f} m.")
# Seed 11 passes by a hair - print its exact worst
# articulation to 2 decimals, so the 0.01 deg margin
# is a measured number, not a rounded one.
for seed, first_s, final_s, nodes_s, rew_s in \
        star_runs:
    if seed != 11:
        continue
    lp, ll = final_s
    (_, _, exact_w, exact_step, _, _, _, _,
     _, _, _, _) = combo_check(lp, headings_of(lp))
    print(f"Seed 11 FINAL exact worst articulation: "
          f"{exact_w:.2f} deg at step {exact_step} - "
          f"{ARTIC_LIMIT - exact_w:.2f} deg inside "
          f"the working {ARTIC_LIMIT:.0f}")
# --- CELL ---
# Checker runs, and the fakes it must catch.
ok_a, msg_a = check_route(BLOCKED, path_a, START, STOP,
                          cost_a)
print(f"A* route: check {'PASS' if ok_a else 'FAIL'}"
      f" - {msg_a}")
for seed, path_r, len_r, nodes_r in rrt_runs:
    if path_r is None:
        continue
    ok_r, msg_r = check_continuous(path_r, len_r)
    print(f"RRT seed {seed}: check "
          f"{'PASS' if ok_r else 'FAIL'} - {msg_r}")
for seed, first_s, final_s, nodes_s, rew_s in \
        star_runs:
    if first_s is None:
        continue
    fp, fl, fn, fr, fi = first_s
    ok_f, msg_f = check_continuous(fp, fl)
    print(f"RRT* seed {seed} FIRST: check "
          f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
    lp, ll = final_s
    ok_l, msg_l = check_continuous(lp, ll)
    print(f"RRT* seed {seed} FINAL: check "
          f"{'PASS' if ok_l else 'FAIL'} - {msg_l}")

# Fake 1: a doctored total for the A* route.
ok_f1, msg_f1 = check_route(BLOCKED, path_a, START,
                            STOP, cost_a + 10)
print(f"Doctored total: route check "
      f"{'PASS' if ok_f1 else 'FAIL'} - {msg_f1}")
print("  (expect FAIL - the measured total is real.)")
# Fake 2: a route that jumps two cells.
fake_jump = [START, (12, 35), STOP]
ok_j, msg_j = check_route(BLOCKED, fake_jump, START,
                          STOP, 0)
print(f"Jumping route: route check "
      f"{'PASS' if ok_j else 'FAIL'} - {msg_j}")
print("  (expect FAIL - (10, 35) to (12, 35) is 2 m.)")
# Fake 3: a route with a 90-degree hop - east, then
# north in one step. A truck cannot turn like that.
fake_turn = [(10, 35), (11, 35), (11, 36)]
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
# Fake 5: a doctored length for the best RRT* final
# route - the shortest final, seed 44. The points
# are all on pavement and the segments are legal -
# the only lie is the length (1 m added), and the
# checker must catch it.
best_star = min((r for r in star_runs
                 if r[2] is not None),
                key=lambda r: r[2][1])
bs_seed = best_star[0]
bs_path, bs_len = best_star[2]
ok_b, msg_b = check_continuous(bs_path, bs_len + 1.0)
print(f"RRT* seed {bs_seed} FINAL doctored length: "
      f"check {'PASS' if ok_b else 'FAIL'} - {msg_b}")
print("  (expect FAIL - the measured length is real.)")
# Fake 6: a doctored length for that seed's FIRST
# reach, same lie, same checker.
bf_path, bf_len = best_star[1][0], best_star[1][1]
ok_bf, msg_bf = check_continuous(bf_path, bf_len + 1.0)
print(f"RRT* seed {bs_seed} FIRST doctored length: "
      f"check {'PASS' if ok_bf else 'FAIL'} - {msg_bf}")
print("  (expect FAIL - the measured length is real.)")
# Fake 7: the driver's preset route, run through the
# continuous checker. It is legal pavement and the
# length adds up - the arcs are gradual, so it is a
# valid route, not a planner route. The checker must
# PASS it (no false positive on the real route).
ok_p, msg_p = check_continuous(PRESET_PTS, PRESET_LEN)
print(f"Preset route: continuous check "
      f"{'PASS' if ok_p else 'FAIL'} - {msg_p}")
print("  (expect PASS - the arc preset is valid.)")
# Fake 8: the same preset route, through the fold
# check. The old sharp-corner preset turned 90
# degrees in 1 step and FAILED this. The arc preset
# spreads each 90 degrees over about 9 steps, so
# no 5-step window holds 90 degrees - it PASSES.
ok_fo, msg_fo = fold_check(headings_of(PRESET_PTS))
print(f"Preset route: fold check "
      f"{'PASS' if ok_fo else 'FAIL'} - {msg_fo}")
print("  (expect PASS - the arc spreads the turn.)")
# Fake 9: a doctored length for the preset itself,
# through the continuous checker. The preset's
# points are all on pavement and its steps are
# legal - the only lie is the length (1 m added),
# and the checker must catch it.
ok_s, msg_s = check_continuous(PRESET_PTS,
                               PRESET_LEN + 1.0)
print(f"Preset doctored length: check "
      f"{'PASS' if ok_s else 'FAIL'} - {msg_s}")
print("  (expect FAIL - the measured length is real.)")
# --- CELL ---
# --- After STOP - the line-up and the back-up. ---
# STOP is north of B7's column. The drawing's
# dotted line runs straight south from STOP into
# B7 - the line-up and the back-up together are
# that one straight line, split at the line-up
# point (63, 18), 17 m north of the dock face.
# There is NO east leg: the old line-up started
# at (43.5, 35.5), 20 m west of STOP, and drove
# east then south - a place the truck never is
# and a leg the drawing never shows. The truck
# faces NORTH at STOP (the preset's final leg
# heads north) and REVERSES south - the line-up
# is a reverse, not a drive. The back-up is the
# same reverse continuing into the bay - the
# trailer's body inside the bay is NOT checked
# here: the bay is one cell deep in this model,
# a known limit.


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
hd_l = headings_of(pts_l)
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
print("  (expect 17 steps, cost 170 - straight")
print("  south from STOP, no turn, no east leg.)")
# The move is a REVERSE - the truck faces north
# and moves south - and the checks below follow
# the body, not the motion: run on the same
# straight line the other way (north, facing
# north). On a straight line the trailer's
# corners and the articulation are identical
# either way, so the check verifies the reverse.
pts_lc = list(reversed(pts_l))
hd_lc = [90.0] * len(pts_lc)
(ok_ft_l, first_ft_l, foot_fail_l, gr_ft_l,
 ws_ft_l, wn_ft_l, curb_ft_l,
 first_curb_ft_l) = footprint_check(pts_lc, hd_lc)
print("  Line-up footprint (facing north):",
      "PASS" if ok_ft_l else "FAIL", "-",
      foot_fail_l if not ok_ft_l else "OK",
      "- grass", gr_ft_l, "curb", curb_ft_l)
(ok_lc, first_lc, worst_lc, wst_lc, fo45_lc, fa45_lc,
 fo50_lc, fa50_lc, ff_lc,
 gr_lc, curb_lc,
 first_curb_lc) = combo_check(pts_lc, hd_lc)
print("  Line-up trailer: worst articulation "
      f"{worst_lc:.1f} deg at step {wst_lc}, "
      f"first checked step {first_lc}, fail {ff_lc}, "
      f"grass corners {gr_lc}, curb {curb_lc}")
print("  (expect 0.0 deg - a straight line has no")
print("  turn in it, so the trailer never swings.")
print("  The old line-up read 34.9 deg because it")
print("  had a turn in it - and 23 grass corners,")
print("  because that turn swung the trailer's rear")
print("  over the grass north of the gate road. The")
print("  turn is gone now: the drawing's line-up is")
print("  straight south, and the grass problem goes")
print("  with it. The tractor's front at STOP sits")
print("  on the parking lot north of the lane - the")
print("  satellite shows pavement there, a model")
print("  guess, his to confirm.)")
(ok_b, msg_b) = check_route(BLOCKED, BACKUP_CELLS,
                            (63, 18), B7,
                            price_path(BACKUP_CELLS))
print("Back-up (63, 18) to B7:",
      len(BACKUP_CELLS) - 1, "steps, cost",
      price_path(BACKUP_CELLS),
      "- route check",
      "PASS" if ok_b else "FAIL", "-", msg_b)
print("  (The back-up is the reference point moving")
print("  south into the bay; the trailer's body inside")
print("  the bay is not checked - the bay is one cell")
print("  deep in this model, a known limit.)")
# --- CELL ---
def draw_compare():
    """Takes in: nothing.
    Does: draws the yard twice - the driver's preset
    in red (the benchmark), and the best RRT* final
    route in green (the shortest final, seed 44).
    Truck rectangle 6 x 2.6 at the start, facing east,
    arrow east, trailer outline 16.15 x 2.6 behind.
    The truck and trailer are re-drawn every 4th step
    along the route, so the turn is visible.
    Produces: the plots.
    """
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    pc = pc_parked()
    best_r = None
    best_len = None
    best_seed = None
    for seed, first_s, final_s, nodes_s, rew_s in \
            star_runs:
        if final_s is None:
            continue
        if best_len is None or final_s[1] < best_len:
            best_len = final_s[1]
            best_r = final_s[0]
            best_seed = seed
    best_heads = headings_of(best_r)
    (_, _, best_worst, _, _, _, _, _, _, _, _,
     _) = combo_check(best_r, best_heads)
    routes = [("Driver preset - square bend (158/"
               "1568) - combo worst 34.9",
               PRESET_PTS, "red"),
              (f"RRT* best final, seed {best_seed} "
               f"({best_len:.2f} m) - combo worst "
               f"{best_worst:.1f}",
               best_r, "green")]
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
        pts = route
        heads = headings_of(pts)
        t_pts, t_heads = trailer_follow(pts, heads)
        ax.plot([p[0] for p in pts], [p[1] for p in pts],
                color=colour, marker="o",
                label="route this planner found")
        for i in range(0, len(pts), 4):
            corners = rect_corners(pts[i][0], pts[i][1],
                                   heads[i])
            ax.add_patch(
                plt.Polygon(corners, closed=True,
                            facecolor=colour,
                            edgecolor="dimgrey",
                            alpha=0.35))
            if t_pts[i] is not None:
                t_corners = rect_corners(
                    t_pts[i][0], t_pts[i][1], t_heads[i],
                    TRAILER_LEN, TRAILER_WID)
                ax.add_patch(
                    plt.Polygon(t_corners, closed=True,
                                facecolor=colour,
                                edgecolor="dimgrey",
                                alpha=0.35))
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
        ax.set_title(title + " - combo"
                     "\ntan = pavement, green = "
                     "grass (no-drive), blue = PC")
        plt.show()
# --- CELL ---
draw_compare()
# --- CELL ---
# Explain-back - say it in your own words, after running:
# 1. RRT* is shorter than plain RRT on every seed,
#    first reach and final. What buys the saving -
#    the cheapest-parent choice, or the rewiring?
#    (Clue: count the rewires before first reach.
#    Then count what the final best gains over the
#    first reach, after ~2800 more iterations.)
# 2. Seed 11 PASSES turns, fold, footprint and combo
#    - worst articulation 49.99 degrees at step 36,
#    0.01 degrees inside the working 50. The other
#    four seeds fail. Is seed 11 a drivable route,
#    or a lucky draw? (Clue: one seed in five, by
#    0.01 degrees. The other four fail the turn and
#    fold checks; three of them fail the combo angle
#    too, by 3-33 degrees over the working 50.
#    What would a sixth seed say?)
# 3. The RRT* failures are NARROWER than plain RRT's:
#    turn jumps of 46-62 degrees instead of 73-87,
#    fold totals of 91-104 instead of 93-206. Why
#    does the cheapest parent narrow the failures
#    without clearing them? (Clue: a cheaper parent
#    cuts a corner, so the heading changes less at
#    each step - but nothing in RRT* limits the
#    heading change itself. The turn check is a
#    constraint the planner never sees.)
# 4. Seed 55 fails the footprint on BOTH planners:
#    the tractor's corner clips PC's cell (66, 32).
#    The trailer never touches grass on any seed.
#    What does that say about where the risk sits -
#    the tractor's corners, or the trailer's?
#    (Clue: the tractor is the point the planner
#    moves. The trailer follows, 9.575 m behind,
#    and cuts the corner the tractor just took.
#    On the lane run the tractor never turns, so
#    the trailer never swings - and the footprint
#    passes. On the wandering routes the tractor
#    turns, and the trailer pays for it.)
# 5. RRT* converges toward the lane run (55-59 m),
#    not toward the preset (156.82 m). The preset
#    is 1038 more than the lane run at every price,
#    and RRT* never goes near the bays. What does
#    that say about what RRT* minimises - and what
#    the goal cell does not say? (Clue: the goal
#    is a cell, not a job. The cheapest trip to a
#    cell is the straight line down the lane. The
#    preset is a manoeuvre: out to the bays, swing,
#    straighten, back in. No planner in this file
#    knows the manoeuvre exists.)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
#
# One change to try himself, prediction first: in
# the rrt_star_plan call, set radius to 5.0. Predict
# whether the final lengths fall, rise, or stay -
# then run it. The answer is withheld - run it and
# see. (A wider radius lets a new node join a
# cheaper parent further away - but the edge it
# joins on is longer, and the heading jumps grow.)
print("Done. This draft closes when you can explain, in")
print("your own words: what the cheapest parent buys,")
print("what the rewiring buys, why one seed passes by")
print("0.01 degrees, and what is still a guess - the")
print("arc cells, PC's spot, and the 50-degree limit")
print("(old 45 visible).")
