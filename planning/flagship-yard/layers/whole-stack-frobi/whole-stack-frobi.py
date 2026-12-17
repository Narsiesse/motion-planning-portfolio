# The whole stack - Yard A (FROBI)
# The layers stacked on the turn, in one
# notebook. The planner, the checker, the cost,
# the follower, and the behaviour tree - each one
# measured on the same turn, the driver's preset.
# The separate Colabs stay separate. This one
# puts them together, so he can see the whole
# stack in one place.
#
# THE STACK, in plain words:
# - SEE: what is around the truck. NOT in this
#   notebook yet. That is perception - cameras,
#   the MIT Lecture 3 CNNs - a future layer.
# - KNOW WHERE YOU ARE: where the truck is on
#   the map. NOT in this notebook yet. That is
#   localisation - GPS, the map, sensor fusion -
#   a future layer.
# - DECIDE: the planner finds the route (the
#   turn, 168 steps), and the behaviour tree
#   decides wait, go, or hold on top of it.
# - DO: the follower drives the plan, and the
#   tracking error says how far it drifted. The
#   back-up finishes the job, straight into B7.
# - The CHECKER is the second pair of eyes over
#   all of it. The COST is how the route is
#   priced. They sit beside the stack, checking
#   every layer, not inside it.
# The turn is the driver's preset: enter + turn,
# and now the back-up into B7 - the job, finished.
# The line-up is the drive from STOP straight
# south to the line-up point (63, 18), 17 steps,
# 170 - then the back-up straight south into B7.
# Together that is the drawing's dotted line,
# STOP to B7, straight south. No grass problem:
# the line-up stays on the pavement, 0 grass.
#
# ONE HONEST NOTE, stated up front: the behaviour
# layer in this notebook runs on the draft yard -
# the 20 x 12 grid from the behaviour Colab, the
# same yard in a rough model. The planner, the
# checker, the cost, and the follower run on the
# whole-yard 1-m map. Both are the enter + turn.
# The tree's wait rules were built on the draft
# map, so the tree stays on the draft map here,
# and its numbers are the behaviour Colab's
# numbers exactly. The stack does not pretend
# the two maps are one map.
#
# Credit: the planner, checker, cost, follower
# and tree are reused from their own Colabs -
# Days 4-7 and 19-23, the planner comparison,
# and the behaviour, tracking, cost and checker
# layers. Only the stacking is new here.
# --- CELL ---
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
BOT_R = 10.0         # the bottom arc, wider now
NORTH_R = 10.0       # the north turn, a 90 deg
                     # arc: west leg to north leg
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
GRASS_GOAL = (63, 50)  # test point, in the grass
NEAR_GOAL = (20, 50)   # test point, close, in grass
SPEED = 1.0        # m per step, constant
STEER_LIMIT = 0.3  # radians per step (about 17 deg)
PUSH = 0.2         # m north per step (slope stand-in)
MAX_STEPS = 400    # the turn is 177 m long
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
    for x in range(1, 226):         # swing block, open
        for y in range(18, 34):
            paved.add((x, y))
    for x in range(1, 226):         # apron, 19 deep
        for y in range(2, 21):
            paved.add((x, y))
    for x in range(1, 33):          # west block, open
        for y in range(2, 42):      # space to the gate
            paved.add((x, y))       # road - the north
    for x in range(60, 68):         # parking lot, the
        for y in range(38, 40):     # paved lot north of
            paved.add((x, y))       # the gate road, by
    # STOP. A MODEL GUESS from the satellite, his to
    # confirm - if he says it is grass, it comes out.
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


print("GetDistance check: 3 across, 1 up =",
      get_distance((0, 0), (3, 1)), "(expect 34)")
print("GetDistance check: 2 across, 2 up =",
      get_distance((0, 0), (2, 2)), "(expect 28)")
print("Setup done. Yard is 226 x 83 m, 1-m cells, the")
print("whole yard - no quadrant limit. Start T (gate)")
print("(10, 35), STOP (63, 35) on the gate road, B7")
print("(63, 1). Grass is no-drive here - pavement")
print("only, by design.")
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
         arc_points(63.5 + NORTH_R, 14.5 + NORTH_R,
                    NORTH_R, 270.0, 180.0)),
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
PLAN_COST = int(round(10 * PLAN_LEN))
print(f"Plan: {len(PLAN) - 1} steps, "
      f"length {PLAN_LEN:.2f} m, cost {PLAN_COST}")
print("  (expect 168 steps, 166.82 m, cost 1668 -")
print("  the driver's preset, from the comparison.)")
for name, first, last in PARTS:
    print(f"  {name}: plan steps {first} to {last}")
# --- CELL ---


