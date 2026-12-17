# FROBI map - RUN 2 + TAPE CORRECTION + STOP FIX (Nov 29, 2026)
# =====================================================
# A NEW VERSION of frobi-map-run2-tape-nov28.py - the
# tape file is NOT overwritten. The ONLY change: the
# STOP moves WEST 17 m, from (67, 45) to (50, 45).
# Everything else - frame, the taped cap, constants,
# features, machinery, judges - is the tape file's,
# unchanged.
#
# THE GROUND TRUTH (his, Nov 13, 01:32, reaffirmed
# Nov 29 when he lifted his own deferral and ordered
# the fix done now): the real STOP sits ~15-20 m
# further west in the deeper parking lot in front of
# the bays; in front of B7 is open parking, no grass.
# The fix was deferred Nov 13 ("deal with it later,
# noted") and ordered applied Nov 29: "just do it
# for now, only fix is a ground truth measure."
#
# THE VALUE INSIDE THE BAND: 17 m - the middle of
# his stated 15-20 m band. His measure is a ballpark
# (a STOP is a condition, not a point: straight, in
# line with the bay, in the open lot), and the map
# names no feature inside the band that picks one
# end over the other, so the band's middle is the
# honest single value. The STOP row does not move:
# y = 45 is the row the entry's north arc (R 10)
# delivers, one radius north of the west row
# (y = 35) - the manoeuvre is unchanged, the west
# leg runs 17 m longer. At (50, 45) the cell is
# open pavement (the run verifies: not blocked, not
# in a docked trailer), well east of the lot's west
# edge on that row, the whole combo clear of every
# feature the map carries.
#
# The run: stop-fix-run-nov29.py. The record:
# stop-fix-change-record-nov29.md.
# =====================================================
# Below this banner the file is the tape file, with
# the STOP constants, the header's STOP line, the
# picture's STOP label and the picture's filename
# carrying the new position.
#

