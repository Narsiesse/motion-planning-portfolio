# Cost on the turn - Yard A (FROBI)
# The sprint's cost work (Days 19-23) applied
# to the real yard: change the price of the grass,
# predict, run, measure. The question is the flip
# point - at what grass price does the planner's
# route change, and what does it change to?
#
# The root, first: cost is distance PLUS what the
# ground charges. The planner picks the cheapest
# route, not the shortest. Change the price and the
# cheapest route can change. That is Days 19-23.
# Here the map is the turn's map - the whole yard,
# 226 x 83 m, 1-m cells - and the grass is the
# north band and the south strip. The turn itself
# runs on pavement. So the question is sharper:
# does the grass price move the route ON THE TURN?
#
# PRICE EXPERIMENT ONLY. In the real yard grass is
# a hard line - no-drive, the driver's rule. Here
# grass is priced, so the planner CAN step on it,
# at a cost. That is the point of the experiment:
# to find the flip. It is NOT the FROBI rule. Do
# not read it as permission to drive on grass.
#
# THE TURN ONLY. Enter + turn. No back-up, no other
# yard, no new scenario beyond the turn and its
# grass edge. The goal in the grass (63, 50) is a
# TEST point, put there to find the flip - not a
# real stop. No truck drives to the grass.
#
# Credit: the cost method from Days 19-23 (Lague
# Episode 6, weights); the map and the preset from
# the planner comparison. Only the price runs are
# new here.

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
GRASS_GOAL = (63, 50)  # test point, in the grass
NEAR_GOAL = (20, 50)   # test point, close, in grass
ARC_R = 6.0        # the preset's corner arcs
BOT_R = 10.0       # the bottom arc radius, m -
                   # the bottom fix, Nov 13: R 10
                   # peaks at 29.7 deg, under both
                   # limits, 0 grass, 0 curb
NORTH_R = 10.0     # the north turn's radius, m -
                   # the corner that turns the truck
                   # from west to north into STOP;
                   # swept Nov 13, R 10 baked in:
                   # the north corner peaks at
                   # 29.2 deg, under both limits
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
PRESET_COST = 1668  # the preset, 10 per metre, from
# the comparison: 166.82 m, 0 grass. It is a smooth
# route (straights and arcs), not a cell route, so
# it is priced by the metre, not cell by cell.
# --- CELL ---


def paved_cells():
    """Takes in: nothing.
    Does: lists the pavement - the enter lane in,
    the bend shoulder, the open swing block, the
    apron, and the open space at the west end, up
    to the gate road, and the parking lot north
    of the gate road at STOP (x 60-67, y 38-39) -
    the lot the satellite shows, a MODEL GUESS, he
    checks it: the truck faces north at STOP, so
    its front sits 1.5 m north of the lane. What
    is not listed here is grass, no-drive. North
    of the lane, y 42-81, is grass. The fence is
    a boundary, not pavement - see fence_cells.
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
    near B7 - two to the west of B7, two to the
    east. B7 itself is open.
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
    Does: builds the no-drive set - everything that
    is not pavement, plus the building, the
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
# hard obstacle - the pavement/grass edge. A wall,
# a trailer or PC is a hard obstacle, not grass.
# Grass is the north band (y 42-81) and the south
# strip (y 0-1, x 1-31): 9,230 cells.
GRASS = (BLOCKED - building_cells()
         - trailer_cells() - pc_parked()
         - fence_cells())


def get_distance(a, b):
    """Takes in: two cells. Does: counts the price
    between them using as many diagonal steps as it
    can (14 each), then straight steps for what is
    left (10 each).
    Produces: that price. 3 across, 1 up = 34.
    From Lague's Episode 6."""
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    if dx > dy:
        return 14 * dy + 10 * (dx - dy)
    return 14 * dx + 10 * (dy - dx)


def build_penalty(grass_price):
    """Takes in: the price of one grass cell.
    Does: builds a price list for the whole yard -
    grass cells cost the grass price, every other
    cell costs 0 extra. Walls, trailers and PC
    stay blocked - they are not priced, they are
    hard obstacles, and the planner never enters
    them at any price.
    Produces: penalty[y][x], the extra cost of
    stepping onto that cell."""
    penalty = []
    for y in range(YARD_HEIGHT):
        row = []
        for x in range(YARD_WIDTH):
            if (x, y) in GRASS:
                row.append(grass_price)
            else:
                row.append(0)
        penalty.append(row)
    return penalty