# LAYER 1 - DECIDE: the planner. A* on the grid,
# the reference, and Hybrid A*, the drivable one.
# A* is Days 4-7 and 19-23. Eight moves: straight
# 10, diagonal 14. The guess (h) is GetDistance
# only. Blocked cells are never entered. If the
# waiting list runs out, there is no path - and
# that is an answer. Hybrid A* adds the heading:
# the state is (cell, heading, since), a turn is
# a 45-degree arc while moving one cell (cost 14),
# and the radius rule needs at least 10 straights
# between arcs. One planner function serves both
# yards - the width and height are passed in, so
# the draft yard below uses the same A*.
def astar_grid(blocked, start, goal, width, height):
    """Takes in: the blocked cells, a start, a goal,
    and the yard size.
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


DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1),
        (-1, 0), (-1, -1), (0, -1), (1, -1)]
DIR_NAMES = ["E", "NE", "N", "NW",
             "W", "SW", "S", "SE"]


def hybrid_astar(blocked, start, goal, width, height,
                 start_h=0):
    """Takes in: the blocked cells, a start, a goal,
    the yard size, and a start heading (0 = east).
    Does: A* over (cell, heading, since) states,
    straight 10, 45-degree arc 14, at least
    MIN_STRAIGHT straights between arcs.
    Produces: (cells, headings, total cost), or
    (None, None, None) if no path exists."""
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
            if not (0 <= nxt[0] < width):
                continue
            if not (0 <= nxt[1] < height):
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


print("=== A* on the grid ===")
path_a, cost_a = astar_grid(BLOCKED, START, STOP,
                            YARD_WIDTH, YARD_HEIGHT)
print("  Steps:", len(path_a) - 1, "Cost:", cost_a)
print("  Route:", path_a)
print("=== Hybrid A* ===")
cells_h, heads_h, cost_h = hybrid_astar(
    BLOCKED, START, STOP, YARD_WIDTH, YARD_HEIGHT)
print("  Steps:", len(cells_h) - 1, "Cost:", cost_h)
print("  Route:", cells_h)
print("  Final heading:", DIR_NAMES[heads_h[-1]])
print("  Matches A* cells:",
      cells_h == path_a)
print("  (expect 53 steps, 530, both - the lane run.")
print("  The turn is the preset, not what a planner")
print("  finds: the goal cell does not say what the")
print("  job is.)")
# --- CELL ---


def draw_turn(points, headings, title):
    """Takes in: the turn's points and headings, and
    a title. Does: draws the yard - pavement tan,
    grass green (no-drive), building dark grey,
    trailers black, PC blue, START green, STOP
    gold, B7 red, the preset in red, and the truck
    as an orange rectangle at the start, 6 long x
    2.6 wide, facing east, arrow pointing east,
    with the trailer outline behind it every 12th
    step.
    Produces: the plot."""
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
    ax.plot([p[0] for p in points],
            [p[1] for p in points],
            color="red", marker="o",
            label="driver preset")
    t_pts, t_heads = trailer_follow(points, headings)
    for i in range(0, len(points), 12):
        corners = rect_corners(points[i][0],
                               points[i][1],
                               headings[i])
        ax.add_patch(
            plt.Polygon(corners, closed=True,
                        facecolor="orange",
                        edgecolor="dimgrey",
                        alpha=0.35))
        if t_pts[i] is not None:
            t_corners = rect_corners(
                t_pts[i][0], t_pts[i][1], t_heads[i],
                TRAILER_LEN, TRAILER_WID)
            ax.add_patch(
                plt.Polygon(t_corners, closed=True,
                            facecolor="red",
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
    ax.set_title(title + "\ntan = pavement, green = "
                 "grass (no-drive), blue = PC")
    plt.show()


heads_p = headings_of(PLAN)
# The picture comes after the checker cell below,
# once the trailer model it draws is defined.
# --- CELL ---


# LAYER 2 - THE CHECKER: a second pair of eyes.
# It does NOT trust any planner, any preset, or
# any report. It re-adds everything itself, step
# by step, and says PASS or FAIL with the reason
# named. The trailer is a judge, not a planner:
# it follows the route a fixed lag behind the
# tractor, and the articulation is the angle
# between the two. The working limit is 50 - a
# line to judge against, not a wall. The old 45
# is kept visible.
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
    90 sits between them, a modelling choice.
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
# --- CELL ---


# THE TRAILER MODEL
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
# kinder than the real truck at a sharp corner -
# which is why the turn is built as arcs, not hops.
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
# --- CELL ---


def check_route_grid(blocked, path, start, goal,
                     reported, width, height):
    """Takes in: the blocked cells, a route, a start,
    a goal, a reported total cost, and the yard size.
    Does: checks the route starts/ends right, every
    step is one legal move on pavement, and the
    total adds up. One checker serves both yards -
    the width and height are passed in, like the
    planner.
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
        if not (0 <= x < width and 0 <= y < height):
            return False, f"step {i} {path[i]} is outside"
        if (x, y) in blocked:
            return False, f"step {i} {path[i]} is blocked"
        dx, dy = x - px, y - py
        if dx == 0 and dy == 0:
            return False, f"step {i} stays in place"
        if abs(dx) > 1 or abs(dy) > 1:
            return False, (
                f"step {i} jumps from {path[i-1]} to "
                f"{path[i]} - not one cell"
            )
        total += get_distance(path[i - 1], path[i])
    if total != reported:
        return False, (
            f"reported total {reported}, measured total "
            f"{total}"
        )
    return True, f"OK - {len(path) - 1} steps, total {total}"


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


def heading_indices(path_cells):
    """Takes in: a list of cells.
    Does: works out the heading of each step as an
    index, 0 to 7 (E, NE, N, NW, W, SW, S, SE), the
    form the Hybrid checker reads.
    Produces: a list of indices, one per cell."""
    dirs = [(1, 0), (1, 1), (0, 1), (-1, 1),
            (-1, 0), (-1, -1), (0, -1), (1, -1)]
    heads = []
    for i in range(len(path_cells) - 1):
        dx = path_cells[i + 1][0] - path_cells[i][0]
        dy = path_cells[i + 1][1] - path_cells[i][1]
        heads.append(dirs.index((dx, dy)))
    if heads:
        heads.append(heads[-1])
    return heads