# FROBI map - RUN 2 + TAPE CORRECTION (Nov 28, 2026)
# =====================================================
# A NEW VERSION of frobi-map-run2.py - the Run 2 file
# is NOT overwritten. The ONLY change: the grass
# patch by the car park gets the north cap his tape
# measured on the night of Nov 27-28 (the rounded
# curb curve at the east climb - the v7/v8 curve).
# Everything else - frame, constants, features,
# machinery, judges - is Run 2's, unchanged.
#
# HIS TAPE (Nov 28, 00:41-00:50, banked in the daily
# log): chord 31 ft 1 in (9.4742 m, straight edge to
# straight edge, the long horizontal one); rise
# 9 ft 5.5 in (2.8829 m) at the chord's centre (the
# centre taped at 15 ft 6.5 in - exactly half the
# chord); tie from the curve's apex (M) to the
# nearest corner (C) of the white electric
# transformer box: 105 ft 5 in (32.131 m). Radius
# from chord + rise: R = (h^2 + (c/2)^2) / (2h)
# = 5.333 m. This supersedes BOTH the photo fit
# (centre (136.1, 35.6), R 3.34 - localization v7)
# and his first taping of Nov 21 (chord 29 ft 9 in,
# rise 10 ft 2 in, R 4.87 m).
#
# PLACEMENT (the construction, stated so it can be
# checked): the box's modelled centre is (115.4,
# 11.0) (photo-grounded Nov 14; the box is not a
# raster feature in this map). C = the near corner
# = centre + 0.9 m toward the curve (the Nov 15
# estimate's centre-to-corner allowance), on the
# bearing to the v7 circle centre: C = (115.98,
# 11.69). The apex M sits on that same bearing from
# C at the taped tie: M = (136.67, 36.27). His
# chord is horizontal (east-west in this frame, the
# straights at the cap running south on both sides),
# so the chord line is y = M.y - rise = 33.39, the
# arc's centre is O = (136.67, 30.94) - inside the
# grass, as a curb cap's centre should be - and the
# chord ends are (131.93, 33.39) and (141.40, 33.39).
# The corrected grass = Run 2's rectangle UNION the
# taped arc segment (inside the circle, at or north
# of the chord line) UNION the band between the
# chord ends from the rectangle's top edge (y = 31)
# up to the chord line (the cap's shoulders, where
# the straights run south - drawn vertical, the
# neutral join; the tape certifies the cap, the
# band is the stated join to the surveyed
# rectangle). The full derivation, the residuals
# and the planner comparison are in
# tape-correction-build-note-nov28.md.
#
# FROBI map - RUN 2 (his locations) - the corrected yard
# =====================================================
# The working model map rebuilt from the resurvey
# proposal v6 (resurvey/resurvey-proposal-nov13.md,
# map-proposed-nov13-v6.png). Run 2 of his three-run
# plan (Nov 13): Run 1 = the original build, kept
# untouched; Run 2 = HIS locations on the corrected
# yard; Run 3 = postponed.
#
# Governing principle (his, Nov 13, 16:10): "Use the
# information from the first build to guide this
# build. All we did was correct the yard so it should
# work." So the constants, the cost model, the trailer
# model and the judges are Run 1's, copied faithfully
# from planner-comparison-combo/planner-comparison-
# combo.py. The ONLY new input is the corrected yard.
#
# THE FLAW THIS FIXES: Run 1's map listed six pavement
# blocks and made everything else grass by default,
# on a 226 x 83 rectangle. The photo shows ONE open
# paved lot, a trapezoid. Here the lot INTERIOR IS
# PAVEMENT by default; grass exists only where it was
# measured: the entrance island oval, the car-park
# patch, and everything outside the lot boundary
# (including the berm north of the fence).
#
# FRAME: the same model frame as Run 1 - his orange
# B7 dot is (63, 1), x east along the bays, y north
# from the dock face. The array is taller (226 x 95):
# the true north edge, with the entrance corridor on
# it, rises past the old rectangle's 83 rows at the
# west end. The extra rows are all berm/outside -
# no route uses them. Coordinates are unchanged.
#
# POSITIONS (all from the v6 proposal, his marks):
#   START (92.5, 65.7) - his white circle at the gate
#   GATE  (96, 67)     - on the drive at B (booth)
#   fence ends at the gate foot (95.1, 64.0); the
#   fence jogs along the road's north edge to the NE
#   corner (155, 51); entrance corridor 8.2 m wide
#   (27 ft, his build-up) with the 2-ft median at the
#   gate. The gate is retracted open (the scenario),
#   so the step-up at the gate is not rasterized as a
#   wall; the fence that IS rasterized is the west
#   segment and the jog line, with the mouth open at
#   the gate. East of the gate the lot-edge line is
#   a pavement seam inside the jogged fence, not a
#   wall - the corridor and the lot are one paved
#   surface inside the fence, as the photo scans show.
#   The median (0.61 m wide, ~8 m drawn at the gate)
#   is drawn on the picture but not rasterized as
#   blocked cells - sub-cell width, like Run 1's curb.
#   Island: the oval, centre (91.0, 57.8), 20 x 10 m,
#   long axis parallel to the fence line/drive, as
#   drawn in v6. GRASS - hard no-drive.
#   PC (parked combo) centre (95, 49), the 20.65 m
#   combo parallel to the dock face.
#   STOP (50, 45). B7 (63, 1) on the dock face; the
#   face runs (30, 0) to (104, 6), the building south
#   of it (continuing south-east off the photo).
#   Five docked trailers east of B7 at face-x 75.6 /
#   83.2 / 90.6 / 97.5 / 103.5 - 16.15 x 2.6 m,
#   perpendicular to the face. B7's bay open, with a
#   bay notch (face-x 61-65) carved in the face so
#   the back-up can enter it, as Run 1 kept B7 open.
#   Staging row centres (155, 38/42/46), parallel to
#   the face. Dropped row near the west end at about
#   (13, 15), (19, 12), (23, 13), (27, 8), (29, 11),
#   pointing north (proposal (e)).
#   Lot boundary (fitted straight segments, v2
#   corrections): (24, 79) -> (155, 51) -> (170, 48)
#   -> (165, 32) -> (134, 18) -> (104, 6) -> (30, 0)
#   -> (10, 2) -> (8, 22) -> back to (24, 79). The
#   west end is the proposal's dashed placeholder.
#
# A cell is in a shape when its CENTRE is - the same
# convention Run 1's point_blocked uses (floor of the
# point). Rasterized at 1-m cells.
import math
import heapq

# --- Run 1 constants, unchanged ---
YARD_WIDTH = 226
YARD_HEIGHT = 95   # see header: the corrected north
                   # edge needs the taller frame
START = (92, 65)   # cell of START (92.5, 65.7)
START_PT = (92.5, 65.7)
GATE_PT = (96.0, 67.0)
STOP_CELL = (50, 45)
STOP_PT = (50.0, 45.0)
B7 = (63, 1)       # the open bay, on the dock face
B7_PT = (63.0, 1.0)
MIN_STRAIGHT = 10  # radius rule: straights per arc
TRACTOR_LEN = 6.0
TRACTOR_WID = 2.6
OVERLAP = 1.5      # trailer front onto the tractor
TRAILER_LEN = 16.15
TRAILER_WID = 2.6
COMBO_LEN = 20.65  # 6 + 16.15 - 1.5
ARTIC_LIMIT = 50.0   # the working limit, his call
ARTIC_OLD = 45.0     # the old limit, kept visible
COUPLING_LO = 45.0   # fifth wheels allow 45-60 deg
COUPLING_HI = 60.0
ARC_R = 6.0          # the preset's corner arcs
BOT_R = 10.0         # the bottom arc radius, m
NORTH_R = 10.0       # the north turn's radius, m
BEND_STRAIGHT = 5.0  # the square's straight, m
CURB_W = 0.15        # curb width, m - a choice