print("GetDistance check: 3 across, 1 up =",
      get_distance((0, 0), (3, 1)), "(expect 34)")
print("GetDistance check: 2 across, 2 up =",
      get_distance((0, 0), (2, 2)), "(expect 28)")
print("Setup done. Yard is 226 x 83 m, 1-m cells, the")
print("whole yard - no quadrant limit. Start T (gate)")
print("(10, 35), STOP (63, 35) on the gate road, B7")
print("(63, 1). Grass cells:", len(GRASS), "- the north")
print("band y 42-81 and the south strip y 0-1.")
print("Grass is PRICED here, not blocked - a price")
print("experiment only, not the FROBI rule.")
# --- CELL ---


# The planner - the same A* as Days 4-7 and 19-23,
# with the ground price added. Eight moves: straight
# 10, diagonal 14. The step cost is GetDistance
# plus the ground price of the cell you step onto.
# The guess (h) is still GetDistance only -
# distance, no ground price. It never counts MORE
# than the real cost left, because ground prices
# are never negative. So A* still finds the
# cheapest route, not just a cheap one. Grass cells
# are enterable here, at the grass price. Walls,
# trailers and PC are blocked at any price.
def astar_cost(penalty, start, goal):
    """Takes in: the price list, a start, a goal.
    Does: searches the waiting list lowest-total-
    guess first until it checks the goal.
    Produces: (path, total cost), or (None, None)
    if no path exists."""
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
            if not (0 <= nxt[0] < YARD_WIDTH):
                continue
            if not (0 <= nxt[1] < YARD_HEIGHT):
                continue
            if nxt in BLOCKED and nxt not in GRASS:
                continue
            step = get_distance(current, nxt)
            new_g = g_score[current] + step
            new_g += penalty[nxt[1]][nxt[0]]
            if nxt not in g_score or new_g < g_score[nxt]:
                g_score[nxt] = new_g
                came_from[nxt] = current
                counter += 1
                f = new_g + get_distance(nxt, goal)
                heapq.heappush(open_list, (f, counter, nxt))
    return None, None  # Waiting list ran out: no path


def price_path(path, penalty):
    """Takes in: a path and a price list.
    Does: adds up the price of every step -
    GetDistance plus the ground price of the cell
    stepped onto.
    Produces: the total cost. The start cell's own
    ground is never charged - you are already
    standing on it."""
    total = 0
    for i in range(1, len(path)):
        step = get_distance(path[i - 1], path[i])
        total += step + penalty[path[i][1]][path[i][0]]
    return total


def grass_on(path):
    """Takes in: a path.
    Does: counts how many cells stepped onto are
    grass cells.
    Produces: that count."""
    return sum(1 for c in path[1:] if c in GRASS)


print("Planner ready. Eight moves, straight 10,")
print("diagonal 14, plus the ground price. Grass is")
print("priced, not blocked. Walls, trailers and PC")
print("stay blocked at any price.")
# --- CELL ---


# The driver's preset - the turn itself, from the
# planner comparison. East along the enter lane, an
# arc south at the bend (his square - a 45-degree
# arc, a 5-m straight, a 45-degree arc), south down
# the east road, an arc west at the bottom (R 10 m),
# west along the apron, a corner north (R 10 m),
# north up STOP's column to STOP (63, 35), heading
# NORTH. The preset follows the drawing now: the
# old end (a semi-circle and east along the gate
# road) is gone, and the truck is never on the gate
# road east of STOP. Facing at STOP is north - the
# truck reverses south from there. 168 steps,
# 166.82 m, cost 1668 at 10 per metre, 0 grass. It
# is drawn here so the lane run can sit next to it.
def arc_points(cx, cy, r, a0, a1, step=1.0):
    """Takes in: centre, radius, start/end angles
    (degrees, 0 = east, 90 = north), step length.
    Does: walks the arc from a0 to a1, one point
    per step - the heading changes by the turn over
    the step count, not in one jump.
    Produces: the points AFTER the start, up to and
    including the end."""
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
    far east the first turn starts (10 m baked
    in - the best-margin combo, Nov 13; see
    best-margin-combo), the bottom arc radius
    (10 m baked in - the bottom fix, Nov 13;
    the sweep varies it, STEP 0 uses 6 m), and
    the north turn radius (10 m baked in -
    the turn into STOP, swept Nov 13).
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