def check_hybrid(blocked, cells, headings, reported,
                 min_straight=MIN_STRAIGHT):
    """Takes in: the blocked cells, Hybrid A* cells,
    its headings (0-7), and the reported cost.
    Does: checks the route starts/ends right, every
    step is one legal move on pavement, no heading
    jumps more than 45 degrees, at least
    min_straight straights between arcs (the radius
    rule), and the total re-added with the Hybrid
    cost - straight 10, arc 14 - matches.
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
        if (x, y) in blocked:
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


def measure_turn(points, headings):
    """Takes in: the turn's points and headings.
    Does: measures the turn - its length and cost,
    its worst articulation and where, its first
    step over the old 45 and the working 50, its
    trailer grass corners and curb contacts, and
    its tractor grass and curb.
    Produces: a dict of the measured numbers."""
    length = plan_length(points)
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


print("Checker ready: it does not trust any planner,")
print("any preset, or any report. It re-adds it all.")
# --- CELL ---


# THE TURN CHECK - the preset, through every check.
# Predict first: the preset is the driver's own turn.
# Does the checker pass it - and what is the peak
# articulation, and where does it happen?
ok_p, msg_p = check_turn(PLAN, heads_p,
                         PLAN_LEN, PLAN_COST)
print("=== The turn - driver preset ===")
print(f"Turn check: {'PASS' if ok_p else 'FAIL'}"
      f" - {msg_p}")
m_p = measure_turn(PLAN, heads_p)
o45 = ("none" if m_p["first_over_45"] is None else
       f"step {m_p['first_over_45']} "
       f"({m_p['first_over_45_deg']:.1f} deg)")
o50 = ("none" if m_p["first_over_50"] is None else
       f"step {m_p['first_over_50']} "
       f"({m_p['first_over_50_deg']:.1f} deg)")
print(f"  First over the old 45: {o45}")
print(f"  First over the working 50: {o50}")
print(f"  Tractor grass: {m_p['tractor_grass']}, "
      f"tractor curb: {m_p['tractor_curb']}")
draw_turn(PLAN, heads_p,
          "The turn - driver preset (168/1668)")

# The planners' lane runs, checked the same way.
pts_a = [(c[0] + 0.5, c[1] + 0.5) for c in path_a]
heads_a = headings_of(pts_a)
ok_a, msg_a = check_route_grid(BLOCKED, path_a, START,
                               STOP, cost_a, YARD_WIDTH,
                               YARD_HEIGHT)
print(f"A* lane run: route check "
      f"{'PASS' if ok_a else 'FAIL'} - {msg_a}")
m_a = measure_turn(pts_a, heads_a)
print(f"  combo: {'PASS' if m_a['combo_ok'] else 'FAIL'}"
      f" - worst {m_a['worst']:.1f} deg, grass "
      f"{m_a['trailer_grass']}, curb {m_a['trailer_curb']}")
print(f"  footprint: "
      f"{'PASS' if m_a['foot_ok'] else 'FAIL'}"
      f" - grass {m_a['tractor_grass']}, curb "
      f"{m_a['tractor_curb']}")
pts_h = [(c[0] + 0.5, c[1] + 0.5) for c in cells_h]
heads_h_deg = [h * 45.0 for h in heads_h]
ok_h, msg_h = check_hybrid(BLOCKED, cells_h, heads_h,
                           cost_h)
print(f"Hybrid lane run: route check "
      f"{'PASS' if ok_h else 'FAIL'} - {msg_h}")
m_h = measure_turn(pts_h, heads_h_deg)
print(f"  combo: {'PASS' if m_h['combo_ok'] else 'FAIL'}"
      f" - worst {m_h['worst']:.1f} deg, grass "
      f"{m_h['trailer_grass']}, curb {m_h['trailer_curb']}")
print(f"  footprint: "
      f"{'PASS' if m_h['foot_ok'] else 'FAIL'}"
      f" - grass {m_h['tractor_grass']}, curb "
      f"{m_h['tractor_curb']}")

# The checker must also CATCH bad reports. Two fakes:
# 1. A doctored total for the preset - the cost is
#    reported as 10 more than the measured one.
ok_f1, msg_f1 = check_turn(PLAN, heads_p,
                           PLAN_LEN,
                           PLAN_COST + 10)
print(f"Fake 1 - doctored total: turn check "
      f"{'PASS' if ok_f1 else 'FAIL'} - {msg_f1}")
print("  (expect FAIL - the measured total is real.)")
# 2. A doctored articulation - the peak is reported
#    as 30.0 degrees, lower than the measured one.
ok_f2, msg_f2 = check_articulation(PLAN, heads_p,
                                   30.0)
print(f"Fake 2 - doctored peak: articulation check "
      f"{'PASS' if ok_f2 else 'FAIL'} - {msg_f2}")
print("  (expect FAIL - the checker re-measures the "
      "peak itself.)")
# --- CELL ---


# LAYER 3 - COST: how the route is priced. Days
# 19-23 on the turn: cost is distance PLUS what
# the ground charges. The planner picks the
# cheapest route, not the shortest. Change the
# price and the cheapest route can change.
#
# PRICE EXPERIMENT ONLY. In the real yard grass
# is a hard line - no-drive, the driver's rule.
# Here grass is priced, so the planner CAN step
# on it, at a cost. That is the point of the
# experiment: to find the flip. It is NOT the
# FROBI rule. Do not read it as permission to
# drive on grass.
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


print("Planner ready. Eight moves, straight 10,")
print("diagonal 14, plus the ground price. Grass is")
print("priced, not blocked. Walls, trailers and PC")
print("stay blocked at any price.")
# --- CELL ---


# Experiment 1 - the turn's own run, START to STOP,
# at five grass prices. Predict first: does the
# route change when grass gets expensive? The lane
# run is 53 steps straight east, cost 530 - and
# 530 is the GetDistance floor, the cheapest any
# route can be. So the question is whether any
# price can beat a route that is already the
# cheapest possible AND touches no grass.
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
          f"{PLAN_COST}, 0 grass")
print("  The lane run is 530. The gap is",
      PLAN_COST - 530, "- at every price.")
print("  (expect NO flip: no grass price makes the")
print("  preset cheapest. The turn is not a cost")
print("  answer - it is a manoeuvre answer. The goal")
print("  cell does not say what the job is: face")
print("  north at STOP, swing the trailer, line up")
print("  for B7, back south in. Cost alone cannot")
print("  find the turn.)")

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
ok_c, msg_c = compare_costs(pen_10, diag_0, hug_10,
                            "the diagonal",
                            "the hugging route")
print(f"Cheaper route, grass 10: "
      f"{'PASS' if ok_c else 'FAIL'} - {msg_c}")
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


def draw_cost(routes, title):
    """Takes in: a list of (points, style, label)
    routes and a title. Does: draws the yard -
    green grass background, tan pavement blocks,
    grey building, black trailers, blue PC, START
    green, STOP gold, the grass goal red, and the
    routes as lines. The truck is a rectangle at
    the start, 4 long x 2 wide, facing east, arrow
    pointing east - the way in.
    Produces: the plot."""
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.add_patch(
        plt.Rectangle((0, 0), YARD_WIDTH, YARD_HEIGHT,
                      facecolor="lightgreen")
    )
    for (x, y, w, h) in [
            (0, 34, 226, 4),      # enter lane
            (79, 38, 147, 4),     # bend shoulder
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


draw_cost([(lane_10, "b-o", "lane run, 53 steps, 530"),
           (cells_of(PLAN), "m-o",
            "preset, the turn, 168 steps, 1668")],
          "The lane run against the turn\n"
          "tan = pavement, green = grass (priced here),\n"
          "grey = building, black = trailers, blue = PC")
draw_cost([(diag_0, "r-o",
            "grass 0: diagonal, 47 grass cells"),
           (hug_10, "g-o",
            "grass 10: hugs the pavement, 13 grass")],
          "The flip - goal in the grass (63, 50)\n"
          "red = the grass goal, a test point, not a stop")
# --- CELL ---


# LAYER 4 - DO: the follower drives the plan.
# Days 17-18, on the turn. The follower is the
# driver part: it steers the truck along the
# route the planner found, one step at a time.
# The tracking error is how far the truck sits
# from the plan as it drives it. Zero is the
# ideal. In reality there is always some
# tracking error to adjust for. The follower
# looks ahead: it aims at a point a few steps
# further along the plan. Look-ahead 2 was
# better for the yard; look-ahead 4 was better
# for a long road turn. The steering limit is
# how far the follower can turn in one step:
# 0.3 radians, about 17 degrees - a real truck
# cannot swing its wheels all the way in one
# instant either. Push is the nudge the real
# world gives the truck: 0.2 m north every
# step, the model of a sideways pull, like a
# slope. Speed is 1 m per step, constant. The
# follower aims CLOSER when the road ahead
# bends - the look-ahead is halved in a turn
# (Nov 13, the senior MPE fix list). Slowing
# down was tried and made the error WORSE -
# the push is per step, so slower means more
# push per metre through the turn. The target
# point only moves FORWARD along the
# plan - the enter lane and the gate road are
# the same road, so a plain nearest point
# would send the truck around the turn a
# second time. The plan the follower drives
# is the preset turn.
SPEED = 1.0        # m per step, constant
STEER_LIMIT = 0.3  # radians per step (about 17 deg)
PUSH = 0.2         # m north per step (slope stand-in)
MAX_STEPS = 400    # the turn is 177 m long
STOP_WITHIN = 0.6  # m from STOP counts as reached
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
# LAYER 5 - DECIDE ABOVE THE ROUTE: the
# behaviour layer. The planner finds the route.
# The behaviour layer decides what to do at each
# step: GO, WAIT, or step aside and HOLD. Three
# yes/no questions each step: is the way clear,
# is the person clear, is the oncoming truck
# clear? All three yes: GO. Any no: WAIT. An
# oncoming combo coming in: step aside into the
# hold cell beside PC and HOLD until it passes.
# The behaviour layer runs on the small 20 x 12
# draft yard - the same scenario, one planner
# function serving both yards. The turn itself
# stays the 1-metre whole-yard preset. The
# behaviour layer is enter + turn - the back-up
# is the layer after this one. The wait rules
# are the driver's own: PC on the road means wait until
# it parks; a person or a truck in the way means
# wait; one in, one out means step aside into
# the hold beside PC. Here they stop being
# hand-written presets and become one tree that
# asks the same questions every step. Waiting
# is a decision, not doing nothing.
D_WIDTH = 20
D_HEIGHT = 12
START_D = (2, 10)   # T, the gate, enter lane
STOP_D = (14, 6)    # the open area, in front of B7
B7_D = (14, 1)      # the open bay, on the dock face
HOLD_D = (16, 8)    # the hold point, beside PC


def d_paved_cells():
    """Takes in: nothing.
    Does: lists the pavement - the top road in, the
    east road south, the open apron, the dock apron,
    and the hold cell beside PC, (16, 8).
    Produces: a set of (x, y) paved cells."""
    paved = set()
    for x in range(2, 18):
        paved.add((x, 10))
    for y in range(6, 11):
        paved.add((17, y))
    for x in range(5, 18):
        for y in range(3, 7):
            paved.add((x, y))
    for x in range(9, 20):
        paved.add((x, 2))
    paved.add(HOLD_D)
    return paved


def d_building_cells():
    """Takes in: nothing.
    Does: lists the warehouse, B, two rows deep on
    the south side - except the B7 bay opening.
    Produces: a set of (x, y) building cells."""
    building = set()
    for x in range(9, 20):
        for y in (0, 1):
            if (x, y) != B7_D:
                building.add((x, y))
    return building


def d_trailer_cells():
    """Takes in: nothing.
    Does: lists the other parked trailers in bays
    near B7 - two to the west, two to the east.
    B7 itself is open.
    Produces: a set of (x, y) trailer cells."""
    return {(11, 1), (12, 1), (16, 1), (17, 1)}


def d_pc_on_road():
    """Takes in: nothing.
    Does: lists PC, the parked combo, ON the bend -
    on the road south, blocking it.
    Produces: a set of (x, y) PC cells."""
    return {(17, 9), (17, 8)}


def d_pc_parked():
    """Takes in: nothing.
    Does: lists PC parked in its space on the bend -
    off the road, out of the way.
    Produces: a set of (x, y) PC cells."""
    return {(15, 9), (16, 9)}


def d_blocked_cells(pc_cells):
    """Takes in: where PC is.
    Does: builds the no-drive set - everything that
    is not pavement, plus the building, the
    trailers, PC. B7 is kept open: it is the bay,
    not a wall.
    Produces: a set of (x, y) blocked cells."""
    paved = d_paved_cells()
    blocked = set()
    for y in range(D_HEIGHT):
        for x in range(D_WIDTH):
            if (x, y) not in paved:
                blocked.add((x, y))
    blocked |= d_building_cells()
    blocked |= d_trailer_cells()
    blocked |= pc_cells
    blocked.discard(B7_D)
    return blocked


print("Setup done. Draft yard is 20 x 12, one")
print("quadrant, rough. Start T (gate) (2, 10),")
print("STOP (14, 6), B7 (14, 1). HOLD (16, 8),")
print("beside PC at (15, 9), (16, 9). Grass is")
print("no-drive here - pavement only, by design.")
# --- CELL ---


def d_astar_paved(blocked, start, goal):
    """Takes in: the blocked cells, a start, a goal.
    Does: searches the waiting list lowest-total-guess
    first until it checks the goal.
    Produces: (path, total cost), or (None, None) if
    no path exists."""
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
            if not (0 <= nxt[0] < D_WIDTH):
                continue
            if not (0 <= nxt[1] < D_HEIGHT):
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


def d_price_path(path):
    """Takes in: a path.
    Does: adds up GetDistance for every step.
    Produces: the total cost."""
    total = 0
    for i in range(1, len(path)):
        total += get_distance(path[i - 1], path[i])
    return total


def d_check_route(blocked, path, start, goal, reported):
    """Takes in: blocked cells, a route, a start, a
    goal, and a reported total cost.
    Does: checks the route starts/ends right, every
    step is one legal move on pavement, and the
    total adds up.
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
        if not (0 <= x < D_WIDTH and
                0 <= y < D_HEIGHT):
            return False, f"step {i} {path[i]} is outside"
        if (x, y) in blocked:
            return False, f"step {i} {path[i]} is blocked"
        dx, dy = x - px, y - py
        if dx == 0 and dy == 0:
            return False, f"step {i} stays in place"
        if abs(dx) > 1 or abs(dy) > 1:
            return False, (
                f"step {i} jumps from {path[i-1]} to "
                f"{path[i]} - not one cell"
            )
        total += get_distance(path[i - 1], path[i])
    if total != reported:
        return False, (
            f"reported total {reported}, measured total "
            f"{total}"
        )
    return True, f"OK - {len(path) - 1} steps, total {total}"