# --- Corrected-yard geometry ---
FENCE_A = (24.0, 79.0)        # fence / lot edge,
FENCE_B = (155.0, 51.0)       # y = 84 - 0.21x
GATE_FOOT = (95.1, 64.0)      # the fence ends here
FACE_A = (30.0, 0.0)          # dock face, west end
FACE_B = (104.0, 6.0)         # dock face, north corner
LOT_POLY = [(24.0, 79.0), (155.0, 51.0), (170.0, 48.0),
            (165.0, 32.0), (134.0, 18.0), (104.0, 6.0),
            (30.0, 0.0), (10.0, 2.0), (8.0, 22.0)]
ISLAND_C = (91.0, 57.8)       # the oval, his v6 spot
ISLAND_A = 10.0               # semi-axis, m (20 long)
ISLAND_B = 5.0                # semi-axis, m (10 wide)
PATCH = (133.0, 21.0, 147.0, 31.0)  # grass by car park
# --- Tape correction (Nov 28): the cap on the patch ---
BOX_CENTRE = (115.4, 11.0)    # photo-grounded Nov 14;
                              # placement only, not a
                              # raster feature
BOX_CORNER = (115.98, 11.69)  # C: centre + 0.9 m toward
                              # the curve (Nov 15 rule)
CAP_APEX = (136.67, 36.27)    # M: C + the taped tie
                              # (32.131 m) on the model's
                              # bearing to the curve
CAP_R = 5.333                 # from chord 9.4742 m +
                              # rise 2.8829 m (his tape)
CAP_O = (136.67, 30.94)       # the arc's centre:
                              # apex - R, due south
CAP_CHORD_Y = 33.39           # apex.y - rise (2.8829)
CAP_END_W = 131.93            # apex.x - chord/2
CAP_END_E = 141.40            # apex.x + chord/2
PC_CENTRE = (95.0, 49.0)
STOP = STOP_CELL


def _unit(dx, dy):
    n = math.hypot(dx, dy)
    return dx / n, dy / n


# Face direction (east along the bays) and its normal
FACE_DIR = _unit(FACE_B[0] - FACE_A[0],
                 FACE_B[1] - FACE_A[1])
FACE_N = (-FACE_DIR[1], FACE_DIR[0])   # pointing north
# Fence direction (west to east) and its north normal
FENCE_DIR = _unit(FENCE_B[0] - FENCE_A[0],
                  FENCE_B[1] - FENCE_A[1])
FENCE_N = (-FENCE_DIR[1], FENCE_DIR[0])


def _in_poly(x, y, poly):
    """Ray casting: is the point inside the polygon?"""
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xin = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xin:
                inside = not inside
    return inside


def _seg_dist(px, py, ax, ay, bx, by):
    """Distance from a point to a segment."""
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    if length2 == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / length2
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (ax + t * dx),
                      py - (ay + t * dy))


def _rect_cells(cx, cy, ux, uy, hl, hw):
    """Cells whose centres fall in a rotated rectangle:
    centre (cx, cy), axis (ux, uy), half-length hl,
    half-width hw."""
    cells = set()
    r = hl + hw + 1.0
    for gx in range(int(cx - r), int(cx + r) + 1):
        for gy in range(int(cy - r), int(cy + r) + 1):
            px, py = gx + 0.5, gy + 0.5
            du = (px - cx) * ux + (py - cy) * uy
            dv = (px - cx) * (-uy) + (py - cy) * ux
            if abs(du) <= hl and abs(dv) <= hw:
                cells.add((gx, gy))
    return cells


def _face_point(face_x):
    """The point on the dock face at face-x."""
    t = (face_x - FACE_A[0]) / (FACE_B[0] - FACE_A[0])
    return (FACE_A[0] + t * (FACE_B[0] - FACE_A[0]),
            FACE_A[1] + t * (FACE_B[1] - FACE_A[1]))


def lot_cells():
    """The lot polygon's cells (centres inside)."""
    cells = set()
    for gx in range(YARD_WIDTH):
        for gy in range(YARD_HEIGHT):
            if _in_poly(gx + 0.5, gy + 0.5, LOT_POLY):
                cells.add((gx, gy))
    return cells


def band_cells():
    """The road band north of the fence line: 7.0 m
    wide west of the gate foot (the approach road,
    v2's figure), the 8.2 m entrance corridor east
    of it (his 27 ft). Perpendicular distance from
    the fence line between 0 and the width, and the
    projection inside the fence's run."""
    cells = set()
    ax, ay = FENCE_A
    bx, by = FENCE_B
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    for gx in range(YARD_WIDTH):
        for gy in range(YARD_HEIGHT):
            px, py = gx + 0.5, gy + 0.5
            t = ((px - ax) * dx + (py - ay) * dy) \
                / length2
            if t < 0.0 or t > 1.0:
                continue
            dist = (px - ax) * FENCE_N[0] \
                + (py - ay) * FENCE_N[1]
            along = t * math.sqrt(length2)
            width = 7.0 if (ax + t * dx) < GATE_FOOT[0] \
                else 8.2
            if 0.0 <= dist <= width:
                cells.add((gx, gy))
    return cells