PRESET_PTS = preset_points()
print("Preset: the driver's turn,",
      len(PRESET_PTS) - 1, "steps, cost",
      PRESET_COST, "(10 per metre), 0 grass.")
# --- CELL ---


# Experiment 1 - the turn's own run, START to STOP,
# at five grass prices. Predict first: does the
# route change when grass gets expensive? The lane
# run is 53 steps straight east, cost 530 - and
# 530 is the GetDistance floor, the cheapest any
# route can be. So the question is whether any
# price can beat a route that is already the
# cheapest possible AND touches no grass.
def run_price(goal, price):
    """Takes in: a goal cell and a grass price.
    Does: builds that price list and runs the
    planner from START to the goal.
    Produces: (path, cost, grass cells on the
    path)."""
    penalty = build_penalty(price)
    path, cost = astar_cost(penalty, START, goal)
    if path is None:
        return None, None, None
    return path, cost, grass_on(path)


print("Experiment 1 - START to STOP, the lane run:")
for price in (0, 5, 10, 30, 100):
    path_e1, cost_e1, grass_e1 = run_price(STOP, price)
    print(f"  grass {price:3d}: {len(path_e1) - 1} steps, "
          f"cost {cost_e1}, grass cells {grass_e1}")
print("  (expect the SAME at every price: 53 steps,")
print("  cost 530, 0 grass. The lane run is the")
print("  GetDistance floor - no price can beat it,")
print("  and it never touches grass, so no price")
print("  can move it. There is NO flip here.)")
# --- CELL ---


# Experiment 2 - the driver's turn, re-priced. The
# preset is 168 steps, 166.82 m, cost 1668 at 10
# per metre, 0 grass. It never steps on grass, so
# the grass price cannot move its cost - at grass
# 0, 10 or 30 it is still 1668. The lane run is
# 530. The gap is the price of the manoeuvre.
# Predict first: is there ANY grass price that
# makes the preset the cheapest route?
print("Experiment 2 - the preset, re-priced:")
for price in (0, 10, 30):
    print(f"  grass {price:3d}: preset cost "
          f"{PRESET_COST}, 0 grass")
print("  The lane run is 530. The gap is",
      PRESET_COST - 530, "- at every price.")
print("  (expect NO flip: no grass price makes the")
print("  preset cheapest. The turn is not a cost")
print("  answer - it is a manoeuvre answer. The goal")
print("  cell does not say what the job is: face")
print("  north at STOP, reverse south, line up for")
print("  B7. Cost alone cannot find the turn.)")
# --- CELL ---


# Experiment 3 - the goal IN the grass, (63, 50).
# A test point, not a real stop - put there to find
# the flip. The two routes have the SAME distance
# cost (590): the diagonal straight through the
# grass, and the route that hugs the pavement and
# cuts in late. Only the grass count differs: 47
# cells against 13. Predict first: at what grass
# price does the planner switch - and which way?
print("Experiment 3 - goal in the grass, (63, 50):")
for price in (0, 1, 5, 10, 30):
    path_e3, cost_e3, grass_e3 = run_price(GRASS_GOAL,
                                           price)
    print(f"  grass {price:3d}: {len(path_e3) - 1} steps, "
          f"cost {cost_e3}, grass cells {grass_e3}")
print("  (expect the FLIP at grass 1: at grass 0 the")
print("  planner cuts straight through, 47 grass")
print("  cells, cost 590. At grass 1 it hugs the")
print("  pavement and cuts in late, 13 grass cells,")
print("  cost 603. Same distance, 590 - only the")
print("  grass count differs. So the FIRST unit of")
print("  grass price decides. In Days 19-23 the flip")
print("  took a range, 10 to 30, because the routes")
print("  differed in distance too. Here it takes 1.)")
print("  (A second change at grass 28: the planner")
print("  stays on the lane longer and steps through")
print("  the parking lot patch north of the gate road")
print("  (x 60-67, y 38-39) - 62 steps, cost 974 at")
print("  grass 30, 11 grass cells. Nine extra steps")
print("  of distance (644 against 590) to save 2")
print("  grass cells: worth it only once grass costs")
print("  28 a cell. The patch is the reason - without")
print("  it the route would stay 53 steps, 13 grass.)")
# --- CELL ---