print("Planner ready. Eight moves, straight 10, diagonal 14.")
print("Blocked cells are never entered. No path is an answer.")
# --- CELL ---


# The behaviour tree - the decisions on top of
# the planner. The world is a small dict:
# - "pc_park": the time PC parks (0 = parked
#   from the start, 5 = on the road until 5).
# - "person": a list of cells, one per time, or
#   None if nobody is walking.
# - "oncoming": a list of cells, one per time,
#   or None if no combo is coming out.
# A list that runs out keeps its last cell - the
# person or combo has arrived and stays put.
def person_at(world, t):
    """Takes in: the world and a time.
    Does: looks up where the person is at that
    time. Produces: the cell, or None."""
    cells = world["person"]
    if cells is None:
        return None
    if t >= len(cells):
        return cells[-1]
    return cells[t]


def oncoming_at(world, t):
    """Takes in: the world and a time.
    Does: looks up where the oncoming combo is at
    that time. Produces: the cell, or None."""
    cells = world["oncoming"]
    if cells is None:
        return None
    if t >= len(cells):
        return cells[-1]
    return cells[t]


def way_clear(world, t):
    """Takes in: the world and a time.
    Does: asks the first yes/no question - is PC
    off the road south by this time?
    Produces: True if PC has parked, else False."""
    return t >= world["pc_park"]


def person_on(world, t, cell):
    """Takes in: the world, a time, and a cell.
    Does: asks the second question - is the person
    on that cell at that time?
    Produces: True if yes, else False."""
    return person_at(world, t) == cell


def oncoming_on(world, t, cell):
    """Takes in: the world, a time, and a cell.
    Does: asks the third question - is the oncoming
    combo on that cell at that time?
    Produces: True if yes, else False."""
    return oncoming_at(world, t) == cell


