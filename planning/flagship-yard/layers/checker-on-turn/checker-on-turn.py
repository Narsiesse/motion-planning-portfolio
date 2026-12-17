# Checker on the turn - Yard A (FROBI)
# The sprint's checker
# work (the draft's check_route, the comparison's
# combo check) applied to the real yard: one
# checker, in one place, for the driver's turn.
#
# Plain words:
# - the checker = a second pair of eyes. It does
#   NOT trust the planner, the preset, or the
#   report. It re-adds everything itself, step
#   by step, and says PASS or FAIL with the
#   reason named.
# - the turn = the driver's preset, 168 steps,
#   166.82 m: east along the gate road, the bend
#   (his square), south down the east road, the
#   bottom arc (R 10 m), west along the apron,
#   the corner north (R 10 m), north up STOP's
#   column to STOP, heading NORTH. The preset
#   follows the drawing now: the old end (a
#   semi-circle and east along the gate road) is
#   gone, and the truck is never on the gate
#   road east of STOP. Facing at STOP is north -
#   the truck reverses south from there.
# - articulation = the angle between the
#   tractor and the trailer, in degrees. The
#   working limit is 50 - a line to judge
#   against, not a wall. The old 45 is kept
#   visible: the turn's peak, 34.9 at step 101,
#   passes BOTH - under the old 45 and the
#   working 50.
# - grass = no-drive, the HARD line. A trailer
#   corner on grass fails, no matter the angle.
# - curb = the concrete edge around the grass,
#   0.15 m wide. A corner within one curb width
#   of the edge rides the curb - a fail too.
#   His rule: no grass AND no curb riding.
#
# What this does NOT do (stated limit, not hidden):
# - The checker checks the MODEL, not the real
#   yard. The grid is rough, not a survey; the
#   north turn and the bottom arc are model
#   guesses; PC's spot, the fence line, and the
#   parking lot north of the lane at STOP are
#   his to confirm.
# - THE TURN ONLY. Enter + turn. No back-up,
#   no other yard, no new scenario.
#
# Credit: the checker is the draft's check_route
# (Days 4-7, reused); the combo check is the
# planner comparison (arcs from Hybrid A*,
# Days 15-16; the bend square is his own fix,
# Nov 12).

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
BOT_R = 10.0         # the bottom arc radius, m -
                     # knob 2, measured Nov 13: the
                     # R 6 bottom peaked at 48.2 deg,
                     # R 10 peaks at 29.7, under both
                     # limits, 0 grass, 0 curb
NORTH_R = 10.0       # the north turn's radius, m -
                     # the corner that turns the
                     # truck from west to north
                     # into STOP; swept Nov 13,
                     # R 10 baked in: the north
                     # corner peaks at 29.2 deg,
                     # under both limits, and the
                     # overall peak moves back to
                     # the bend's 34.9 deg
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
    gate road - the open space in front of the
    bays. What is not listed here is grass, no-drive.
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
print("only, by design. The checker trusts nothing.")

# --- CELL ---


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