def island_cells():
    """The grass island: the oval at (91.0, 57.8),
    20 x 10 m, long axis parallel to the fence line
    (the drive), as drawn in v6. A cell is in when
    its centre is in the ellipse."""
    cells = set()
    ux, uy = FENCE_DIR
    vx, vy = -uy, ux
    cx, cy = ISLAND_C
    for gx in range(int(cx - 13), int(cx + 13) + 1):
        for gy in range(int(cy - 13), int(cy + 13) + 1):
            px, py = gx + 0.5 - cx, gy + 0.5 - cy
            du = px * ux + py * uy
            dv = px * vx + py * vy
            if (du / ISLAND_A) ** 2 \
                    + (dv / ISLAND_B) ** 2 <= 1.0:
                cells.add((gx, gy))
    return cells


def island_value(x, y):
    """The ellipse value at a point: <= 1 is inside."""
    ux, uy = FENCE_DIR
    vx, vy = -uy, ux
    px, py = x - ISLAND_C[0], y - ISLAND_C[1]
    du = px * ux + py * uy
    dv = px * vx + py * vy
    return (du / ISLAND_A) ** 2 + (dv / ISLAND_B) ** 2


def patch_cells():
    """The grass patch by the car park: Run 2's
    rectangle (x 133-147, y 21-31) UNION the taped
    cap (Nov 28): the arc segment of the circle
    (CAP_O, CAP_R) at or north of the chord line,
    plus the band between the chord ends from the
    rectangle's top edge up to the chord line."""
    cells = set()
    for gx in range(YARD_WIDTH):
        for gy in range(YARD_HEIGHT):
            px, py = gx + 0.5, gy + 0.5
            if PATCH[0] <= px <= PATCH[2] and \
                    PATCH[1] <= py <= PATCH[3]:
                cells.add((gx, gy))
                continue
            dx = px - CAP_O[0]
            dy = py - CAP_O[1]
            if py >= CAP_CHORD_Y and \
                    dx * dx + dy * dy <= CAP_R ** 2:
                cells.add((gx, gy))
                continue
            if CAP_END_W <= px <= CAP_END_E and \
                    PATCH[3] < py < CAP_CHORD_Y:
                cells.add((gx, gy))
    return cells


def building_cells():
    """The warehouse: south of the dock face line,
    from the west corner east (continuing south-east
    off the photo), minus the B7 bay notch (face-x
    61-65, up to 2.5 m south of the face) - the open
    bay the back-up enters, as Run 1 kept B7 open."""
    cells = set()
    for gx in range(YARD_WIDTH):
        for gy in range(YARD_HEIGHT):
            px, py = gx + 0.5, gy + 0.5
            du = (px - FACE_A[0]) * FACE_DIR[0] \
                + (py - FACE_A[1]) * FACE_DIR[1]
            dv = (px - FACE_A[0]) * FACE_N[0] \
                + (py - FACE_A[1]) * FACE_N[1]
            if dv >= 0.0:
                continue          # north of the face
            if du < -2.0:
                continue          # west of the corner
            face_x = FACE_A[0] + du
            if 61.0 <= face_x <= 65.0 and dv >= -2.5:
                continue          # the B7 bay notch
            cells.add((gx, gy))
    return cells


def docked_trailer_cells():
    """The five docked trailers east of B7: base on
    the face at face-x 75.6 / 83.2 / 90.6 / 97.5 /
    103.5, 16.15 m out from the face, 2.6 m wide,
    perpendicular to the face. Keeps each trailer's
    cell set separate so its raster can be measured.
    Produces: a list of (face_x, cells)."""
    out = []
    for fx in (75.6, 83.2, 90.6, 97.5, 103.5):
        bx, by = _face_point(fx)
        cx = bx + FACE_N[0] * (TRAILER_LEN / 2.0)
        cy = by + FACE_N[1] * (TRAILER_LEN / 2.0)
        cells = _rect_cells(cx, cy, FACE_N[0], FACE_N[1],
                            TRAILER_LEN / 2.0,
                            TRAILER_WID / 2.0)
        out.append((fx, cells))
    return out


def staging_cells():
    """The east staging row: centres (155, 38/42/46),
    16.15 x 2.6 m, parallel to the dock face."""
    cells = set()
    for cy in (38.0, 42.0, 46.0):
        cells |= _rect_cells(155.0, cy, FACE_DIR[0],
                             FACE_DIR[1],
                             TRAILER_LEN / 2.0,
                             TRAILER_WID / 2.0)
    return cells