def pc_cells_at(world, t):
    """Takes in: the world and a time.
    Does: lists where PC is at that time - on the
    road, or parked in its space.
    Produces: a set of (x, y) PC cells."""
    if way_clear(world, t):
        return d_pc_parked()
    return d_pc_on_road()


def cell_clear(world, t, cell):
    """Takes in: the world, a time, and a cell.
    Does: asks all three questions for that cell,
    now and at the next time - the truck must not
    drive into a cell someone is about to enter.
    Produces: True only if every answer is yes."""
    if not way_clear(world, t):
        return False
    if person_on(world, t, cell):
        return False
    if person_on(world, t + 1, cell):
        return False
    if oncoming_on(world, t, cell):
        return False
    if oncoming_on(world, t + 1, cell):
        return False
    return True


def decide(truck, next_cell, world, t):
    """Takes in: where the truck is, the next cell
    on the route, the world, and the time.
    Does: runs the tree. The root is a fallback -
    try each branch in order until one works.
    Branch 1: at the hold, bend clear - return.
    Branch 2: next cell blocked by the oncoming,
    and the truck is at the bend - step aside.
    Branch 3: next cell blocked - WAIT.
    Branch 4: all clear - GO.
    Produces: (action, cell). Action is GO, WAIT,
    HOLD, or RETURN."""
    if truck == HOLD_D:
        back = (17, 8)
        if cell_clear(world, t, back):
            return "RETURN", back
        return "WAIT", truck
    if next_cell is None:
        return "WAIT", truck
    if not way_clear(world, t):
        return "WAIT", truck
    blocked_by_oncoming = (
        oncoming_on(world, t, next_cell)
        or oncoming_on(world, t + 1, next_cell)
    )
    blocked_by_person = (
        person_on(world, t, next_cell)
        or person_on(world, t + 1, next_cell)
    )
    if blocked_by_oncoming and truck == (17, 8):
        return "HOLD", HOLD_D
    if blocked_by_oncoming or blocked_by_person:
        return "WAIT", truck
    return "GO", next_cell


def run_behaviour(path, world, max_time=60):
    """Takes in: the planner's route, the world,
    and a time cap.
    Does: walks the route one cell a step, asking
    the tree at every step, until STOP or the cap.
    Produces: (timeline, decisions) - one cell per
    time, and one decision per step."""
    timeline = [path[0]]
    decisions = []
    i = 0
    for t in range(max_time):
        truck = timeline[-1]
        if truck == STOP_D:
            break
        if truck == HOLD_D:
            nxt = path[i]
        elif i + 1 < len(path):
            nxt = path[i + 1]
        else:
            nxt = None
        action, cell = decide(truck, nxt, world, t)
        decisions.append(action)
        timeline.append(cell)
        if action == "GO":
            i += 1
    return timeline, decisions


def count_steps(decisions):
    """Takes in: the decision log.
    Does: counts the drive steps and the wait
    steps. HOLD and RETURN are drive steps - the
    truck moves. WAIT is a wait step.
    Produces: (drive steps, wait steps)."""
    waits = sum(1 for d in decisions if d == "WAIT")
    return len(decisions) - waits, waits


def log_decisions(timeline, decisions):
    """Takes in: the timeline and the decision log.
    Does: prints the decisions grouped into runs -
    one line per run, not one line per step.
    Produces: the printed log."""
    start = 0
    for t in range(1, len(decisions) + 1):
        if t == len(decisions) or \
                decisions[t] != decisions[start]:
            act = decisions[start]
            a = timeline[start]
            b = timeline[t]
            if act == "WAIT":
                print(f"  t={start}-{t - 1}: WAIT at {a}")
            elif act == "HOLD":
                print(f"  t={start}: HOLD to {b}")
            elif act == "RETURN":
                print(f"  t={start}: RETURN to {b}")
            else:
                print(f"  t={start}-{t - 1}: GO {a} to {b}")
            start = t


# The checker - a second pair of eyes. It does NOT
# trust the tree or the timeline. For a run it
# checks: it starts at START and ends at STOP;
# at every time, the truck is never where PC, the
# person, or the oncoming combo is; every move is
# one legal cell on pavement; the truck never
# moves into a cell PC, a person, or the oncoming
# combo holds, now or next; and the drive cost
# adds up to the reported total. It checks the
# behaviour, not another checker.
def check_behaviour(blocked, timeline, world, reported):
    """Takes in: the blocked cells, the timeline,
    the world, and a reported drive cost.
    Does: re-walks the run, step by step, and
    checks the start, the end, every move, every
    meet, and the total.
    Produces: (True, 'OK') or (False, reason)."""
    if not timeline:
        return False, "no timeline to check"
    if timeline[0] != START_D:
        return False, f"starts at {timeline[0]}, not {START_D}"
    if timeline[-1] != STOP_D:
        return False, f"ends at {timeline[-1]}, not {STOP_D}"
    for t in range(len(timeline)):
        cell = timeline[t]
        if cell in pc_cells_at(world, t):
            return False, (
                f"time {t}: truck at {cell} where "
                "PC is"
            )
        if person_on(world, t, cell):
            return False, (
                f"time {t}: truck at {cell} where "
                "the person is"
            )
        if oncoming_on(world, t, cell):
            return False, (
                f"time {t}: truck at {cell} where "
                "the oncoming combo is"
            )
    total = 0
    for t in range(len(timeline) - 1):
        a = timeline[t]
        b = timeline[t + 1]
        if a == b:
            continue
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        if abs(dx) > 1 or abs(dy) > 1:
            return False, (
                f"time {t}-{t + 1}: jumps from {a} "
                f"to {b} - not one cell"
            )
        if b in blocked:
            return False, f"time {t + 1}: {b} is blocked"
        if not way_clear(world, t):
            return False, (
                f"time {t}: moved while PC is on "
                "the road"
            )
        if person_on(world, t, b) or \
                person_on(world, t + 1, b):
            return False, (
                f"time {t + 1}: moved into {b} "
                "while the person is there"
            )
        if oncoming_on(world, t, b) or \
                oncoming_on(world, t + 1, b):
            return False, (
                f"time {t + 1}: moved into {b} "
                "while the oncoming combo is there"
            )
        total += get_distance(a, b)
    if total != reported:
        return False, (
            f"reported total {reported}, measured "
            f"total {total}"
        )
    waits = sum(1 for t in range(len(timeline) - 1)
                if timeline[t + 1] == timeline[t])
    drives = len(timeline) - 1 - waits
    return True, (
        f"OK - {drives} drive steps, {waits} waits, "
        f"total {total}"
    )