def wide_bend_preset(radius, bend_east=0.0,
                     bottom_r=BOT_R, north_r=NORTH_R):
    """Takes in: a bend radius, in metres, how
    far east the first turn starts (knob 3), the
    bottom arc radius (10 m baked in - the
    bottom fix; the bend sweep passes 6 m, the
    old bottom, so it measures the bend knob
    alone), and the north turn radius (10 m baked in).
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
print("The preset is the driver's turn, the")
print("benchmark - not whatever a planner finds.")
# --- CELL ---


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


print("Judges ready: footprint, turn, fold.")
print("Strict footprint: every corner on pavement,")
print("no grass AND no curb riding (0.15 m).")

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


print("Trailer model ready: lag 9.575 m, combo 20.65 m,")
print("limit 50 (old 45 kept visible), coupling 45-60.")
print("50 is the line we judge against, not a wall:")
print("the angle can go past 50 if the turn has to.")

# --- CELL ---


# The checker - a second pair of eyes. It does NOT
# trust any planner, any preset, or any report. For
# a grid route it checks: the route exists, starts
# at the start, ends at STOP, every step is one
# legal move on pavement, and the total adds up.
# For a continuous route it checks: start and end
# right, every segment clear of blocked cells, and
# the length adds up. For the turn itself it runs
# every check in one place - see check_turn below.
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


print("Checker ready: it does not trust any planner,")
print("any preset, or any report. It re-adds it all.")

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


# Planner 2 - Hybrid A*. Heading states, a turn is an
# arc, not a hop. The state is (cell, heading, since),
# with 8 headings: E, NE, N, NW, W, SW, S, SE. From a
# heading you can go straight (same heading, cost 10)
# or turn 45 degrees left or right WHILE moving one
# cell (an arc, cost 14). No turn in place, no
# reverse, no 90-degree hop in one step: a real truck
# cannot do that. Start heading east, down the enter
# lane. Goal is the STOP cell, any heading - the
# truck's facing at STOP is reported, not assumed.
# The guess (h) is GetDistance only.
#
# THE RADIUS RULE: at least MIN_STRAIGHT straight
# moves between arcs - 10 here, about a 10-m radius.
# "Since" counts the straights since the last arc, and
# an arc is allowed only once it reaches 10. The
# start counts as already straight: the tractor has
# been driving in from the gate.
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

# --- CELL ---


def draw_turn(points, headings, title):
    """Takes in: the turn's points and headings, and a
    title. Does: draws the yard - pavement tan, grass
    green (no-drive), building dark grey, trailers
    black, PC blue, START green, STOP gold, B7 red,
    the preset in red, and the truck as an orange
    rectangle at the start, 6 long x 2.6 wide, facing
    east, arrow pointing east, with the trailer
    outline behind it every 12th step.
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


# THE TURN CHECK - the preset, through every check.
# Predict first: the preset is the driver's own turn.
# Does the checker pass it - and what is the peak
# articulation, and where does it happen?
heads_p = headings_of(PRESET_PTS)
ok_p, msg_p = check_turn(PRESET_PTS, heads_p,
                         PRESET_LEN, PRESET_COST)
print("=== The turn - driver preset ===")
print(f"Turn check: {'PASS' if ok_p else 'FAIL'}"
      f" - {msg_p}")
m_p = measure_turn(PRESET_PTS, heads_p)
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
draw_turn(PRESET_PTS, heads_p,
          "The turn - driver preset (168/1668)")

# The planners' lane runs, checked the same way.
# Predict first: the lane run never turns at all.
# What should its worst articulation be - and does
# the checker pass a route with no turn in it?
pts_a = [(c[0] + 0.5, c[1] + 0.5) for c in path_a]
heads_a = headings_of(pts_a)
ok_a, msg_a = check_route(BLOCKED, path_a, START, STOP,
                          cost_a)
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
ok_h, msg_h = check_hybrid(cells_h, heads_h, cost_h)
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

# --- CELL ---


# The checker must also CATCH bad reports. Five fakes:
# 1. A doctored total for the preset - the cost is
#    reported as 10 more than the measured one.
ok_f1, msg_f1 = check_turn(PRESET_PTS, heads_p,
                           PRESET_LEN,
                           PRESET_COST + 10)
print(f"Fake 1 - doctored total: turn check "
      f"{'PASS' if ok_f1 else 'FAIL'} - {msg_f1}")
print("  (expect FAIL - the measured total is real.)")
# 2. A doctored articulation - the peak is reported
#    as 30.0 degrees, lower than the measured one.
ok_f2, msg_f2 = check_articulation(PRESET_PTS, heads_p,
                                   30.0)
print(f"Fake 2 - doctored peak: articulation check "
      f"{'PASS' if ok_f2 else 'FAIL'} - {msg_f2}")
print("  (expect FAIL - the checker re-measures the "
      "peak itself.)")
