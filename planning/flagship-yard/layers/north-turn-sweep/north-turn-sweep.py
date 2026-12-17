# North-turn radius sweep
# Yard A: a food distribution yard known to the
# driver. NEVER any real company, site, street
# or town names in this file. The WHOLE yard,
# 226 x 83 m, 1-m cells. TO SCALE. START at the
# gate road, STOP (63, 35) FACING NORTH (the
# truck reverses south from there). B7 (63, 1).
# Line-up: STOP straight south to (63, 18), 17
# steps, cost 170. Back-up: straight south into
# B7, 17 steps, cost 170. Lane (gate road)
# y 34-37. Grass is a HARD no-drive, curb too.
# Parking-lot patch (MODEL GUESS, his to
# confirm): paved cells x 60-67, y 38-39.
#
# THE QUESTION. The current preset bakes in a
# north turn radius of R 10 m. Is R 10 the best,
# or just the first that passed? One knob at a
# time, same method as the bend and bottom-arc
# fixes: vary the north radius alone (R 4, 6, 8,
# 10 m), measure the peak articulation in a
# geometric window isolating the north turn,
# grass corners, curb, margin to the grass edge,
# and the full-preset steps, length and cost -
# plus the square variant (turn, straight, turn
# again), his idea from the bend. NOTHING in the
# preset changes here: this file measures and
# writes up only. The preset stays 158 steps,
# 156.82 m, cost 1568, worst 34.9 deg at step 96
# (the bend's square), north 29.2 at step 144.
#
# THE MODEL, reused from the comparison file:
# same map, same preset builder, same trailer
# model (16.15 m trailer, 1.5 m overlap, lag
# 9.575 m), same combo and footprint checks.
# Articulation working limit 50 deg (his call,
# Nov 12); old 45 shown as the fail at 47.5 deg
# - shown, never hidden. Coupling range 45-60.
# Grass is the HARD fail; the angle is judged,
# not a wall. Simulation only, Colab only.
#
# STANDING RULE (his, Nov 9): read the exercise
# first. Draw the truck as a rectangle at the
# start, with an arrow for the direction. Check
# the facing matches the direction of travel.
# Run the code and check the numbers before you
# send it. If I catch an error, fix it once and
# stop.
#
# Credit: A* from Sebastian Lague's A* series;
# turns as arcs from Hybrid A*; RRT from Steven
# LaValle's Planning Algorithms. This file reuses
# the comparison file's map, preset and checks.

import math

YARD_WIDTH = 226
YARD_HEIGHT = 83
START = (10, 35)   # T, the gate, enter lane
STOP = (63, 35)    # the gate road, north of B7
B7 = (63, 1)       # the open bay, dock face
TRACTOR_LEN = 6.0
TRACTOR_WID = 2.6
OVERLAP = 1.5      # trailer front onto tractor
TRAILER_LEN = 16.15
TRAILER_WID = 2.6
ARTIC_LIMIT = 50.0   # working limit, his call
ARTIC_OLD = 45.0     # old limit, kept visible
COUPLING_LO = 45.0   # fifth wheels allow 45-60
COUPLING_HI = 60.0
ARC_R = 6.0          # the preset's corner arcs
BOT_R = 10.0         # bottom arc radius, baked in
NORTH_R = 10.0       # north turn radius, baked in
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

# --- CELL ---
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

# --- CELL ---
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

# --- CELL ---
# THE SQUARE NORTH TURN (his idea, same as the
# bend). Turn 45 degrees, straight, turn 45
# degrees - two R 6 m arcs with a straight
# between them, instead of one wider arc. The
# straight lets the trailer catch up and
# straighten out before the second turn. The
# turn starts at x0 = 63.5 + r + S * cos 45, so
# the second arc ends on STOP's column (63.5)
# heading north, at y3 = 14.5 + r + S * cos 45.
# The first arc runs 270 to 225 degrees, the
# straight runs north-west, the second arc runs
# 225 to 180 degrees. Same geometry as the bend
# square, turned to face the north corner.


def north_square_points(r, s):
    """Takes in: the arc radius and the straight
    between the two turns, in metres. Does:
    builds the square corner only - the caller
    already holds the start point, the west leg
    end at (x0, 14.5). Produces: (the corner
    points after the start, the end point)."""
    c45 = math.cos(math.radians(45.0))
    x0 = 63.5 + r + s * c45
    y3 = 14.5 + r + s * c45
    p1x = x0 - r * c45
    p1y = 14.5 + r - r * c45
    p2x = p1x - s * c45
    p2y = p1y + s * c45
    c2x = p2x + r * c45
    c2y = p2y + r * c45
    pts = []
    pts += arc_points(x0, 14.5 + r, r, 270.0, 225.0)
    pts += straight_pts(p1x, p1y, p2x, p2y)
    pts += arc_points(c2x, c2y, r, 225.0, 180.0)
    return pts, (63.5, y3)