def d_draw_yard(cells, pc_cells, title, person_cell=None,
              oncoming_cells=None):
    """Takes in: the driven cells, where PC is, a
    title, and optionally the person's crossing
    cell and the oncoming combo's path.
    Does: draws the yard - pavement tan, grass
    green (no-drive), building dark grey, trailers
    black, PC blue, HOLD cyan, start green, STOP
    gold, B7 red, the driven route blue, and the
    truck as an orange rectangle at the start, 4
    long x 2 wide, facing east, arrow east.
    Produces: the plot.
    """
    paved = d_paved_cells()
    building = d_building_cells()
    trailers = d_trailer_cells()
    fig, ax = plt.subplots()
    for y in range(D_HEIGHT):
        for x in range(D_WIDTH):
            if (x, y) in trailers:
                colour = "black"
            elif (x, y) in building:
                colour = "dimgrey"
            elif (x, y) == HOLD_D:
                colour = "cyan"
            elif (x, y) in pc_cells:
                colour = "royalblue"
            elif (x, y) in paved:
                colour = "tan"
            else:
                colour = "lightgreen"
            ax.add_patch(
                plt.Rectangle((x, y), 1, 1, facecolor=colour)
            )
    if cells:
        px = [cell[0] + 0.5 for cell in cells]
        py = [cell[1] + 0.5 for cell in cells]
        ax.plot(px, py, "b-o",
                label="driven route, with waits")
    if oncoming_cells:
        px = [c[0] + 0.5 for c in oncoming_cells]
        py = [c[1] + 0.5 for c in oncoming_cells]
        ax.plot(px, py, "m-o", label="oncoming combo")
    if person_cell is not None:
        ax.add_patch(
            plt.Rectangle(person_cell, 1, 1,
                          facecolor="magenta")
        )
    ax.add_patch(
        plt.Rectangle((START_D[0], START_D[1]), 1, 1,
                      facecolor="green")
    )
    ax.add_patch(
        plt.Rectangle((STOP_D[0], STOP_D[1]), 1, 1,
                      facecolor="gold")
    )
    ax.add_patch(
        plt.Rectangle((B7_D[0], B7_D[1]), 1, 1, facecolor="red")
    )
    # The truck is a rectangle, 4 long x 2 wide, at
    # the start, facing east. Centre (2.5, 10.5):
    # x 0.5 to 4.5, y 9.5 to 11.5. Arrow east, the
    # way the enter lane runs from the gate.
    ax.add_patch(
        plt.Rectangle((0.5, 9.5), 4, 2, facecolor="orange",
                      edgecolor="darkorange", linewidth=2,
                      alpha=0.6)
    )
    ax.annotate("", xy=(5.5, 10.5), xytext=(4.5, 10.5),
                arrowprops=dict(arrowstyle="->", color="navy",
                                lw=2))
    ax.set_xlim(0, D_WIDTH)
    ax.set_ylim(0, D_HEIGHT)
    ax.set_xticks(range(D_WIDTH + 1))
    ax.set_yticks(range(D_HEIGHT + 1))
    ax.grid(True)
    ax.set_aspect("equal")
    if cells or oncoming_cells:
        ax.legend(loc="upper left", fontsize=9)
    ax.set_title(title)
    plt.show()


print("Tree ready. Three questions, every step:")
print("way clear, person clear, oncoming clear.")
print("Any no means WAIT. All yes means GO.")
# --- CELL ---


# Scenario A - all clear. PC is parked, no person
# walks by, no combo comes out. The tree asks its
# three questions at every step, and every answer
# is yes - so it is GO all the way to STOP.
# Predict first: how many steps, what cost, and
# how many waits does a clear yard need?
blocked_a = d_blocked_cells(d_pc_parked())
path_a, cost_a = d_astar_paved(blocked_a, START_D, STOP_D)
world_a = {"pc_park": 0, "person": None,
           "oncoming": None}
time_a, dec_a = run_behaviour(path_a, world_a)
drives_a, waits_a = count_steps(dec_a)
print("Scenario A - all clear:")
print("  Planner route:", len(path_a) - 1, "steps,",
      "cost", cost_a)
print("  Behaviour log:")
log_decisions(time_a, dec_a)
print("  Drive steps:", drives_a, "Wait steps:",
      waits_a, "Total time:", len(time_a) - 1)
ok_a, msg_a = check_behaviour(blocked_a, time_a,
                              world_a, cost_a)
print(f"Scenario A: behaviour check "
      f"{'PASS' if ok_a else 'FAIL'} - {msg_a}")
d_draw_yard(time_a, d_pc_parked(),
          "Scenario A - all clear: GO all the way\n"
          "tan = pavement, green = grass (no-drive),\n"
          "grey = building B, black = trailers,\n"
          "blue = PC, cyan = HOLD beside PC")
# --- CELL ---


# Scenario B - PC on the road at first. PC is on
# the bend for the first 5 steps, then parks in
# its space. The plan is the same as Scenario A
# - the planner plans on PC parked. The behaviour
# is different: the tree asks "way clear?" and
# the answer is no, so the truck waits at the
# gate. Predict first: how many waits - and does
# the drive change at all once PC parks?
blocked_b = d_blocked_cells(d_pc_parked())
path_b, cost_b = d_astar_paved(blocked_b, START_D, STOP_D)
world_b = {"pc_park": 5, "person": None,
           "oncoming": None}
time_b, dec_b = run_behaviour(path_b, world_b)
drives_b, waits_b = count_steps(dec_b)
print("Scenario B - PC on the road, then parks:")
print("  Planner route:", len(path_b) - 1, "steps,",
      "cost", cost_b)
print("  Behaviour log:")
log_decisions(time_b, dec_b)
print("  Drive steps:", drives_b, "Wait steps:",
      waits_b, "Total time:", len(time_b) - 1)
ok_b, msg_b = check_behaviour(blocked_b, time_b,
                              world_b, cost_b)
print(f"Scenario B: behaviour check "
      f"{'PASS' if ok_b else 'FAIL'} - {msg_b}")
# --- CELL ---


# Scenario C - a person crosses the enter lane.
# The person stands on the grass beside the road,
# then crosses slowly at (10, 10) - on the road
# at times 6, 7 and 8, then walks on south. The
# truck reaches (9, 10) at time 7. Predict first:
# how many waits - and where does the truck wait?
person_c = [(10, 11)] * 6 + [(10, 10)] * 3 + \
    [(10, 9), (10, 8), (10, 7), (10, 6),
     (10, 5), (10, 4), (10, 3), (10, 2)]
blocked_c = d_blocked_cells(d_pc_parked())
path_c, cost_c = d_astar_paved(blocked_c, START_D, STOP_D)
world_c = {"pc_park": 0, "person": person_c,
           "oncoming": None}
time_c, dec_c = run_behaviour(path_c, world_c)
drives_c, waits_c = count_steps(dec_c)
print("Scenario C - person crosses the enter lane:")
print("  Person on (10, 10) at times 6, 7, 8.")
print("  Planner route:", len(path_c) - 1, "steps,",
      "cost", cost_c)
print("  Behaviour log:")
log_decisions(time_c, dec_c)
print("  Drive steps:", drives_c, "Wait steps:",
      waits_c, "Total time:", len(time_c) - 1)
ok_c, msg_c = check_behaviour(blocked_c, time_c,
                              world_c, cost_c)