# 3. A route that cuts the grass - the OLD preset,
#    the bend as one R 6 m arc, before the square.
#    Predict first: the trailer's rear swings onto
#    the grass at the bend. How many grass corners -
#    and what is the first one?
pts_w6 = wide_bend_preset(6.0)
heads_w6 = headings_of(pts_w6)
m_w6 = measure_turn(pts_w6, heads_w6)
print(f"Fake 3 - grass-cutting route (old bend, R 6): "
      f"trailer check "
      f"{'PASS' if m_w6['combo_ok'] else 'FAIL'}"
      f" - {m_w6['trailer_fail']}")
print(f"  grass corners: {m_w6['trailer_grass']}, "
      f"curb: {m_w6['trailer_curb']}")
print("  (expect FAIL - the bend is where the square "
      "fixed it.)")
# 4. A route that jumps two cells.
fake_jump = [START, (12, 35), STOP]
ok_f4, msg_f4 = check_route(BLOCKED, fake_jump, START,
                            STOP, 0)
print(f"Fake 4 - jumping route: route check "
      f"{'PASS' if ok_f4 else 'FAIL'} - {msg_f4}")
print("  (expect FAIL - (10, 35) to (12, 35) is 2 m.)")
# 5. A route that rides the curb - the bend as one
#    wide R 12 m arc. Predict first: the wider arc
#    starts further west, so the trailer's rear
#    swings past the shoulder's west end. The curb
#    contact is a pavement corner - the grass check
#    did not count it. What does the curb check add
#    that the grass check alone would miss?
pts_w12 = wide_bend_preset(12.0)
heads_w12 = headings_of(pts_w12)
m_w12 = measure_turn(pts_w12, heads_w12)
print(f"Fake 5 - curb-riding route (wide arc, R 12): "
      f"curb check "
      f"{'PASS' if m_w12['trailer_curb'] == 0 else 'FAIL'}"
      f" - first curb {m_w12['first_curb']}")
print(f"  grass corners: {m_w12['trailer_grass']} - the "
      f"curb contact sits on pavement, so the grass "
      f"check did not count it.")
print("  (expect FAIL - riding the curb is a fail too.)")

# --- CELL ---


# Explain-back - say it in your own words, after running:
# 1. The checker does not trust the planner, the
#    preset, or the report. What does it re-add
#    itself - and what would happen if it trusted
#    the reported total instead? (Clue: Fake 1.)
# 2. The turn's peak is 34.9 degrees at step 101.
#    It passes BOTH the old 45 and the working
#    50. Why is 50 a line to judge against and not
#    a wall - and what does the checker do if the
#    angle goes past 50? (Clue: it reports the
#    measured peak as it is, and fails the route -
#    it does not clamp the angle.)
# 3. Fake 3 cuts the grass at the bend, Fake 5
#    rides the curb. What does the curb check add
#    that the grass check alone would miss?
#    (Clue: Fake 5's curb contact sits on pavement
#    - the grass check did not count it. What is
#    the curb, in plain words?)
# 4. A* and Hybrid both find the 53-step lane run,
#    and the checker passes both - worst 0.0
#    degrees, no grass, no curb. What does the
#    lane run miss that the preset does - and what
#    does that say about what planners minimise?
#    (Clue: the lane run never goes to the bays.
#    The preset is a maneuver, not a trip to a
#    goal cell - the goal cell does not say what
#    the job is.)
# 5. The checker checks the model, not the real
#    yard. What is still a guess in this file -
#    and what would you ask him to confirm before
#    this file claims the numbers? (Clue: the
#    north turn and bottom arc geometry, the
#    parking lot north of the lane at STOP, PC's
#    spot, the fence line, the 50-degree limit,
#    and the curb width - 0.15 m is a modelling
#    choice.)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
#
# One change to try himself, prediction first:
# doctor ONE number in the report yourself - the
# preset cost, the peak, or the grass count - and
# predict what the checker says before you run it.
# The answer is withheld - run it and see.
print("Done. This draft closes when you can explain, in")
print("your own words: why the checker re-adds it all,")
print("why 50 is a line and not a wall, and why the")
print("curb check catches what the grass check misses.")