# Experiment 4 - the close grass goal, (20, 50).
# The contrast: a goal so close that the grass is
# unavoidable. The route must go north 15 cells,
# and 9 of them are grass, whatever it does.
# Predict first: does the price change this route?
print("Experiment 4 - close grass goal, (20, 50):")
for price in (0, 10, 100):
    path_e4, cost_e4, grass_e4 = run_price(NEAR_GOAL,
                                           price)
    print(f"  grass {price:3d}: {len(path_e4) - 1} steps, "
          f"cost {cost_e4}, grass cells {grass_e4}")
print("  (expect NO flip: 15 steps, 9 grass cells, at")
print("  every price. The grass is unavoidable - the")
print("  goal sits 9 cells into it. The price only")
print("  raises the total, it cannot change the")
print("  route. Three cases, three answers: the lane")
print("  run never flips, the grass goal flips at 1,")
print("  the close goal never flips.)")
# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust the planner. For a route and a reported
# total it checks:
# 1. the route exists, starts at the start and ends
#    at the goal;
# 2. every step is one legal move - straight or
#    diagonal, one cell, inside the yard, never
#    onto a wall, a trailer or PC (grass is allowed
#    here - it is priced, not blocked);
# 3. every step's price is GetDistance plus the
#    ground price, and the total adds up;
# 4. the reported grass count is the real one.
def check_cost_route(penalty, path, start, goal,
                     reported, reported_grass):
    """Takes in: the price list, a route, a start, a
    goal, a reported total and a reported grass
    count. Does: checks the route starts/ends
    right, every step is one legal move, every
    step's price is GetDistance plus the ground
    price, the total adds up, and the grass count
    is right.
    Produces: (True, 'OK') or (False, reason)."""
    if not path:
        return False, "no route to check"
    if path[0] != start:
        return False, f"starts at {path[0]}, not {start}"
    if path[-1] != goal:
        return False, f"ends at {path[-1]}, not {goal}"
    total = 0
    grass = 0
    for i in range(1, len(path)):
        px, py = path[i - 1]
        x, y = path[i]
        if not (0 <= x < YARD_WIDTH and
                0 <= y < YARD_HEIGHT):
            return False, f"step {i} {path[i]} is outside"
        if (x, y) in BLOCKED and (x, y) not in GRASS:
            return False, f"step {i} {path[i]} is blocked"
        dx, dy = x - px, y - py
        if dx == 0 and dy == 0:
            return False, f"step {i} stays in place"
        if abs(dx) > 1 or abs(dy) > 1:
            return False, (
                f"step {i} jumps from {path[i-1]} to "
                f"{path[i]} - not one cell"
            )
        step = get_distance(path[i - 1], path[i])
        total += step + penalty[y][x]
        if (x, y) in GRASS:
            grass += 1
    if total != reported:
        return False, (
            f"reported total {reported}, measured total "
            f"{total}"
        )
    if grass != reported_grass:
        return False, (
            f"reported grass {reported_grass}, measured "
            f"grass {grass}"
        )
    return True, (
        f"OK - {len(path) - 1} steps, total {total}, "
        f"grass {grass}"
    )


def check_flip(goal, claimed):
    """Takes in: a goal cell and a claimed flip
    price. Does: runs the planner at the claimed
    price and the price below it, and counts the
    grass on each route. The flip is real only if
    the two routes step on different amounts of
    grass.
    Produces: (True, 'OK') if the flip is at the
    claimed price, or (False, reason)."""
    if claimed < 1:
        return False, "a flip needs a price above 0"
    _, _, grass_hi = run_price(goal, claimed)
    _, _, grass_lo = run_price(goal, claimed - 1)
    if grass_hi != grass_lo:
        return True, (
            f"OK - flip at grass {claimed}: grass "
            f"{grass_lo} cells below, {grass_hi} above"
        )
    return False, (
        f"no flip at grass {claimed}: grass "
        f"{grass_lo} cells below, {grass_hi} above - "
        f"the route already flipped lower"
    )