print(f"Scenario C: behaviour check "
      f"{'PASS' if ok_c else 'FAIL'} - {msg_c}")
d_draw_yard(time_c, d_pc_parked(),
          "Scenario C - person crosses at (10, 10)\n"
          "magenta = the crossing, blue = driven\n"
          "route, cyan = HOLD beside PC",
          person_cell=(10, 10))
# --- CELL ---


# Scenario D - an oncoming combo comes out. The
# combo waits at STOP until time 14, then drives
# out the way it came in - up the bend road and
# west along the top road to the gate. Our truck
# drives in at the same time. Predict first: when
# does our truck meet the oncoming combo - and
# where does it step aside?
oncoming_d = [STOP_D] * 14 + [
    (14, 6), (15, 6), (16, 6), (17, 7),
    (17, 8), (17, 9), (17, 10),
    (16, 10), (15, 10), (14, 10), (13, 10),
    (12, 10), (11, 10), (10, 10), (9, 10),
    (8, 10), (7, 10), (6, 10), (5, 10),
    (4, 10), (3, 10), (2, 10)]
blocked_d = d_blocked_cells(d_pc_parked())
path_d, cost_d = d_astar_paved(blocked_d, START_D, STOP_D)
world_d = {"pc_park": 0, "person": None,
           "oncoming": oncoming_d}
time_d, dec_d = run_behaviour(path_d, world_d)
drives_d, waits_d = count_steps(dec_d)
cost_driven_d = d_price_path(time_d)
print("Scenario D - oncoming combo comes out:")
print("  Planner route:", len(path_d) - 1, "steps,",
      "cost", cost_d)
print("  Behaviour log:")
log_decisions(time_d, dec_d)
print("  Drive steps:", drives_d, "Wait steps:",
      waits_d, "Total time:", len(time_d) - 1)
print("  Driven cost (with the hold):", cost_driven_d)
ok_d, msg_d = check_behaviour(blocked_d, time_d,
                              world_d, cost_driven_d)
print(f"Scenario D: behaviour check "
      f"{'PASS' if ok_d else 'FAIL'} - {msg_d}")
d_draw_yard(time_d, d_pc_parked(),
          "Scenario D - oncoming combo, hold at HOLD\n"
          "magenta = oncoming combo, blue = driven\n"
          "route, cyan = HOLD beside PC",
          oncoming_cells=oncoming_d)
# --- CELL ---


# The checker must also CATCH bad reports. Three
# fakes:
# 1. A doctored total for Scenario C.
ok_f, msg_f = check_behaviour(blocked_c, time_c,
                              world_c, cost_c + 10)
print(f"Doctored total: behaviour check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the measured total is the real one.)")
# 2. A timeline with no waits in Scenario C - the
# truck drives straight through the person at
# (10, 10). The plan is the same; the behaviour
# is not. Predict first: at what time does the
# truck meet the person?
ok_m, msg_m = check_behaviour(blocked_c, path_c,
                              world_c, cost_c)
print(f"No wait, straight through: behaviour check "
      f"{'PASS' if ok_m else 'FAIL'} - {msg_m}")
print("  (expect FAIL - the truck moved into (10, 10)")
print("  while the person was there, at time 8.)")
# 3. A route that jumps two cells.
fake_jump = [START_D, (4, 10), STOP_D]
ok_j, msg_j = check_behaviour(blocked_a, fake_jump,
                              world_a, 0)
print(f"Jumping route: behaviour check "
      f"{'PASS' if ok_j else 'FAIL'} - {msg_j}")
print("  (expect FAIL - (2, 10) to (4, 10) is two cells.)")
# 4. The planner routes themselves, checked.
for name, blocked, path, cost in [
        ("A", blocked_a, path_a, cost_a),
        ("B", blocked_b, path_b, cost_b),
        ("C", blocked_c, path_c, cost_c),
        ("D", blocked_d, path_d, cost_d)]:
    ok_r, msg_r = d_check_route(blocked, path, START_D,
                              STOP_D, cost)
    print(f"Scenario {name}: route check "
          f"{'PASS' if ok_r else 'FAIL'} - {msg_r}")
# --- CELL ---


# The BACK-UP - the job, finished. The turn exists
# to get the truck to B7, and the back-up is what
# puts it there. From the line-up point (63, 18),
# 17 m north of the dock face, straight south into
# B7 (63, 1). Same column all the way - no angle,
# no drift - and clear of B6, the bay to the west.
# This is the comparison's back-up, exact: the same
# cells, the same numbers, checked the same way.
#
# THE LINE-UP, following the drawing: the truck
# arrives at STOP facing north, then drives
# straight south to the line-up point (63, 18) -
# then the back-up below goes straight south
# from the line-up point into B7. Together that
# is the drawing's dotted line, STOP to B7,
# straight south. No east leg, no arc. The
# line-up is the same straight line the back-up
# runs on, checked the same way: 17 steps, cost
# 170, route PASS, footprint PASS, 0 grass,
# 0 curb. The back-up below starts from the
# line-up point as given.
LINEUP_POINT = (63, 18)  # 17 m north of the dock face
BACKUP_CELLS = [(63, 18)] + [(63, y)
                             for y in range(17, 0, -1)]
backup_cost = 0
for i in range(1, len(BACKUP_CELLS)):
    backup_cost += get_distance(BACKUP_CELLS[i - 1],
                                BACKUP_CELLS[i])
print("Back-up (63, 18) to B7:",
      len(BACKUP_CELLS) - 1, "steps, cost",
      backup_cost)
(ok_bk, msg_bk) = check_route_grid(BLOCKED, BACKUP_CELLS,
                                   LINEUP_POINT, B7,
                                   backup_cost,
                                   YARD_WIDTH, YARD_HEIGHT)
print(f"Back-up: route check "
      f"{'PASS' if ok_bk else 'FAIL'} - {msg_bk}")
backup_straight = all(c[0] == 63 for c in BACKUP_CELLS)
print(f"Back-up straight: "
      f"{'PASS' if backup_straight else 'FAIL'} - "
      f"same column (x = 63) all the way, ends at B7 "
      f"(63, 1), clear of B6.")
print("  (The back-up is the reference point moving")
print("  south into the bay; the trailer's body inside")
print("  the bay is not checked - the bay is one cell")
print("  deep in this model, a known limit.)")
# The checker must also CATCH bad reports. Two fakes:
# 1. A doctored total for the back-up.
ok_fb, msg_fb = check_route_grid(BLOCKED, BACKUP_CELLS,
                                 LINEUP_POINT, B7,
                                 backup_cost + 10,
                                 YARD_WIDTH, YARD_HEIGHT)
print(f"Doctored total: back-up check "
      f"{'PASS' if ok_fb else 'FAIL'} - {msg_fb}")
print("  (expect FAIL - the measured total is real.)")
# 2. An angled back-up - it drifts one cell west and
# ends at (62, 1), not B7 (63, 1). Predict first:
# does the checker catch the drift, or the end?
angled = [(63, 18)] + [(62, y)
                       for y in range(17, 0, -1)]