def dropped_cells():
    """The dropped-trailer row at the west end,
    pointing north: centres about (13, 15), (19, 12),
    (23, 13), (27, 8), (29, 11) (proposal (e))."""
    cells = set()
    for cx, cy in ((13, 15), (19, 12), (23, 13),
                   (27, 8), (29, 11)):
        cells |= _rect_cells(float(cx), float(cy),
                             0.0, 1.0,
                             TRAILER_LEN / 2.0,
                             TRAILER_WID / 2.0)
    return cells


def trailer_cells():
    """All parked trailers: docked, staging, dropped."""
    cells = set()
    for _, tcells in docked_trailer_cells():
        cells |= tcells
    cells |= staging_cells()
    cells |= dropped_cells()
    return cells


def pc_parked():
    """PC parked on the bend: the 20.65 m combo at
    (95, 49), parallel to the dock face."""
    return _rect_cells(PC_CENTRE[0], PC_CENTRE[1],
                       FACE_DIR[0], FACE_DIR[1],
                       COMBO_LEN / 2.0, TRAILER_WID / 2.0)


def fence_cells():
    """The fence as a wall: the west segment (24, 79)
    to the gate foot (95.1, 64.0), with the entrance
    mouth left open within 4 m of the gate foot; and
    the jog line - the fence stepped up 8.2 m north
    of the lot-edge line from the gate to the NE
    corner, hooking back down to (155, 51). The
    lot-edge line east of the gate is a pavement
    seam, not a wall (see header)."""
    cells = set()
    mouth = 4.0
    gx0, gy0 = GATE_FOOT
    jx0 = gx0 + FENCE_N[0] * 8.2
    jy0 = gy0 + FENCE_N[1] * 8.2
    for gx in range(YARD_WIDTH):
        for gy in range(YARD_HEIGHT):
            px, py = gx + 0.5, gy + 0.5
            d_west = _seg_dist(px, py, FENCE_A[0],
                               FENCE_A[1], gx0, gy0)
            d_gate = math.hypot(px - gx0, py - gy0)
            if d_west <= 0.55 and d_gate > mouth:
                cells.add((gx, gy))
                continue
            d_jog = _seg_dist(px, py, jx0, jy0,
                              FENCE_B[0] + FENCE_N[0] * 8.2,
                              FENCE_B[1] + FENCE_N[1] * 8.2)
            d_hook = _seg_dist(px, py,
                               FENCE_B[0] + FENCE_N[0] * 8.2,
                               FENCE_B[1] + FENCE_N[1] * 8.2,
                               FENCE_B[0], FENCE_B[1])
            if d_jog <= 0.55 or d_hook <= 0.55:
                cells.add((gx, gy))
    return cells


def median_segment():
    """The concrete median at the gate: 2 ft (0.61 m)
    wide, centred in the corridor at the gate, about
    8 m long as drawn in v6. Drawn, not rasterized -
    see the header."""
    cx = GATE_FOOT[0] + FENCE_N[0] * 4.1
    cy = GATE_FOOT[1] + FENCE_N[1] * 4.1
    dx, dy = FENCE_DIR
    return ((cx - dx * 4.0, cy - dy * 4.0),
            (cx + dx * 4.0, cy + dy * 4.0))


def bay_cells():
    """The B7 bay notch: face-x 61-65, up to 2.5 m
    south of the face line. It sits south of the
    lot polygon's face edge, so it is added to the
    pavement on its own - the back-up drives into
    it, as Run 1 kept B7's cell open."""
    cells = set()
    for gx in range(YARD_WIDTH):
        for gy in range(YARD_HEIGHT):
            px, py = gx + 0.5, gy + 0.5
            du = (px - FACE_A[0]) * FACE_DIR[0] \
                + (py - FACE_A[1]) * FACE_DIR[1]
            dv = (px - FACE_A[0]) * FACE_N[0] \
                + (py - FACE_A[1]) * FACE_N[1]
            face_x = FACE_A[0] + du
            if 61.0 <= face_x <= 65.0 and \
                    -2.5 <= dv <= 0.0:
                cells.add((gx, gy))
    return cells


LOT = lot_cells()
BAND = band_cells()
ISLAND = island_cells()
PATCHC = patch_cells()
BUILDING = building_cells()
TRAILERS = trailer_cells()
PC = pc_parked()
FENCE = fence_cells()
BAY = bay_cells()

# The drivable surface: the lot, the road band and
# the B7 bay. The flaw fix: pavement is the DEFAULT
# inside the boundary - grass is only what was
# measured.
PAVEMENT = LOT | BAND | BAY
HARD = BUILDING | TRAILERS | PC | FENCE