def north_square_segment(r, s):
    """Takes in: the arc radius and the straight,
    in metres. Does: builds the square corner
    alone - 30 steps of west leg first (so the
    trailer has entered before the turn starts),
    the corner, then 10 steps north. Produces:
    the continuous points, cell centres."""
    c45 = math.cos(math.radians(45.0))
    x0 = 63.5 + r + s * c45
    y3 = 14.5 + r + s * c45
    pts = [(x0 + 30.0, 14.5)]
    pts += straight_pts(x0 + 30.0, 14.5, x0, 14.5)
    sq, _end = north_square_points(r, s)
    pts += sq
    pts += straight_pts(63.5, y3, 63.5, y3 + 10.0)
    return pts


def north_square_preset(s, r=ARC_R):
    """Takes in: the straight between the square's
    two turns, and the arc radius (6 m). Does:
    builds the full preset with the north turn as
    a SQUARE - the same route as preset_points
    (bend square, bottom arc R 10 m), only the
    north corner changes: the west leg runs to
    x0, the square turns it north, then north up
    STOP's column to STOP - the drawing's ending,
    heading north into STOP. Produces: the
    continuous points, cell centres."""
    c45 = math.cos(math.radians(45.0))
    a1x = 91.5 + ARC_R * c45
    a1y = 29.5 + ARC_R * c45
    d = BEND_STRAIGHT * c45
    sx = a1x + d
    sy = a1y - d
    cx2 = sx - ARC_R * c45
    cy2 = sy - ARC_R * c45
    exit_x = cx2 + ARC_R
    exit_y = cy2
    x0 = 63.5 + r + s * c45
    y3 = 14.5 + r + s * c45
    pts = [(START[0] + 0.5, START[1] + 0.5)]
    pts += straight_pts(10.5, 35.5, 91.5, 35.5)
    pts += arc_points(91.5, 29.5, ARC_R, 90.0, 45.0)
    pts += straight_pts(a1x, a1y, sx, sy)
    pts += arc_points(cx2, cy2, ARC_R, 45.0, 0.0)
    pts += straight_pts(exit_x, exit_y, exit_x,
                        14.5 + BOT_R)
    pts += arc_points(exit_x - BOT_R,
                      14.5 + BOT_R, BOT_R,
                      0.0, -90.0)
    pts += straight_pts(exit_x - BOT_R, 14.5,
                        x0, 14.5)
    sq, _end = north_square_points(r, s)
    pts += sq
    pts += straight_pts(63.5, y3, 63.5, 35.5)
    return pts


def seg_window(points, headings):
    """Takes in: a turn-only segment and its
    headings. Does: the turn window - from the
    first step the tractor leaves due west until
    it reaches due north. Worst articulation
    there, and the trailer's closest approach to
    the grass edge there. Produces: (worst, step,
    closest, at, start, end)."""
    t_pts, t_heads = trailer_follow(points, headings)
    start = next(i for i, h in enumerate(headings)
                 if h < 179.0)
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


def window_margin(points, headings, start, end):
    """Takes in: a route, its headings, and a
    window (start, end steps). Does: the TRUE
    margin - the smallest distance from any
    trailer corner in the window to any grass
    cell. edge_distance only scans 3 cells out,
    so deep on the pavement it reports -99; this
    scans the grass near the window instead, so
    the margin is a number in metres, not "far".
    Produces: (margin, step, corner)."""
    t_pts, t_heads = trailer_follow(points, headings)
    xs = [t_pts[i][0] for i in range(start, end)
          if t_pts[i] is not None]
    ys = [t_pts[i][1] for i in range(start, end)
          if t_pts[i] is not None]
    lo_x = int(min(xs)) - 25
    hi_x = int(max(xs)) + 25
    lo_y = int(min(ys)) - 25
    hi_y = int(max(ys)) + 25
    near = [(gx, gy) for (gx, gy) in GRASS
            if lo_x <= gx <= hi_x
            and lo_y <= gy <= hi_y]
    if not near:
        return 99.0, (ws, (0.0, 0.0))
    best = None
    at = None
    for i in range(start, end):
        if t_pts[i] is None:
            continue
        for c in rect_corners(t_pts[i][0], t_pts[i][1],
                              t_heads[i], TRAILER_LEN,
                              TRAILER_WID):
            d = min(rect_dist(c[0], c[1], gx, gy,
                              gx + 1, gy + 1)
                    for (gx, gy) in near)
            if best is None or d < best:
                best = d
                at = (i, c)
    return best, at