angled_cost = 0
for i in range(1, len(angled)):
    angled_cost += get_distance(angled[i - 1],
                                angled[i])
ok_ab, msg_ab = check_route_grid(BLOCKED, angled,
                                 LINEUP_POINT, B7,
                                 angled_cost,
                                 YARD_WIDTH, YARD_HEIGHT)
print(f"Angled back-up: back-up check "
      f"{'PASS' if ok_ab else 'FAIL'} - {msg_ab}")
print("  (expect FAIL - it ends at (62, 1), not B7.)")
# --- CELL ---
# THE WHOLE STACK IN ONE PLACE - one line per
# layer, all on the turn.
print("=== The whole stack, on the turn ===")
print("Planner (DECIDE, the route): the driver")
print("  preset, 168 steps, 166.82 m, cost 1668.")
print("  A* and Hybrid A* found the lane run,")
print("  53 steps, 530 - the turn is the preset,")
print("  not what a planner finds.")
print("Checker (the second pair of eyes): turn")
print("  check PASS - worst articulation 34.9 deg")
print("  at step 101, grass 0, curb 0. A* and")
print("  Hybrid lane runs PASS, worst 0.0 deg.")
print("Cost (how the route is priced): the lane")
print("  run 53/530 at every grass price; the")
print("  preset 1668, gap 1138, at every price.")
print("  The flip lives at the grass goal (63, 50):")
print("  it flips at grass 1, 47 grass cells to 13.")
worst_2 = max(range(len(err_2)),
              key=lambda k: err_2[k])
worst_4 = max(range(len(err_4)),
              key=lambda k: err_4[k])
print("Follower (DO, driving the plan): look-ahead")
print(f"  2 - {len(pos_2) - 1} steps, biggest "
      f"error {err_2[worst_2]:.2f} m at step "
      f"{worst_2}, final {err_2[-1]:.2f}, "
      f"reached {'STOP' if got_2 else 'NO'}.")
print(f"  Look-ahead 4 - {len(pos_4) - 1} steps, "
      f"biggest error {err_4[worst_4]:.2f} m at "
      f"step {worst_4}, final {err_4[-1]:.2f}, "
      f"reached {'STOP' if got_4 else 'NO'}.")
print("Behaviour (DECIDE above the route): A - all")
print(f"  clear, {drives_a} drive steps, "
      f"{cost_a}, {waits_a} waits. B - PC on the "
      f"road, {waits_b} waits, then GO, "
      f"{drives_b}/{cost_b}. C - a person crosses, "
      f"{waits_c} waits, then GO, "
      f"{drives_c}/{cost_c}. D - an incoming combo, "
      f"HOLD beside PC, {drives_d} drive steps, "
      f"{cost_driven_d}.")
print("Back-up (DO, the job finished): from the")
print(f"  line-up point (63, 18), {len(BACKUP_CELLS) - 1} "
      f"steps, cost {backup_cost}, straight into B7 "
      f"(63, 1) - route check "
      f"{'PASS' if ok_bk else 'FAIL'}, straight "
      f"{'PASS' if backup_straight else 'FAIL'}. The "
      f"line-up is the drive from STOP straight "
      f"south to the line-up point, 17 steps, 170, "
      f"0 grass - the drawing's dotted line.")
print("What is NOT here yet: SEE and KNOW WHERE YOU")
print("ARE. The perception and localisation layers")
print("stack on top of this later. Rough model, not")
print("a survey.")
# --- CELL ---
# ## The stack - what to study
#
# One notebook, the whole stack, on the turn.
#
# * **Planner (DECIDE, the route):** the driver preset, 168
# steps, 166.82 m, cost 1668. A* and Hybrid A* found the lane
# run, 53 steps, 530. The turn is the preset, not what a planner
# finds - the goal cell does not say what the job is.
# * **Checker (the second pair of eyes):** turn check PASS -
# worst articulation 34.9 deg at step 101, grass 0, curb 0. The
# A* and Hybrid lane runs PASS, worst 0.0 deg.
# * **Cost (how the route is priced):** the lane run 53/530 at
# every grass price; the preset 1668, gap 1138, at every price.
# The flip lives at the grass goal (63, 50): it flips at grass
# 1, 47 grass cells to 13.
# * **Follower (DO, driving the plan):** look-ahead 2 - 171
# steps, biggest error 0.50 m at step 29, final 0.00, reached
# STOP. Look-ahead 4 - 170 steps, biggest error 0.90 m at step
# 32, final 0.01, reached STOP.
# * **Behaviour (DECIDE above the route):** A - all clear, 20
# steps, 208, no waits. B - PC on the road, 5 waits, then GO,
# 20/208. C - a person crosses, 2 waits, then GO, 20/208. D - an
# incoming combo, HOLD beside PC, 22 drive steps, 228.
# * **Back-up (DO, the job finished):** from the line-up point
# (63, 18), 17 steps, cost 170, straight south into B7 (63, 1),
# same column all the way, clear of B6. Route check PASS,
# straight PASS. The line-up is the drive from STOP straight
# south to the line-up point, 17 steps, cost 170, 0 grass -
# the drawing's dotted line, no east leg.
# * **Not here yet:** SEE and KNOW WHERE YOU ARE - the
# perception and localisation layers stack on top of this later.
# The back-up is in now. Rough model, not a survey.
#
# ## Explain-back questions - study first, then answer in your
# own words
#
# 1. The planner found a 53-step lane run. The driver preset is
# 168 steps. Why is the preset the route that matters, and why
# does no planner find the turn on its own?
# 2. What does the checker check that the planner does not - and
# why does a doctored total fail?
# 3. The lane run costs 530 at every grass price and the preset
# costs 1668 at every price. Why does no grass price flip the
# turn itself?
# 4. The flip at the grass goal happens at grass 1. In Days
# 19-23 the flip took a range, grass 10 to 30. What is different
# here?
# 5. Look-ahead 2 beats look-ahead 4 on the turn, and the
# biggest errors sit on the east leg now - a straight, not a
# turn - after the fix (aim closer in a turn). Before the fix
# they sat at the bottom arc, where the trailer articulation
# peaked too. Why does a straight carry an error at all, and
# why did the turn errors fall below it?
# 6. Scenario B waits 5 times, Scenario C waits 2 times,
# Scenario D holds once. What is the difference between a WAIT
# and a HOLD - and when does the truck step aside instead of
# just waiting?
# 7. The back-up is 17 steps straight south, same column all
# the way, and it ends exactly at B7. Why does the checker
# need the straight check as well as the route check - what
# would a one-cell drift west do?
# 8. One change: in the behaviour layer, in Scenario B PC parks
# after 8 steps instead of 5. Predict first - how many waits
# does the truck make, and what is the total time to STOP?
# (Answer withheld - run it and see.)
#
# The separate Colabs stay separate - this
# one only stacks them.