def blocked_cells():
    """The no-drive set: everything not pavement,
    plus the measured grass inside the boundary
    (the island, the car-park patch), plus every
    hard obstacle. B7 is kept open - it is the bay,
    not a wall."""
    blocked = set()
    for gy in range(YARD_HEIGHT):
        for gx in range(YARD_WIDTH):
            if (gx, gy) not in PAVEMENT:
                blocked.add((gx, gy))
    blocked |= ISLAND
    blocked |= PATCHC
    blocked |= HARD
    blocked.discard(B7)
    return blocked


BLOCKED = blocked_cells()

# Grass only: the no-drive cells that are not a hard
# obstacle - the pavement/grass edge the curb check
# measures against (outside the boundary, the berm,
# the island, the patch). Same definition as Run 1.
GRASS = BLOCKED - HARD


# --- Run 1 machinery, copied faithfully ---
# (get_distance, the planners' pricing, the segment
# test, the judges: headings, corners, footprint,
# turn, fold, the trailer model, the checker.
# Only the map constants and the hard-obstacle sets
# differ - the map is the only new input.)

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


def astar_paved(blocked, start, goal):
    """A* on the grid, eight moves, straight 10,
    diagonal 14, the guess GetDistance only.
    Run 1's planner 1, unchanged.
    Produces: (path, total cost), or (None, None)."""
    width = YARD_WIDTH
    height = YARD_HEIGHT
    moves = [(1, 1), (1, 0), (0, 1),
             (-1, 1), (1, -1), (-1, 0),
             (0, -1), (-1, -1)]
    open_list = []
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
    return None, None


def price_path(path):
    """Adds up GetDistance for every step."""
    total = 0
    for i in range(1, len(path)):
        total += get_distance(path[i - 1], path[i])
    return total


def segment_free(a, b):
    """Walks the segment in 0.1 steps and checks
    every sample point sits on pavement.
    Run 1's test, unchanged."""
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    dist = math.hypot(dx, dy)
    steps = max(1, int(dist / 0.1) + 1)
    for i in range(steps + 1):
        t = i / steps
        if point_blocked(a[0] + dx * t, a[1] + dy * t):
            return False
    return True


def headings_of(path):
    """The heading the route took INTO each cell,
    in degrees - east is 0, north is 90. The first
    cell takes the first step's heading.
    Run 1's, unchanged."""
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
    """The four corners of a rectangle, pulled 0.05
    toward the centre. Run 1's, unchanged."""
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
    """Distance from a point to an axis rectangle -
    0 if inside. Run 1's, unchanged."""
    dx = max(s_x - px, 0.0, px - e_x)
    dy = max(s_y - py, 0.0, py - e_y)
    return math.hypot(dx, dy)


def edge_distance(x, y):
    """The signed distance to the nearest grass
    edge, measured to the nearest grass cell in the
    3x3 cells around the point, widening the scan.
    Positive: on grass. Negative: on pavement, that
    far from it. Run 1's, unchanged (the GRASS set
    is Run 2's measured grass)."""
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
    """Checks every 6 x 2.6 rectangle corner. STRICT:
    every corner must sit on pavement. A corner on
    grass, on a hard obstacle, or outside the yard
    is a fail, and the first one is named. A corner
    within one curb width (0.15 m) of the pavement
    edge rides the curb - a fail too.
    Run 1's judge, with Run 2's hard set.
    Produces: (ok, first_checked, first_fail,
    grass_corners, worst_step, worst_count,
    curb_contacts, first_curb)."""
    hard = HARD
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
    """No heading changes by more than 45 degrees in
    one step. Run 1's, unchanged."""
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
    """Adds up the heading change over every window
    of 5 steps; 90 degrees inside 5 steps is a fold.
    Run 1's, unchanged."""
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


def arc_lengths(points):
    """The distance of each point from the start,
    along the route. Run 1's, unchanged."""
    out = [0.0]
    for i in range(1, len(points)):
        out.append(out[-1] + math.hypot(
            points[i][0] - points[i - 1][0],
            points[i][1] - points[i - 1][1]))
    return out


def point_at_arc(points, arcs, s):
    """The point that far along the route, and its
    heading. Run 1's, unchanged."""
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
    """The trailer centre rides the route a lag
    behind the tractor: lag = OVERLAP + trailer
    half-length = 9.575 m. The trailer heading
    points from its centre toward the hitch.
    Run 1's model, unchanged.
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
    """The angle between the tractor and trailer
    headings, folded to 0-180. Run 1's, unchanged."""
    d = abs(tractor_head - trailer_head) % 360.0
    if d > 180.0:
        d = 360.0 - d
    return d


def combo_check(points, headings,
                trailer_len=TRAILER_LEN):
    """Follows the trailer along the route: measures
    the articulation at every step and checks every
    trailer corner sits on pavement. Grass is the
    HARD fail. The angle is reported against the
    working limit (50) and the old one (45).
    Run 1's judge, with Run 2's hard set.
    Produces: (ok, first_checked_step, worst_angle,
    worst_step, first_over_45_step, first_over_45,
    first_over_50_step, first_over_50, first_fail,
    grass_corners, curb_contacts, first_curb)."""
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
    hard = HARD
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


