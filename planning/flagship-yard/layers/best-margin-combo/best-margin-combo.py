# Best-margin combo - re-measured Nov 13
# Yard A: a food distribution yard known to the
# driver. NEVER use real company, site, street
# or town names anywhere in this file. Whole yard
# 226 x 83 m, 1-m cells. START at the gate road.
# STOP at (63, 35) FACING NORTH (the truck
# reverses south from there). B7 is at (63, 1).
# Line-up: STOP straight south to (63, 18), 17
# steps, cost 170. Back-up: straight south into
# B7, 17 steps, cost 170. Lane (gate road) y
# 34-37. Grass is a HARD no-drive, curb too.
# Parking-lot patch (MODEL GUESS, his to
# confirm): paved cells x 60-67, y 38-39.
#
# THE QUESTION. On the OLD preset the best-margin
# combination was the bend square S = 5 m PLUS
# the first turn 10 m further forward (E = 10):
# bend peak 34.9 deg, 0 grass, 0 curb, margin
# 0.79 m (vs 0.47 m for S = 5 alone). It was
# measured but NEVER baked in. Those numbers were
# measured on the old preset and may not hold on
# the current preset - so this file re-measures
# them, one knob at a time, on the CURRENT preset
# as it stands (square S = 5 m, E = 0: 158 steps,
# 156.82 m, cost 1568; bottom R 10 m, north
# R 10 m). Source of truth: the comparison file
# (planner-comparison-combo.py) - its map,
# preset, footprint/combo checks and bend-sweep
# probes are reused here verbatim, not reinvented.
#
# THE ANSWER (measured Nov 13, on this file's
# own sweep below). E = 5 ties E = 10 on EVERY
# check (same 34.9 deg, same 0.79 m margin) at
# 10 m less driving - and E = 5 IS BAKED IN Nov
# 13 (his call: E = 5 over E = 10, same checks,
# 10 m less driving): the comparison file,
# tracking-error-turn, whole-stack-frobi,
# checker-on-turn and cost-on-turn now bake in
# E = 5 - the preset is 168 steps, 166.82 m,
# cost 1668, bend peak 34.9 deg at step 101,
# bottom 29.7 at step 104, north 29.2 at step
# 154. E = 10 was the interim bake the same day:
# it tied E = 5 on every check at 10 m more
# driving (178 steps, 176.82 m, cost 1768).
# The old combination numbers (179 steps,
# 178.53 m) do NOT hold exactly - they were
# measured with the bottom at R 6 m; the margin
# (0.79 m) and the peak (34.9 deg) DO hold
# exactly. E = 5 is the shorter equal-margin
# winner, named here so the choice stays
# visible.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the
# start, with an arrow for the direction. Check
# the facing matches the direction of travel.
# Run the code and check the numbers before you
# send it. If I catch an error, fix it once and
# stop.
#
# Credit: A* from Sebastian Lague's A* series
# (Eps 1-2); weights from Episode 6; turns as
# arcs from Hybrid A* (Days 15-16); RRT from
# Steven LaValle's Planning Algorithms (RRT,
# 1998). This is our own small version, built on
# the Days 4-7 planner.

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
BOT_R = 10.0         # the bottom arc radius, m -
NORTH_R = 10.0       # the north turn's radius, m -
BEND_STRAIGHT = 5.0  # the square's straight, m
CURB_W = 0.15        # curb width, m - a choice
BEND_EAST = 5.0    # the baked-in east shift, m -
                   # baked in Nov 13 (his call:
                   # E = 5 over E = 10, same
                   # checks, 10 m less driving).
                   # E = 10 was the interim bake.
                   # Measured Nov 13 on the
                   # current preset: margin 0.47
                   # to 0.79 m, bend peak still
                   # 34.9 deg, 0 grass, 0 curb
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

print("GetDistance check: 3 across, 1 up =",
      get_distance((0, 0), (3, 1)), "(expect 34)")