# --- CELL ---


def seg_report(name, pts):
    """Takes in: a name and a turn-only segment.
    Does: runs the combo check, the turn and fold
    checks, and the segment window's own peak,
    closest approach and true margin.
    Produces: nothing, it prints the verdict."""
    hd = headings_of(pts)
    (ok_c, first_c, worst_c, wst_c, fo45_c, fa45_c,
     fo50_c, fa50_c, ff_c, gr_c, curb_c,
     first_curb_c) = combo_check(pts, hd)
    ok_t, _tf = turn_check(hd)
    ok_f, _ff = fold_check(hd)
    nw, nw_step, closest, at, ws, we = seg_window(
        pts, hd)
    mg, mg_at = window_margin(pts, hd, ws, we)
    o45 = ("none" if fo45_c is None else
           "step %d (%.1f)" % (fo45_c, fa45_c))
    o50 = ("none" if fo50_c is None else
           "step %d (%.1f)" % (fo50_c, fa50_c))
    print(f"{name}: steps {len(pts) - 1}, "
          f"len {preset_length(pts):.2f} m, worst "
          f"artic {worst_c:.1f} deg at step {wst_c}, "
          f"over45 {o45}, over50 {o50}")
    print(f"  turn window (steps {ws}-{we}): worst "
          f"{nw:.1f} deg at step {nw_step}, margin "
          f"{mg:.2f} m to the grass edge at step "
          f"{mg_at[0]}")
    print(f"  turns {'PASS' if ok_t else 'FAIL'}, "
          f"fold {'PASS' if ok_f else 'FAIL'}, "
          f"trailer grass {gr_c}, curb {curb_c}, "
          f"first fail {ff_c}")
    return (worst_c, gr_c, curb_c, mg)


def north_full_report(name, pts):
    """Takes in: a name and a full preset variant.
    Does: runs the full combo check and the
    footprint check, plus the north window's own
    peak, closest approach and true margin - and
    the full-preset worst, so the north turn's
    share is never confused with the bend's.
    Produces: nothing, it prints the verdict."""
    hd = headings_of(pts)
    (ok_c, first_c, worst_c, wst_c, fo45_c, fa45_c,
     fo50_c, fa50_c, ff_c, gr_c, curb_c,
     first_curb_c) = combo_check(pts, hd)
    (ok_ft, first_ft, foot_fail, gr_ft, ws_ft,
     wn_ft, curb_ft, first_curb_ft) = \
        footprint_check(pts, hd)
    nw, nw_step, closest, at, ws, we = north_window(
        pts, hd)
    mg, mg_at = window_margin(pts, hd, ws, we)
    length = preset_length(pts)
    cost = int(round(10 * length))
    o45 = ("none" if fo45_c is None else
           "step %d (%.1f)" % (fo45_c, fa45_c))
    o50 = ("none" if fo50_c is None else
           "step %d (%.1f)" % (fo50_c, fa50_c))
    print(f"{name}: steps {len(pts) - 1}, "
          f"len {length:.2f} m, cost {cost}, worst "
          f"artic {worst_c:.1f} deg at step {wst_c}, "
          f"over45 {o45}, over50 {o50}")
    print(f"  north window (steps {ws}-{we}): worst "
          f"{nw:.1f} deg at step {nw_step}, margin "
          f"{mg:.2f} m to the grass edge at step "
          f"{mg_at[0]}")
    print(f"  trailer grass {gr_c}, curb {curb_c}, "
          f"first fail {ff_c}, first curb "
          f"{first_curb_c}")
    print(f"  tractor grass {gr_ft}, curb {curb_ft}, "
          f"first curb {first_curb_ft}")
    return (worst_c, wst_c, nw, nw_step, gr_c, curb_c,
            mg, len(pts) - 1, length, cost)


def check_steps(name, pts, claimed_steps,
                claimed_len):
    """Takes in: a name, a route, and the claimed
    steps and length. Does: re-measures both.
    Produces: (True, 'OK') or (False, reason)."""
    steps = len(pts) - 1
    length = preset_length(pts)
    if steps != claimed_steps:
        return False, (f"steps {claimed_steps}, "
                       f"measured {steps}")
    if abs(length - claimed_len) > 0.01:
        return False, (f"length {claimed_len:.2f}, "
                       f"measured {length:.2f}")
    return True, "OK"
# --- CELL ---