def check_route(blocked, path, start, goal, reported):
    """The checker for a grid route: starts/ends
    right, every step is one legal move on pavement,
    and the total adds up. Run 1's, unchanged.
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


def check_continuous(path, reported_len, start_pt,
                     end_pt):
    """The checker for a continuous route: starts
    and ends at the given points, every segment is
    clear of blocked cells (sampled every 0.1 m),
    and the length adds up. Run 1's checker, with
    the endpoints passed in - Run 1's copy hard-coded
    its own START and STOP; each Run 2 route is
    checked against its own endpoints.
    Produces: (True, 'OK') or (False, reason)."""
    if not path:
        return False, "no route to check"
    if math.hypot(path[0][0] - start_pt[0],
                  path[0][1] - start_pt[1]) > 0.01:
        return False, "does not start at the start"
    if math.hypot(path[-1][0] - end_pt[0],
                  path[-1][1] - end_pt[1]) > 0.01:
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


def arc_points(cx, cy, r, a0, a1, step=1.0):
    """Walks an arc from a0 to a1, one point per
    ~1 m step. Run 1's builder, unchanged."""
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
    """Walks a straight run in ~1-m steps.
    Run 1's builder, unchanged."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    n = max(1, int(round(length / step)))
    return [(x0 + dx * k / n, y0 + dy * k / n)
            for k in range(1, n + 1)]


def preset_length(path_pts):
    """Adds up the straight-line length between
    points. Run 1's, unchanged."""
    total = 0.0
    for i in range(1, len(path_pts)):
        total += math.hypot(
            path_pts[i][0] - path_pts[i - 1][0],
            path_pts[i][1] - path_pts[i - 1][1])
    return total