def compare_costs(penalty, path_x, path_y, name_x,
                  name_y):
    """Takes in: a price list and two routes.
    Does: prices both routes under the same prices
    and says which one is cheaper.
    Produces: (True, 'OK') if path_y is the cheaper
    one, or (False, reason)."""
    cost_x = price_path(path_x, penalty)
    cost_y = price_path(path_y, penalty)
    if cost_y < cost_x:
        return True, (
            f"OK - {name_y} ({cost_y}) is cheaper than "
            f"{name_x} ({cost_x}) by {cost_x - cost_y}"
        )
    return False, (
        f"{name_y} ({cost_y}) is NOT cheaper than "
        f"{name_x} ({cost_x})"
    )


# Run the checker on the three routes that matter.
pen_0 = build_penalty(0)
pen_10 = build_penalty(10)
lane_10, _, _ = run_price(STOP, 10)
diag_0, _, _ = run_price(GRASS_GOAL, 0)
hug_10, _, _ = run_price(GRASS_GOAL, 10)
ok, msg = check_cost_route(pen_10, lane_10, START, STOP,
                           530, 0)
print(f"Lane run, grass 10: cost check "
      f"{'PASS' if ok else 'FAIL'} - {msg}")
ok_d, msg_d = check_cost_route(pen_0, diag_0, START,
                               GRASS_GOAL, 590, 47)
print(f"Diagonal, grass 0: cost check "
      f"{'PASS' if ok_d else 'FAIL'} - {msg_d}")
ok_h, msg_h = check_cost_route(pen_10, hug_10, START,
                               GRASS_GOAL, 720, 13)
print(f"Hugging route, grass 10: cost check "
      f"{'PASS' if ok_h else 'FAIL'} - {msg_h}")
# Is the hugging route really the cheaper one at
# grass 10 - the route the planner picked?
ok_c, msg_c = compare_costs(pen_10, diag_0, hug_10,
                            "the diagonal",
                            "the hugging route")
print(f"Cheaper route, grass 10: "
      f"{'PASS' if ok_c else 'FAIL'} - {msg_c}")
# Is the flip really at grass 1?
ok_f1, msg_f1 = check_flip(GRASS_GOAL, 1)
print(f"Flip at grass 1: {'PASS' if ok_f1 else 'FAIL'}"
      f" - {msg_f1}")

# The checker must also CATCH bad reports. Three
# fakes:
# 1. A doctored total - the lane run reported as
#    590, the grass goal's total, as if it went
#    through the grass.
ok_f, msg_f = check_cost_route(pen_10, lane_10, START,
                               STOP, 590, 0)
print(f"Doctored total: cost check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the lane run's real total is")
print("  530, not 590. The 590 belongs to the grass")
print("  goal's diagonal.)")
# 2. A claimed flip point that is not the real one -
#    the flip claimed at grass 10.
ok_f2, msg_f2 = check_flip(GRASS_GOAL, 10)
print(f"Claimed flip at grass 10: "
      f"{'PASS' if ok_f2 else 'FAIL'} - {msg_f2}")
print("  (expect FAIL - the route already flipped at")
print("  grass 1. Claiming 10 hides the real flip.)")
# 3. A route that jumps - two cells east in one step.
fake_jump = [START, (12, 35), STOP]
ok_j, msg_j = check_cost_route(pen_10, fake_jump, START,
                               STOP, 0, 0)
print(f"Jumping route: cost check "
      f"{'PASS' if ok_j else 'FAIL'} - {msg_j}")
print("  (expect FAIL - the step from (10, 35) to")
print("  (12, 35) is two cells, not one.)")
# --- CELL ---