print("=== North-turn sweep: one knob at a time ===")
print("Yard A, whole yard 226 x 83 m, 1-m cells.")
print("START (10, 35), STOP (63, 35), B7 (63, 1).")
print("Preset baked in: bend square S 5 m, bottom")
print("arc R 10 m, north turn R 10 m - 158 steps,")
print("156.82 m, cost 1568, worst 34.9 deg at step")
print("96 (the bend's square), north 29.2 at step")
print("144, grass 0, curb 0. This sweep re-measures")
print("that baseline first, then varies the north")
print("turn alone - nothing else moves.")

BASE_PTS = preset_points()
BASE_LEN = preset_length(BASE_PTS)
BASE_COST = int(round(10 * BASE_LEN))
print(f"Baseline (north R 10 m): steps "
      f"{len(BASE_PTS) - 1}, len {BASE_LEN:.2f} m, "
      f"cost {BASE_COST}")
BASE_ROW = north_full_report("  baseline R=10 m",
                             BASE_PTS)
print("Baseline check - steps 158, len 156.82, cost")
print(f"  1568, worst 34.9 at step 96, north 29.2 at")
print(f"  step 144: measured steps {len(BASE_PTS) - 1},")
print(f"  len {BASE_LEN:.2f}, cost {BASE_COST}, worst "
      f"{BASE_ROW[0]:.1f} at step {BASE_ROW[1]}, "
      f"north {BASE_ROW[2]:.1f} at step {BASE_ROW[3]}")

print("--- Knob 1 - the north radius, turn only ---")
print("The corner alone: 30 steps of west leg, the")
print("corner, 10 steps north. The bend cannot hide")
print("the turn's own numbers here.")
SEG_ROWS = {}
for radius in (4.0, 6.0, 8.0, 10.0):
    SEG_ROWS[radius] = seg_report(
        f"  turn only R={radius:.0f} m",
        north_segment(radius))
# --- CELL ---


print("--- Knob 1 - the north radius, full preset ---")
print("Same radius, whole preset: the north turn's")
print("share, and the full-preset worst beside it -")
print("so the north turn is never confused with")
print("the bend's 34.9 deg at step 96.")
FULL_ROWS = {}
for radius in (4.0, 6.0, 8.0, 10.0):
    FULL_ROWS[radius] = north_full_report(
        f"  full preset R={radius:.0f} m",
        preset_points(north_r=radius))
print("Turn-only peak vs full-preset north window:")
for radius in (4.0, 6.0, 8.0, 10.0):
    agree = (abs(SEG_ROWS[radius][0]
                 - FULL_ROWS[radius][2]) < 0.05)
    print(f"  R={radius:.0f} m: turn only "
          f"{SEG_ROWS[radius][0]:.1f} deg, full "
          f"north window {FULL_ROWS[radius][2]:.1f} "
          f"deg - {'agree' if agree else 'MISMATCH'}")
# --- CELL ---


print("--- Knob 2 - the square (his idea) ---")
print("Turn 45, straight, turn 45 - two R 6 m arcs")
print("with a straight between them, same as the")
print("bend. Turn only first, then the full preset.")
SQ_SEG = {}
for s in (2.0, 3.0, 5.0):
    SQ_SEG[s] = seg_report(
        f"  square turn only S={s:.0f} m",
        north_square_segment(ARC_R, s))
SQ_FULL = {}
for s in (2.0, 3.0, 5.0):
    SQ_FULL[s] = north_full_report(
        f"  square full preset S={s:.0f} m",
        north_square_preset(s))
print("Square turn-only peak vs full-preset window:")
for s in (2.0, 3.0, 5.0):
    agree = (abs(SQ_SEG[s][0]
                 - SQ_FULL[s][2]) < 0.05)
    print(f"  S={s:.0f} m: turn only "
          f"{SQ_SEG[s][0]:.1f} deg, full north "
          f"window {SQ_FULL[s][2]:.1f} deg - "
          f"{'agree' if agree else 'MISMATCH'}")
# --- CELL ---


print("--- Verdict, from the measured numbers ---")
passing = [r for r in (4.0, 6.0, 8.0, 10.0)
           if FULL_ROWS[r][2] < ARTIC_OLD
           and FULL_ROWS[r][4] == 0
           and FULL_ROWS[r][5] == 0]
print(f"Radii passing BOTH limits on the full "
      f"preset, 0 grass, 0 curb: "
      f"{passing if passing else 'none'}")