# --- The picture of the working map ---
def render(path_png):
    """Draws the corrected working map: the raster
    classes, the fence and jog, the median, and the
    named features."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    cls = np.zeros((YARD_HEIGHT, YARD_WIDTH), dtype=int)
    # 0 grass (outside / berm / measured grass)
    for (gx, gy) in PAVEMENT:
        if 0 <= gx < YARD_WIDTH and 0 <= gy < YARD_HEIGHT:
            cls[gy, gx] = 1          # pavement
    for (gx, gy) in BUILDING:
        if 0 <= gx < YARD_WIDTH and 0 <= gy < YARD_HEIGHT:
            cls[gy, gx] = 2          # building
    for (gx, gy) in TRAILERS:
        if 0 <= gx < YARD_WIDTH and 0 <= gy < YARD_HEIGHT:
            cls[gy, gx] = 3          # parked trailer
    for (gx, gy) in PC:
        if 0 <= gx < YARD_WIDTH and 0 <= gy < YARD_HEIGHT:
            cls[gy, gx] = 4          # PC
    for (gx, gy) in ISLAND:
        if 0 <= gx < YARD_WIDTH and 0 <= gy < YARD_HEIGHT:
            cls[gy, gx] = 5          # island grass
    for (gx, gy) in FENCE:
        if 0 <= gx < YARD_WIDTH and 0 <= gy < YARD_HEIGHT:
            cls[gy, gx] = 6          # fence
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([
        "#8fd07a",   # 0 grass
        "#eadfc6",   # 1 pavement
        "#5a5a5a",   # 2 building
        "#e8862e",   # 3 parked trailer
        "#8e44ad",   # 4 PC
        "#57ab3f",   # 5 island grass (darker)
        "#111111",   # 6 fence
    ])
    fig, ax = plt.subplots(figsize=(16, 7.5))
    ax.imshow(cls, origin="lower", cmap=cmap, vmin=0,
              vmax=6, interpolation="nearest",
              extent=(0, YARD_WIDTH, 0, YARD_HEIGHT),
              aspect="equal")
    for gx in range(0, YARD_WIDTH + 1, 10):
        ax.axvline(gx, color="white", lw=0.3, alpha=0.5)
    for gy in range(0, YARD_HEIGHT + 1, 10):
        ax.axhline(gy, color="white", lw=0.3, alpha=0.5)
    # The fence line, the jog line, the face
    ax.plot([FENCE_A[0], GATE_FOOT[0]],
            [FENCE_A[1], GATE_FOOT[1]], "k-", lw=1.6)
    j0 = (GATE_FOOT[0] + FENCE_N[0] * 8.2,
          GATE_FOOT[1] + FENCE_N[1] * 8.2)
    j1 = (FENCE_B[0] + FENCE_N[0] * 8.2,
          FENCE_B[1] + FENCE_N[1] * 8.2)
    ax.plot([j0[0], j1[0], FENCE_B[0]],
            [j0[1], j1[1], FENCE_B[1]], "k-", lw=1.6)
    ax.plot([FACE_A[0], FACE_B[0]], [FACE_A[1], FACE_B[1]],
            color="#333333", lw=1.6)
    (mx0, my0), (mx1, my1) = median_segment()
    ax.plot([mx0, mx1], [my0, my1], color="#b03a2e",
            lw=2.5)
    ax.plot(*GATE_PT, marker="s", color="#1e8449",
            markersize=9)
    ax.plot(*START_PT, marker="s", color="white",
            markeredgecolor="black", markersize=9)
    ax.plot(*STOP_PT, marker="o", color="#d4ac0d",
            markeredgecolor="black", markersize=10)
    ax.plot(*B7_PT, marker="*", color="red", markersize=16)
    labels = [
        (GATE_PT, "GATE (96, 67)"),
        (START_PT, "START (92.5, 65.7)"),
        (STOP_PT, "STOP (50, 45)"),
        (B7_PT, "B7 (63, 1)"),
        (ISLAND_C, "grass island"),
        (PC_CENTRE, "PC (95, 49)"),
        ((140, 62), "entrance corridor 8.2 m"),
        ((30, 55), "road along the fence"),
        ((155, 43), "staging row"),
        ((21, 12), "dropped row"),
        ((90, 10), "open lot - pavement"),
        ((120, 2), "building"),
    ]
    for (lx, ly), txt in labels:
        ax.annotate(txt, (lx, ly), fontsize=8,
                    xytext=(4, 4), textcoords="offset points",
                    bbox=dict(facecolor="white", alpha=0.75,
                              edgecolor="none", pad=1))
    ax.annotate("median (drawn)", (mx0, my0), fontsize=7,
                xytext=(2, 3), textcoords="offset points",
                bbox=dict(facecolor="white", alpha=0.75,
                          edgecolor="none", pad=1))
    ax.set_xlim(0, YARD_WIDTH)
    ax.set_ylim(0, YARD_HEIGHT)
    ax.set_xlabel("x - metres east along the bays")
    ax.set_ylabel("y - metres north from the dock face")
    ax.set_title("FROBI yard - the WORKING map, Run 2 "
                 "+ tape correction Nov 28\n"
                 "pavement is the default inside the "
                 "boundary; grass only where measured")
    fig.tight_layout()
    fig.savefig(path_png, dpi=110)
    plt.close(fig)


def verify():
    """The map checks the task names, printed plain."""
    print("=== Run 2 map verification ===")
    # START cell: pavement, inside the corridor
    sx, sy = START_PT
    dist = (sx - FENCE_A[0]) * FENCE_N[0] \
        + (sy - FENCE_A[1]) * FENCE_N[1]
    print(f"START cell {START}: blocked = "
          f"{START in BLOCKED} (expect False); START "
          f"point is {dist:.2f} m north of the fence "
          f"line - inside the 8.2 m corridor: "
          f"{0.0 <= dist <= 8.2}")
    # The island raster
    xs = [c[0] for c in ISLAND]
    ys = [c[1] for c in ISLAND]
    print(f"Island: {len(ISLAND)} grass cells, x "
          f"{min(xs)}-{max(xs)}, y {min(ys)}-{max(ys)} "
          f"(the 20 x 10 m oval at (91.0, 57.8) "
          f"projects to about 19.7 x 10.6 m); centre "
          f"cell (91, 57) is island: "
          f"{(91, 57) in ISLAND}; island cells shared "
          f"with PC: {len(ISLAND & PC)} (expect 0)")
    # STOP: pavement, clear of the docked trailers
    docked = set()
    for _, tcells in docked_trailer_cells():
        docked |= tcells
    print(f"STOP cell {STOP_CELL}: blocked = "
          f"{STOP_CELL in BLOCKED} (expect False); in "
          f"a docked trailer: {STOP_CELL in docked} "
          f"(expect False)")
    # Each docked trailer's rasterized length
    for fx, tcells in docked_trailer_cells():
        projs = []
        for (gx, gy) in tcells:
            px, py = gx + 0.5, gy + 0.5
            projs.append((px - FACE_A[0]) * FACE_N[0]
                         + (py - FACE_A[1]) * FACE_N[1])
        span = max(projs) - min(projs) + 1.0
        print(f"Docked trailer at face-x {fx}: "
              f"{len(tcells)} cells, raster length "
              f"about {span:.1f} m (drawn 16.15 m)")
    # B7's column and the back-up line, STOP to face
    col_bad = [y for y in range(2, 46)
               if (63, y) in BLOCKED]
    print(f"B7 column x=63, y 2-45: blocked cells "
          f"{col_bad} (expect none)")


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    render(os.path.join(here, "frobi-map-run2-stopfix-nov29.png"))
    verify()
    print("Map drawn: frobi-map-run2-stopfix-nov29.png")