# Draw the yard - grass green, pavement tan, the
# building grey, trailers black, PC blue. The truck
# is a rectangle at the start, 4 long x 2 wide,
# facing east, arrow pointing east - the way in.
# Two pictures: the lane run against the preset,
# and the flip - the diagonal against the hugging
# route to the grass goal.
def draw_yard(routes, title):
    """Takes in: a list of (points, style, label)
    routes and a title. Does: draws the yard -
    green grass background, tan pavement blocks,
    grey building, black trailers, blue PC, START
    green, STOP gold, the grass goal red, and the
    routes as lines.
    Produces: the plot."""
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.add_patch(
        plt.Rectangle((0, 0), YARD_WIDTH, YARD_HEIGHT,
                      facecolor="lightgreen")
    )
    for (x, y, w, h) in [
            (0, 34, 226, 4),      # enter lane
            (79, 38, 147, 4),     # bend shoulder
            (60, 38, 8, 2),       # parking lot at STOP
            (1, 18, 225, 16),     # swing block
            (1, 2, 225, 19),      # apron
            (1, 2, 32, 40)]:      # west block
        ax.add_patch(
            plt.Rectangle((x, y), w, h, facecolor="tan")
        )
    ax.add_patch(
        plt.Rectangle((32, 0), 194, 2, facecolor="dimgrey")
    )
    for c in (55, 59, 67, 71):
        ax.add_patch(
            plt.Rectangle((c - 1, 0), 3, 2,
                          facecolor="black")
        )
    ax.add_patch(
        plt.Rectangle((66, 30), 22, 3, facecolor="royalblue")
    )
    ax.add_patch(
        plt.Rectangle((START[0], START[1]), 1, 1,
                      facecolor="green")
    )
    ax.add_patch(
        plt.Rectangle((STOP[0], STOP[1]), 1, 1,
                      facecolor="gold")
    )
    ax.add_patch(
        plt.Rectangle((GRASS_GOAL[0], GRASS_GOAL[1]), 1, 1,
                      facecolor="red")
    )
    for pts, style, label in routes:
        px = [p[0] + 0.5 for p in pts]
        py = [p[1] + 0.5 for p in pts]
        ax.plot(px, py, style, label=label)
    ax.add_patch(
        plt.Rectangle((8.5, 34.5), 4, 2, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.6)
    )
    ax.annotate("", xy=(13.5, 35.5), xytext=(12.5, 35.5),
                arrowprops=dict(arrowstyle="->", color="navy",
                                lw=2))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xticks(range(0, YARD_WIDTH + 1, 20))
    ax.set_yticks(range(0, YARD_HEIGHT + 1, 10))
    ax.grid(True)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title(title)
    plt.show()


def cells_of(pts):
    """Takes in: continuous points.
    Does: maps each point to its cell and drops
    repeats, so a smooth route becomes a cell list
    for drawing.
    Produces: the list of cells."""
    cells = []
    for (x, y) in pts:
        cell = (int(math.floor(x)), int(math.floor(y)))
        if not cells or cells[-1] != cell:
            cells.append(cell)
    return cells


draw_yard([(lane_10, "b-o", "lane run, 53 steps, 530"),
           (cells_of(PRESET_PTS), "m-o",
            "preset, the turn, 168 steps, 1668")],
          "The lane run against the turn\n"
          "tan = pavement, green = grass (priced here),\n"
          "grey = building, black = trailers, blue = PC")
draw_yard([(diag_0, "r-o",
            "grass 0: diagonal, 47 grass cells"),
           (hug_10, "g-o",
            "grass 10: hugs the pavement, 13 grass")],
          "The flip - goal in the grass (63, 50)\n"
          "red = the grass goal, a test point, not a stop")
# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. The lane run never flips. Why - what two facts
#    about it make any grass price powerless?
#    (Clue: how many steps is it, and how much grass
#    does it step on? What is the cheapest any route
#    can be?)
# 2. The preset costs 1668 and the lane run costs
#    530. No grass price closes that gap. What does
#    that say about the turn - is it a cost answer?
#    (Clue: what does the turn do that the lane run
#    does not - which way does the truck face at the
#    end, and what is behind it?)
# 3. The flip is at grass 1. Why so early - what is
#    the SAME about the two routes to (63, 50), and
#    what is the ONLY thing that differs?
#    (Clue: count the distance of each route, then
#    count the grass cells. Which number moves the
#    choice?)
# 4. The close goal (20, 50) never flips either.
#    Why is that a different reason from the lane
#    run's? (Clue: the lane run avoids the grass.
#    What does the close goal's route have to do?)
# Then change one thing yourself and predict before
# you run it: move the grass goal to (100, 60) and
# set the grass price to 10. Does the planner hug
# the pavement or cut straight through - and how
# many grass cells does it step on? Answers are
# WITHHELD. Study first, like a Lague episode.
# Predict before you run. Explain after.
print("Done. Cost on the turn closes when you can")
print("explain, in your own words: where the price")
print("moves the route, where it cannot, and why the")
print("turn itself is not a cost answer.")