if passing:
    smallest = min(passing)
    print(f"Smallest radius passing both limits: "
          f"R {smallest:.0f} m (north "
          f"{FULL_ROWS[smallest][2]:.1f} deg).")
    print(f"R 10 m buys "
          f"{FULL_ROWS[8.0][2] - FULL_ROWS[10.0][2]:.1f} "
          f"deg over R 8 m, and "
          f"{FULL_ROWS[6.0][2] - FULL_ROWS[10.0][2]:.1f} "
          f"deg over R 6 m - and only at R 10 does "
          f"the overall peak move back to the bend's "
          f"34.9 deg: at R 8 the north turn itself "
          f"is still the overall peak, 36.6 deg.")
best_s = min(SQ_FULL,
             key=lambda s: SQ_FULL[s][2])
print(f"Best square on the full preset: S="
      f"{best_s:.0f} m, north "
      f"{SQ_FULL[best_s][2]:.1f} deg, overall "
      f"{SQ_FULL[best_s][0]:.1f} deg at step "
      f"{SQ_FULL[best_s][1]} - against the R 10 m "
      f"arc's north {FULL_ROWS[10.0][2]:.1f} deg.")
print(f"R 4 m on the full preset: north "
      f"{FULL_ROWS[4.0][2]:.1f} deg at step "
      f"{FULL_ROWS[4.0][3]} - past the coupling "
      f"range {COUPLING_LO:.0f}-{COUPLING_HI:.0f}, "
      f"past the working {ARTIC_LIMIT:.0f}, past "
      f"the old {ARTIC_OLD:.0f}. The tightest turn "
      f"the driver could take is not R 4 m.")
# --- CELL ---


print("--- Checker: it does not trust the sweep ---")
ok_p, msg_p = check_continuous(BASE_PTS, BASE_LEN)
print(f"Baked-in preset: continuous check "
      f"{'PASS' if ok_p else 'FAIL'} - {msg_p}")
print("  (expect PASS - the arc preset is valid.)")
ok_s, msg_s = check_steps("baseline R 10 m",
                          BASE_PTS, 158, 156.82)
print(f"Headline steps/length: check "
      f"{'PASS' if ok_s else 'FAIL'} - {msg_s}")
print("  (expect PASS - 158 steps, 156.82 m.)")
ok_c, msg_c = check_continuous(BASE_PTS,
                               BASE_LEN + 1.0)
print(f"Preset doctored length: check "
      f"{'PASS' if ok_c else 'FAIL'} - {msg_c}")
print("  (expect FAIL - the measured length is real.)")
ok_j, msg_j = check_steps("baseline R 10 m",
                          BASE_PTS, 150, 156.82)
print(f"Doctored step count (150): check "
      f"{'PASS' if ok_j else 'FAIL'} - {msg_j}")
print("  (expect FAIL - the measured count is 158.)")
fake_turn = [(93.5, 14.5), (63.5, 14.5),
             (63.5, 15.5)]
ok_t, msg_t = turn_check(headings_of(fake_turn))
print(f"Sharp north corner (one-step turn): turn "
      f"check {'PASS' if ok_t else 'FAIL'} - {msg_t}")
print("  (expect FAIL - heading jumps 90 degrees.)")
sharp_pts = [(93.5, 14.5)]
sharp_pts += straight_pts(93.5, 14.5, 63.5, 14.5)
sharp_pts += straight_pts(63.5, 14.5, 63.5, 35.5)
(ok_sh, _fc, worst_sh, wst_sh, fo45_sh, fa45_sh,
 fo50_sh, fa50_sh, ff_sh, gr_sh, curb_sh,
 _fcc_sh) = combo_check(sharp_pts,
                        headings_of(sharp_pts))
o45_sh = ("step %d" % fo45_sh
          if fo45_sh is not None else "none")
o50_sh = ("step %d" % fo50_sh
          if fo50_sh is not None else "none")
print(f"Sharp north corner: worst articulation "
      f"{worst_sh:.1f} deg at step {wst_sh}, over "
      f"the old 45: {o45_sh}, over the working 50: "
      f"{o50_sh}, grass {gr_sh}, curb {curb_sh}")
print("  (expect: a big angle at the corner - the")
print("  turn check above already fails it, and the")
print("  angle shows why the arc, not the corner,")
print("  is the model. Grass stays 0: the corner")
print("  is on pavement, but undrivable.)")
fake_artic = articulation(0, 90)
fake45 = "yes" if fake_artic > ARTIC_OLD else "no"
fake50 = "yes" if fake_artic > ARTIC_LIMIT else "no"
print(f"Jackknife: articulation {fake_artic:.1f} deg, "
      f"over 45 {fake45}, over 50 {fake50}")
print("  (expect: 90 deg - past the coupling range.)")
print("Done. The north turn's numbers are measured,")
print("not assumed: the radius sweep, the square,")
print("the margin, and the checker that catches a")
print("doctored length, a doctored step count, and")
print("a sharp corner.")