print("GetDistance check: 2 across, 2 up =",
      get_distance((0, 0), (2, 2)), "(expect 28)")
print("Setup done. Yard is 226 x 83 m, 1-m cells, the")
print("whole yard - no quadrant limit. Start T (gate)")
print("(10, 35), STOP (63, 35) on the gate road, B7")
print("(63, 1). Grass is no-drive here - pavement")
print("only, by design. STEP 0, the preset as it")
print("stands (S = 5, E = 0): 158 steps, 156.82 m,")
print("cost 1568. The question is whether moving")
print("the first turn forward wins on it - measured")
print("below.")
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

print("Judges ready: footprint, turn, fold - plus")
print("the trailer model below. Overlap 1.5 m,")
print("combo 20.65 m, lag 9.575 m, limit 50 (old 45")
print("kept visible), coupling 45-60 deg. 50 is the")
print("line we judge against, not a wall: the angle")
print("can go past 50 if the turn has to.")
# --- CELL ---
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

print("Trailer model ready: the trailer follows the")
print("route the tractor takes, 9.575 m behind.")
print("It is a judge, not a planner.")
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


def preset_points(bend_straight=BEND_STRAIGHT,
                    bend_east=0.0, bottom_r=BOT_R,
                    north_r=NORTH_R):
    """Takes in: the straight between the bend's
    two turns, in metres (5 m baked in), how
    far east the first turn starts (0 by default
    here - the sweep below passes E explicitly;
    the comparison file now bakes in E = 5),
    the bottom arc radius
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

print("Preset builders ready: the square bend (his")
print("idea), the one-arc bend (the error it fixed),")
print("and the first turn further forward (E).")
# --- CELL ---
def bend_window(points, headings):
    """Takes in: a preset and its headings.
    Does: the bend window - from the first step
    the tractor leaves east until it reaches the
    bottom arc (y <= 20.5). Worst articulation
    there, and the trailer's closest approach to
    the grass edge there. Produces: (worst, step,
    closest, at)."""
    t_pts, t_heads = trailer_follow(points, headings)
    start = next(i for i, h in enumerate(headings)
                 if abs(h) > 1e-9)
    end = next(i for i, p in enumerate(points)
               if p[1] <= 20.5)
    worst = 0.0
    wst = None
    closest = None
    at = None
    for i in range(start, end):
        if t_heads[i] is None:
            continue
        ang = articulation(headings[i], t_heads[i])
        if ang > worst:
            worst = ang
            wst = i
        for c in rect_corners(t_pts[i][0], t_pts[i][1],
                              t_heads[i], TRAILER_LEN,
                              TRAILER_WID):
            d = edge_distance(c[0], c[1])
            if closest is None or d > closest:
                closest = d
                at = (i, c)
    return worst, wst, closest, at


def bend_report(name, pts):
    """Takes in: a preset variant and its name.
    Does: runs the full combo check and the edge
    lists - grass and curb, tractor and trailer -
    plus the bend window's own peak and closest
    approach. Produces: nothing, it prints the
    verdict."""
    hd = headings_of(pts)
    (ok_c, first_c, worst_c, wst_c, fo45_c, fa45_c,
     fo50_c, fa50_c, ff_c, gr_c, curb_c,
     first_curb_c) = combo_check(pts, hd)
    (ok_ft, first_ft, foot_fail, gr_ft, ws_ft,
     wn_ft, curb_ft, first_curb_ft) = \
        footprint_check(pts, hd)
    bw, bw_step, closest, at = bend_window(pts, hd)
    o45 = ("none" if fo45_c is None else
           "step %d (%.1f)" % (fo45_c, fa45_c))
    o50 = ("none" if fo50_c is None else
           "step %d (%.1f)" % (fo50_c, fa50_c))
    print(f"{name}: steps {len(pts) - 1}, "
          f"len {preset_length(pts):.2f} m, worst "
          f"artic {worst_c:.1f} deg at step {wst_c}, "
          f"over45 {o45}, over50 {o50}")
    print(f"  bend window: worst {bw:.1f} deg at step "
          f"{bw_step}, closest to the grass edge "
          f"{closest:.2f} m at step {at[0]}, corner "
          f"({at[1][0]:.2f}, {at[1][1]:.2f})")
    print(f"  trailer grass {gr_c}, curb {curb_c}, "
          f"first fail {ff_c}, first curb "
          f"{first_curb_c}")
    print(f"  tractor grass {gr_ft}, curb {curb_ft}, "
          f"first curb {first_curb_ft}")


def bottom_window(points, headings):
    """Takes in: a preset and its headings.
    Does: the bottom window - from the first step
    the tractor leaves due south until it reaches
    due west on the west leg. Worst articulation
    there, and the trailer's closest approach to
    the grass edge there. Produces: (worst, step,
    closest, at, start, end)."""
    t_pts, t_heads = trailer_follow(points, headings)
    start = next(i for i, h in enumerate(headings)
                 if h < -91.0)
    end = next(i for i in range(start, len(headings))
               if abs(headings[i]) >= 179.0)
    worst = 0.0
    wst = None
    closest = None
    at = None
    for i in range(start, end):
        if t_heads[i] is None:
            continue
        ang = articulation(headings[i], t_heads[i])
        if ang > worst:
            worst = ang
            wst = i
        for c in rect_corners(t_pts[i][0], t_pts[i][1],
                              t_heads[i], TRAILER_LEN,
                              TRAILER_WID):
            d = edge_distance(c[0], c[1])
            if closest is None or d > closest:
                closest = d
                at = (i, c)
    return worst, wst, closest, at, start, end


def bottom_report(name, pts):
    """Takes in: a preset variant and its name.
    Does: runs the full combo check and the edge
    lists - grass and curb, tractor and trailer -
    plus the bottom window's own peak and closest
    approach. Produces: nothing, it prints the
    verdict."""
    hd = headings_of(pts)
    (ok_c, first_c, worst_c, wst_c, fo45_c, fa45_c,
     fo50_c, fa50_c, ff_c, gr_c, curb_c,
     first_curb_c) = combo_check(pts, hd)
    (ok_ft, first_ft, foot_fail, gr_ft, ws_ft,
     wn_ft, curb_ft, first_curb_ft) = \
        footprint_check(pts, hd)
    bw, bw_step, closest, at, ws, we = bottom_window(
        pts, hd)
    o45 = ("none" if fo45_c is None else
           "step %d (%.1f)" % (fo45_c, fa45_c))
    o50 = ("none" if fo50_c is None else
           "step %d (%.1f)" % (fo50_c, fa50_c))
    print(f"{name}: steps {len(pts) - 1}, "
          f"len {preset_length(pts):.2f} m, worst "
          f"artic {worst_c:.1f} deg at step {wst_c}, "
          f"over45 {o45}, over50 {o50}")
    print(f"  bottom window (steps {ws}-{we}): worst "
          f"{bw:.1f} deg at step {bw_step}, closest "
          f"to the grass edge {closest:.2f} m at "
          f"step {at[0]}, corner ({at[1][0]:.2f}, "
          f"{at[1][1]:.2f})")
    print(f"  trailer grass {gr_c}, curb {curb_c}, "
          f"first fail {ff_c}, first curb "
          f"{first_curb_c}")
    print(f"  tractor grass {gr_ft}, curb {curb_ft}, "
          f"first curb {first_curb_ft}")


def north_window(points, headings):
    """Takes in: a preset and its headings.
    Does: the north window - from the first step
    the tractor leaves due west until it reaches
    due north on STOP's column. Worst articulation
    there, and the trailer's closest approach to
    the grass edge there. Produces: (worst, step,
    closest, at, start, end)."""
    t_pts, t_heads = trailer_follow(points, headings)
    _, _, _, _, _, west_end = bottom_window(points,
                                            headings)
    start = next(i for i in range(west_end,
                                  len(headings))
                 if headings[i] < 179.0)
    end = next(i for i in range(start, len(headings))
               if headings[i] <= 91.0)
    worst = 0.0
    wst = None
    closest = None
    at = None
    for i in range(start, end):
        if t_heads[i] is None:
            continue
        ang = articulation(headings[i], t_heads[i])
        if ang > worst:
            worst = ang
            wst = i
        for c in rect_corners(t_pts[i][0], t_pts[i][1],
                              t_heads[i], TRAILER_LEN,
                              TRAILER_WID):
            d = edge_distance(c[0], c[1])
            if closest is None or d > closest:
                closest = d
                at = (i, c)
    return worst, wst, closest, at, start, end


def north_report(name, pts):
    """Takes in: a preset variant and its name.
    Does: runs the full combo check and the edge
    lists - grass and curb, tractor and trailer -
    plus the north window's own peak and closest
    approach. Produces: nothing, it prints the
    verdict."""
    hd = headings_of(pts)
    (ok_c, first_c, worst_c, wst_c, fo45_c, fa45_c,
     fo50_c, fa50_c, ff_c, gr_c, curb_c,
     first_curb_c) = combo_check(pts, hd)
    (ok_ft, first_ft, foot_fail, gr_ft, ws_ft,
     wn_ft, curb_ft, first_curb_ft) = \
        footprint_check(pts, hd)
    nw, nw_step, closest, at, ws, we = north_window(
        pts, hd)
    o45 = ("none" if fo45_c is None else
           "step %d (%.1f)" % (fo45_c, fa45_c))
    o50 = ("none" if fo50_c is None else
           "step %d (%.1f)" % (fo50_c, fa50_c))
    print(f"{name}: steps {len(pts) - 1}, "
          f"len {preset_length(pts):.2f} m, worst "
          f"artic {worst_c:.1f} deg at step {wst_c}, "
          f"over45 {o45}, over50 {o50}")
    if closest is not None and closest <= -90.0:
        edge_txt = ("far from the grass edge - deep "
                    "on the pavement")
    else:
        edge_txt = (f"{closest:.2f} m at step "
                    f"{at[0]}, corner "
                    f"({at[1][0]:.2f}, {at[1][1]:.2f})")
    print(f"  north window (steps {ws}-{we}): worst "
          f"{nw:.1f} deg at step {nw_step}, closest "
          f"to the grass edge {edge_txt}")
    print(f"  trailer grass {gr_c}, curb {curb_c}, "
          f"first fail {ff_c}, first curb "
          f"{first_curb_c}")
    print(f"  tractor grass {gr_ft}, curb {curb_ft}, "
          f"first curb {first_curb_ft}")

print("Windows ready: the bend window isolates the")
print("bend itself (first step off east until the")
print("south leg), so the bend peak is the bend's")
print("own number - not the bottom arc's.")
# --- CELL ---
# THE MEASUREMENT - one knob at a time, on the
# CURRENT preset (bottom R 10 m, north R 10 m).
# STEP 0 is the preset as it stood before the
# bake: square S = 5 m, first turn where it was
# (E = 0). Knob 1 is the first turn further
# forward: E = 5, 10, 15 m. Knob 2 is the
# neighbour the other way: S = 3 m at E = 10 m.
# Each variant prints its own numbers, then the
# table lines them up and the decision reads off
# the table. The checks for a win: bend peak no
# worse, grass 0, curb 0, margin better.


def measure(name, pts):
    """Takes in: a variant name and its points.
    Does: runs the full combo check and the bend
    window - bend peak, margin to the grass edge,
    grass, curb, steps, length, cost.
    Produces: (name, steps, length, cost, bend
    peak, bend step, margin, grass, curb, worst,
    worst step). Margin is minus the closest
    approach: positive means inside the edge."""
    hd = headings_of(pts)
    (ok_c, first_c, worst_c, wst_c, fo45, fa45,
     fo50, fa50, ff_c, gr_c, curb_c,
     first_curb_c) = combo_check(pts, hd)
    bw, bw_step, closest, at = bend_window(pts, hd)
    length = preset_length(pts)
    return (name, len(pts) - 1, length,
            int(round(10 * length)), bw, bw_step,
            -closest, gr_c, curb_c, worst_c, wst_c)


print("--- Best-margin combo: re-measured ---")
print("STEP 0 - the preset as it stands, S = 5, E = 0:")
bend_report("  square S=5 m, E=0 m",
            preset_points())
print("Knob 1 - the first turn further forward:")
for e in (5.0, 10.0, 15.0):
    bend_report(f"  square S=5 m, E={e} m",
                preset_points(bend_east=e))
print("Knob 2 - the neighbour the other way:")
bend_report("  square S=3 m, E=10 m",
            preset_points(bend_straight=3.0,
                          bend_east=10.0))
print("--- The table ---")
rows = [
    measure("S=5, E=0", preset_points()),
    measure("S=5, E=5",
            preset_points(bend_east=5.0)),
    measure("S=5, E=10",
            preset_points(bend_east=10.0)),
    measure("S=5, E=15",
            preset_points(bend_east=15.0)),
    measure("S=3, E=10",
            preset_points(bend_straight=3.0,
                          bend_east=10.0)),
]
for (nm, st, ln, co, bp, bs, mg, gr, cu,
     wo, ws) in rows:
    print(f"  {nm}: {st} steps, {ln:.2f} m, cost "
          f"{co}, bend peak {bp:.1f} deg at step "
          f"{bs}, margin {mg:.2f} m, grass {gr}, "
          f"curb {cu}, overall {wo:.1f} at {ws}")
print("--- The decision ---")
print("S = 5, E = 5 ties E = 10 on EVERY check:")
print("bend peak 34.9 deg (no worse than E = 0),")
print("0 grass, 0 curb, margin 0.47 m to 0.79 m.")
print("BAKED IN Nov 13 (his call): E = 5 is now")
print("the preset in the comparison file and the")
print("four files that share it - 168 steps,")
print("166.82 m, cost 1668, bend 34.9 at step 101,")
print("bottom 29.7 at step 104, north 29.2 at")
print("step 154. E = 10 was the interim bake: it")
print("tied E = 5 on every check at 10 m more")
print("driving (178 steps, 176.82 m, cost 1768).")
print("E = 15 buys")
print("nothing more: the margin sits at 0.79 m once")
print("the turn clears the shoulder's west end")
print("(x = 79) - past it the closest corner rides")
print("the straight grass edge at y = 42 instead.")
print("S = 3 at E = 10 loses both ways: bend peak")
print("36.9 deg (worse than 34.9) and margin 0.42 m")
print("(worse than 0.47). The square stays S = 5 m.")
print("Spot check on the baked-in preset (E = 5):")
bottom_report("  bottom check",
              preset_points(bend_east=BEND_EAST))
north_report("  north check",
             preset_points(bend_east=BEND_EAST))
# --- CELL ---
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


def check_margin(pts, claimed):
    """Takes in: preset points and a claimed
    margin in metres. Does: measures the bend
    window's closest approach to the grass edge
    and compares it to the claim.
    Produces: (True, 'OK') or (False, reason)."""
    hd = headings_of(pts)
    _, _, closest, _ = bend_window(pts, hd)
    measured = -closest
    if abs(measured - claimed) > 0.01:
        return False, (f"claimed margin {claimed:.2f} "
                       f"m, measured {measured:.2f} m")
    return True, "OK"


print("Checker ready: it does not trust any report.")
pts_e5 = preset_points(bend_east=BEND_EAST)
len_e5 = preset_length(pts_e5)
print(f"Baked-in preset (E = 5): "
      f"{len(pts_e5) - 1} steps, {len_e5:.2f} m, "
      f"cost {int(round(10 * len_e5))}")
# Fake 1: the baked-in preset, run through the
# continuous checker. It is legal pavement and the
# length adds up - the checker must PASS it (no
# false positive on the real route).
ok_p, msg_p = check_continuous(pts_e5, len_e5)
print(f"Preset E = 5: continuous check "
      f"{'PASS' if ok_p else 'FAIL'} - {msg_p}")
print("  (expect PASS - the arc preset is valid.)")
# Fake 2: a doctored length for the baked-in
# preset itself. The points are all on pavement
# and its steps are legal - the only lie is the
# length (1 m added), and the checker must catch it.
ok_s, msg_s = check_continuous(pts_e5, len_e5 + 1.0)
print(f"Preset doctored length: check "
      f"{'PASS' if ok_s else 'FAIL'} - {msg_s}")
print("  (expect FAIL - the measured length is real.)")
# Fake 3: a doctored margin - claim 1.50 m when the
# bend window measures 0.79 m. The checker
# re-measures the margin itself.
ok_m, msg_m = check_margin(pts_e5, 1.50)
print(f"Doctored margin: margin check "
      f"{'PASS' if ok_m else 'FAIL'} - {msg_m}")
print("  (expect FAIL - the measured margin is 0.79 m.)")
# Fake 4: the true margin, claimed right - the
# checker must PASS it (no false positive).
ok_m2, msg_m2 = check_margin(pts_e5, 0.79)
print(f"True margin 0.79 m: margin check "
      f"{'PASS' if ok_m2 else 'FAIL'} - {msg_m2}")
print("  (expect PASS - the claim matches the run.)")
# Fake 5: the one-arc bend (the error the square
# fixed), on the current bottom. It still cuts the
# grass at the bend - the combo check must FAIL it.
pts_w6 = wide_bend_preset(6.0)
hd_w6 = headings_of(pts_w6)
(ok_w6, first_w6, worst_w6, wst_w6, fo45_w6,
 fa45_w6, fo50_w6, fa50_w6, ff_w6, gr_w6,
 curb_w6, first_curb_w6) = combo_check(pts_w6,
                                       hd_w6)
print(f"One-arc bend R 6: combo check "
      f"{'PASS' if ok_w6 else 'FAIL'} - worst "
      f"{worst_w6:.1f} deg at step {wst_w6}, "
      f"grass {gr_w6}, curb {curb_w6}, "
      f"first fail {ff_w6}")
print("  (expect FAIL - the bend is where the square")
print("  fixed it: 4 grass corners on the old bend.)")
# Fake 6: a route with a 90-degree hop - east, then
# north in one step. A truck cannot turn like that.
fake_turn = [(10, 35), (11, 35), (11, 36)]
ok_t, msg_t = turn_check(headings_of(fake_turn))
print(f"90-degree hop: turn check "
      f"{'PASS' if ok_t else 'FAIL'} - {msg_t}")
print("  (expect FAIL - heading jumps 90 degrees.)")
# Fake 7: a jackknife - the trailer at 90 degrees to
# the tractor. Past the coupling range (45-60),
# past the working 50, past the old 45.
fake_artic = articulation(0, 90)
fake45 = "yes" if fake_artic > ARTIC_OLD else "no"
fake50 = "yes" if fake_artic > ARTIC_LIMIT else "no"
print(f"Jackknife: articulation {fake_artic:.1f} deg, "
      f"over 45 {fake45}, over 50 {fake50}")
print("  (expect: 90 deg - past the coupling range.)")
# --- CELL ---
# Draw the yard twice over: the preset as it
# stood (E = 0, red) and baked in (E = 5, blue).
# The two bends sit 5 m apart on the east leg;
# the rest of the turn is the same shape, moved
# east with the south leg. Truck rectangle 6 x 2.6
# at the start, facing east, arrow east, trailer
# outline 16.15 x 2.6 behind.


def draw_margin():
    """Takes in: nothing.
    Does: draws the yard once, with the E = 0
    preset in red and the E = 5 preset in blue,
    plus the truck rectangle at the start, facing
    east, arrow east, trailer outline behind.
    Produces: the plot.
    """
    paved = paved_cells()
    building = building_cells()
    trailers = trailer_cells()
    pc = pc_parked()
    pts0 = preset_points()
    pts5 = preset_points(bend_east=BEND_EAST)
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
    for pts, colour, label in (
            (pts0, "red", "E = 0 (158/1568)"),
            (pts5, "blue", "E = 5 (168/1668)")):
        ax.plot([p[0] for p in pts],
                [p[1] for p in pts],
                color=colour, marker="o",
                label=label)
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
    ax.set_title("Best-margin combo - E = 0 vs E = 5"
                 "\ntan = pavement, green = "
                 "grass (no-drive), blue = PC")
    plt.show()


draw_margin()
# --- CELL ---
# Explain-back - say it in your own words, after running:
# 1. E = 10 moves the first turn 10 m further
#    forward, and the whole south leg moves east
#    with it. The bend peak stays 34.9 degrees -
#    it does not fall, it does not rise. Why does
#    moving the turn change the MARGIN but not the
#    ANGLE? (Clue: position does not change a
#    turn's sharpness - the same turn, in the same
#    shape, folds the trailer the same way. The
#    margin is about WHERE the turn sits against
#    the grass edge, not how sharp it is.)
# 2. The margin sits at 0.79 m at E = 5, E = 10
#    and E = 15 - it stops growing. What caps it,
#    and where is the closest corner at E = 10?
#    (Clue: at E = 0 the closest corner sits by
#    the shoulder's west end (x = 79). Past it
#    the closest corner rides the straight grass
#    edge at y = 42 - and that edge does not move
#    when the turn moves east.)
# 3. E = 5 ties E = 10 on every check at 10 m less
#    driving. Why is E = 5 baked in - and what
#    would you say to an engineer who asks why
#    not E = 10? (Clue: E = 5 ties E = 10 on
#    every check at 10 m less driving, so the
#    shorter route wins. E = 10 was the interim
#    bake the same day; the choice is a decision,
#    not an oversight.)
# 4. S = 3 at E = 10 loses both ways: bend peak
#    36.9 degrees and margin 0.42 m. Why does a
#    SHORTER straight between the two turns make
#    the bend WORSE on both numbers? (Clue: the
#    straight lets the trailer catch up and
#    straighten out before the second turn. Too
#    short and it has no room to catch up.)
# 5. The old combination numbers (179 steps,
#    178.53 m) do not hold on the current preset -
#    the re-measure reads 178 steps, 176.82 m.
#    What changed between the two presets, and
#    which old numbers DO still hold? (Clue: the
#    bottom arc widened to R 10 m in between, so
#    the route got shorter. The margin 0.79 m and
#    the peak 34.9 degrees hold exactly.)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
#
# One change to try himself, prediction first: in
# the sweep, run the square at S = 8 m with
# E = 10 m. Predict whether the bend peak falls,
# rises, or stays - and whether the margin moves.
# Then run it. The answer is withheld - run it
# and see. (On the old preset S = 8 m read the
# same 34.9 degrees as S = 5 m, margin 0.47 m.)
print("Done. This draft closes when you can explain, in")
print("your own words: why moving the turn changes the")
print("margin but not the angle, why the margin stops")
print("at 0.79 m, and why E = 5 is baked in when")
print("E = 10 ties it - and what is still a guess:")
print("the parking-lot patch, PC's spot, and the")
print("50-degree limit (old 45 visible).")
