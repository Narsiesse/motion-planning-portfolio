# Planner comparison - combo
# Yard A: a food distribution yard known to the driver.
# The WHOLE yard, 226 x 83 m, 1-m cells. TO SCALE.
# NO quadrant limit any more (Nov 12, his ground truth).
# B7 is approximate, not to scale - do not over-claim
# precision. The photo is the truth; the grid is the model.
#
# SCALE: same 1-m yard as the tractor file. Tractor
# 6 x 2.6 m; trailer 53 ft = 16.15 x 2.6 m; OVERLAP
# 1.5 m (his ballpark: the trailer front sits about
# 1/4 of the 6-m tractor onto it); combo 6 + 16.15 -
# 1.5 = 20.65 m, about 21 m. Enter lane 4 m - the
# truck is 2.6 m plus about 2 ft each side, his
# figure. PC 22 m long, 1 m clear of the lane edge
# (a model guess). Grass is no-drive here. The fence
# is the yard boundary: west edge x = 0 (except the
# gate, y 34-37) and north edge y = 82 - a MODEL
# GUESS, he checks it. STOP (63, 35) is on the gate
# road, north of B7's column - a MODEL GUESS too.
#
# THE EXPANSION (his, Nov 12, new ground truth): the
# combo can go further ahead into the parking space
# in front of B7 - usually no trailers parked in
# front of the bay doors path - up almost to the
# fenced area by the pathway in. The main obstacle
# there is the grass combos drive around. The combo
# does a semi-circle turn in the open space way ahead
# of the bay doors, straightens out, then backs into
# a bay. He sees this regularly. So the grid covers
# the whole yard now - no quadrant limit. The tractor
# file holds the full expansion story.
#
# STANDING RULE (his, Nov 9): read the exercise first.
# Draw the truck as a rectangle at the start, with an
# arrow for the direction. Check the facing matches
# the direction of travel. Run the code and check the
# numbers before you send it. If I catch an error,
# fix it once and stop.
#
# Stage 1 (the tractor file) used the tractor only -
# so the trailer never mixed with the planner. Stage
# 2 is the same yard, same start, same goal, same
# planners - for the tractor AND the trailer, forward
# first, as his instruction said. The gap is kept
# clean: the planners still move the tractor; the
# trailer is a judge, it follows and gets checked,
# not planned. This file is Stage 2. Read the
# tractor file first.
#
# THE TRAILER MODEL. The trailer is a 16.15 x 2.6 m
# rectangle behind the tractor. It does not get
# planned; it follows the route the tractor takes.
# The hitch is 1.5 m behind the tractor's centre -
# because the trailer front sits 1.5 m onto the
# tractor, as he said. The trailer's centre rides the
# route 9.575 m behind the tractor's centre: 1.5 m
# (hitch behind the tractor's centre) + 8.075 m
# (half the 16.15-m trailer). The trailer's heading
# is the direction from its centre toward the hitch.
# Articulation is the angle between the tractor's
# heading and the trailer's heading. It is a MEASURED
# number, reported on every route. The working limit
# is 50 degrees (his call, Nov 12 - raised from 45).
# 50 is the line we judge against, NOT a wall. The
# articulation CAN go past 50 if the turn has to -
# the model reports the measured angle as it is; it
# does not clamp it or forbid it. PASS/FAIL is a
# judgment against the line, not a wall the model
# refuses to cross.
# The old 45 is kept VISIBLE: the swing measured
# 47.5 degrees, which FAILED 45 and PASSES 50 -
# showing it is the point, it shows the thinking.
# The real reference is the coupling range: fifth
# wheels allow about 45-60 degrees of horizontal
# swing (checked Nov 12); above 45-60 the
# loss-of-control risk climbs sharply, and a
# jackknife past about 15 degrees is almost
# impossible to recover. Trailers DO go past 45
# degrees in turns at low speed in a yard - normal
# turning, not a failure. In worse weather (wet,
# slippery) a big fold is riskier - a jackknife
# develops fast and is hard to recover - so drivers
# keep the fold smaller. The HARD fail is the grass:
# the trailer's corners on grass, a hard obstacle,
# or outside the yard FAIL, no matter the angle. If
# the model shows the trailer on grass, the flaw is
# in the code, the plan, the build, or the combo
# criteria - not the driving.
# The trailer corners are checked like the tractor's
# - every corner on pavement, no grass, no hard
# obstacle, no outside the yard, at every step the
# trailer has entered. That is the driver's rule:
# the whole truck fits, the whole time.
# The gap (his, Nov 12): about 5-6 ft from the back
# of the cab to the reefer motor face (matches his
# Nov 8, about 6 ft to the reefer). The gap is
# ADJUSTABLE - a sliding fifth wheel ("adjustors"):
# a few tractors run with the trailer about 8-10 ft
# behind, but those are rare. Do NOT treat the gap
# as fixed. In this model the trailer front sits 1.5
# m onto the tractor (overlap), so the reefer face
# sits about 1.5 m behind the tractor's centre - the
# same order as his 5-6 ft, and the exact figure
# depends on the cab length and the reefer's
# protrusion, which are not measured here. Sliding
# the fifth wheel back about 1 m moves the trailer
# back about 1 m (lag 9.575 to about 10.6 m, combo
# 20.65 to about 21.65 m) - a sensitivity to test on
# a future build, not a number in this run.
#
# THE U-TURN - THE COMBO'S PRESET. The driver
# does NOT drive the tractor's point route with a
# combo: the point route folds 180 degrees at the
# bend, and the trailer cannot follow it. The driver
# drives out to the bays, swings wide in the open
# space in front of the bay doors - his "semi-circle
# turn", up almost to the fenced area by the pathway
# in - straightens out, and then backs into a bay.
# This file builds that loop as the preset path:
# east along the gate road, south down the east
# road, west along the apron, then north up STOP's
# column into STOP - the drawing's loop, east,
# south, west, north, ending at STOP heading NORTH.
# The old end (a 180-degree semi-circle and east
# along the gate road) is gone: the drawing's final
# leg into STOP heads north, not east, and the
# truck is never on the gate road east of STOP.
# THE NORTH TURN IS A MODEL GUESS: the driver turns
# from west to north at STOP's column, but the exact
# west leg row (y = 14), the turn radius (R 10 m),
# STOP (63, 35), the parking lot north of the lane,
# and the fence line are his to confirm. The numbers
# in this file are a guess pending his confirmation,
# not his path. If he says the turn is elsewhere,
# the points change here and the run changes with
# them.
#
# THE FOLD, GONE (same finding as the tractor file):
# on the old coarse grid the route folded 180 degrees
# in 5 cells. On the 1-m grid the turns are ARCS now -
# the bend is the square (two 45-degree arcs, 5-m
# straight), the bottom arc is R 10 m (about 16 steps
# of 6 degrees), the north turn is R 10 m - not sharp
# corners, so there is no fold to plan: the fold was
# the grid's fault, not the driver's. The fold check
# passes on the preset, and the turn check too.
#
# THE RADIUS RULE (same as the tractor file):
# MIN_STRAIGHT = 10, about a 10-m radius. On this
# map the rule no longer binds the planners: STOP
# sits on the gate road, and they reach it without
# turning at all (tractor file sweep). The preset's
# own bottom arc is R 10 m, and the bend is the
# square (two 45-degree arcs, 5-m straight) -
# tighter than the rule - and the north turn is
# R 10 m. The driver turns tighter than the
# planner's rule allows at the corners.
#
# WHAT THE PRESET SHOWS (the numbers, verified by
# running - read the run output, not this list alone):
# - The turns are ARCS now, not sharp corners: the
#   bend is the square (two 45-degree arcs, 5-m
#   straight), the bottom arc is R 10 m (about 16
#   steps of 6 degrees), and the north turn is
#   R 10 m (about 16 steps of 6 degrees). Turns PASS,
#   fold PASS, tractor footprint PASS, trailer clears
#   PC, arrives heading north: the most common route
#   IS showable, and the preset is 168 steps whole,
#   166.82 m.
# - The preset's biggest angle is 34.9 degrees
#   at step 101 - the bend's square - a MEASURED
#   number. Under the old 45-degree limit that is a
#   PASS (34.9 < 45); under the working 50 it is a
#   PASS (34.9 < 50); against the coupling range
#   45-60 it sits below the range. The north turn
#   peaks at 29.2 degrees at step 154, the bottom
#   arc at 29.7 at step 104 - both under both limits.
#   The peak is the STEADY turn now, not a transient:
#   the tractor eases in step by step and the trailer
#   follows smoothly. In a steady turn it settles to
#   32.4 degrees at a 10-m radius (the circle test -
#   steady turn, map independent). At a 4-m radius
#   it settles to 80.0 degrees - past the coupling
#   range even steady.
# - And the preset is clean on grass:
#   0 trailer grass corners, 0 curb contacts - the
#   square fixed the bend (see the bend fix below).
#   The old one-arc bend showed 4 grass corners,
#   first at step 91, rear corner (87.82, 42.00),
#   worst 0.47 m over the edge - a PARTIAL fail.
#   The old sharp-corner preset showed 9 grass
#   corners, first at step 93, rear corner
#   (90.02, 42.45) - the sharp bend corner (east
#   to south, drawn 90 degrees in one step): the
#   trailer's rear swung north of the lane while
#   the tractor turned on a point.
# - The north radius sweep (R 4, 6, 8, 10 m) shows
#   what the radius does to the peak: R 4 peaks at
#   63.0 (past the coupling range 45-60), R 6 at
#   48.2 (over the old 45, under the working 50),
#   R 8 at 36.6, R 10 at 29.2 - both under 45. A
#   wider turn is kinder to the trailer - the peak
#   falls as the radius grows - and the room does not
#   run out now: the corner stays on the pavement at
#   every radius in the sweep. On the full preset,
#   R 10 keeps the overall peak at the bend's 34.9
#   degrees (north 29.2) - baked in. Whether a
#   shorter trailer fixes it is the one-change at
#   the end of this file - predict first, then run it.
# - The planners' own routes (A* and Hybrid, the lane
#   run, 53/530) carry the trailer clean: worst 0.0
#   degrees, 0 grass. The lane run never goes to the
#   bays - it is not the driver's job. The preset is
#   a maneuver, not a trip to a goal cell.
# - The line-up after STOP is straight south from
#   STOP to (63, 18), 17 steps, 170 - no turn, no
#   east leg. The truck faces north at STOP and
#   reverses south, so the trailer reads 0.0 degrees
#   (a straight line has no turn in it). The old
#   line-up (east approach, square, 32 steps, 323)
#   read 34.9 degrees and put 23 grass corners
#   north of the gate road - that turn is gone now,
#   and the grass problem goes with it. The tractor's
#   front at STOP sits on the parking lot north of
#   the lane - the satellite shows pavement there,
#   a model guess, his to confirm. The back-up
#   (17 steps, 170) continues the same line into
#   B7; the trailer's body inside the bay is not
#   checked - the bay is one cell deep in this model,
#   a known limit.
#
# THE BEND FIX - Nov 12, one knob at a time.
# The error: the full preset, one R 6 m bend arc,
# 233 steps. The bend itself peaked at 48.2 degrees
# (over the old 45, under the working 50) and the
# trailer put 4 corners on the grass, first step 91,
# rear corner (87.82, 42.00), worst 0.47 m over the
# edge - a PARTIAL fail, not a complete one. Only
# the bend was wrong; the turn's end was already
# clean on the arc (0 grass).
# Knob 1, his square: after the first hard right
# turn, go straight a few steps, then turn again
# hard right - almost like a square with rounded
# corners. The straight lets the trailer catch up
# and straighten out before the second turn.
# Measured (S = 3, 5, 8 m): bend peak 36.9, 34.9,
# 34.9 degrees - under BOTH limits - 0 grass, 0
# curb, at every length. Baked in: S = 5 m, the
# middle of the sweep, margin 0.47 m inside the
# pavement edge.
# Knob 2, the bend radius: one wider arc instead
# of the square (R = 8, 10, 12 m). The bend gets
# kinder as it widens - peak 36.6, 29.2, 24.4
# degrees - but the grass gets WORSE: R 8 clears
# by only 0.17 m, R 10 puts 2 corners on the grass
# and R 12 puts 3 on the grass plus 1 on the curb,
# all at the shoulder's west end (x = 79), where
# the grass edge drops from y = 42 to y = 38. The
# radius is not the knob that fixes it.
# Knob 3, the first turn further forward: start
# the turn further east (E = 5, 10, 15, 20 m).
# On the one-arc bend it changes NOTHING - the
# same 4 grass corners, worst 0.47 m over, at
# every E: east of the shoulder the grass edge is
# a straight line at y = 42, so the same turn
# cuts the same corner. But on the wide arc it
# rescues R 10 and R 12: at E = 5 m both clear,
# 0 grass, 0 curb (margins 0.76 m and 0.49 m).
# And on the square it buys margin: S = 5 m at
# E = 10 m clears by 0.79 m instead of 0.47 m.
# The combination that clears with the best
# margin is the square S = 5 m with the turn
# 5 m further forward - BAKED IN Nov 13 (his
# call: E = 5 over E = 10, same checks, 10 m
# less driving), re-measured on the current
# preset (see best-margin-combo): the preset is
# 168 steps, 166.82 m, cost 1668, margin
# 0.79 m. The old combination numbers (259 steps,
# 258.80 m) were measured on the pre-bottom-fix
# preset; the margin (0.79 m) and the peak
# (34.9 deg) hold exactly. E = 10 was the
# interim bake - same checks, 10 m more driving.
# His hard rule, on every run: NO grass AND NO
# curb riding - the footprint must stay on the
# pavement, fully. The curb is 0.15 m wide (a
# modelling choice). A corner within one curb
# width of the pavement edge rides the curb - a
# fail, same as grass.
# The overall peak, 34.9 degrees, now sits at
# the BEND (the square, S = 5 m) - the bottom arc
# is fixed (R 10 m, 29.7 degrees, see the bottom
# fix below), so the bend is the weak point again,
# and it is already understood. The bottom arc was
# the next candidate for the same treatment - now
# it has it.
#
# THE BOTTOM FIX - Nov 13, one knob at a time.
# The error: the full preset, square bend, one R 6 m
# bottom arc, 239 steps. The bottom arc peaked at
# 48.2 degrees (over the old 45, under the working
# 50), step 110 - the only place left over 45. The
# bend was already fixed (34.9 degrees); the bottom
# arc was the weak point, and the biggest tracking
# errors sat there too (0.51 m at look-ahead 2,
# 1.44 m at look-ahead 4, both at the bottom arc).
# Knob 1, the square (his idea, same as the bend):
# turn 45 degrees, straight, turn 45 degrees. The
# straight has a sweet spot - S = 1 m gives 43.7
# degrees, S = 2 gives 39.7, S = 3 gives 36.9,
# S = 5 gives 40.0, S = 7 gives 46.1 (over the old
# 45 again). Too short and the trailer has no room
# to catch up; too long and the turn starts too
# early, while the trailer is still folded from
# the bend. Best square: S = 3 m, 36.9 degrees.
# Knob 2, the bottom radius: one wider arc instead
# of the square (R = 8, 10 m). The turn starts
# earlier so the west leg stays at y = 14.5 and
# STOP stays on the gate road. R 8 gives 36.6
# degrees; R 10 gives 29.7 degrees at the bottom,
# and the overall peak moves back to the bend's
# 34.9 degrees - the bottom arc stops being the
# weak point at all. 0 grass, 0 curb, at both
# radii: the bottom corner is deep on pavement,
# the grass edge is metres away, so the radius
# knob is safe here (unlike the bend, where it
# put the trailer on the grass). Baked in: R = 10 m.
# Knob 3, the bottom turn further south: start the
# turn at y = 18 or 16 m instead of 20.5 (the west
# leg drops, the north leg grows so STOP stays at
# (63, 35)). It changes NOTHING on the angle -
# 48.2 degrees at every y0, same as the bend's knob
# 3: position does not change a turn's sharpness.
# Square plus wider radius (S = 2, R = 8 m) gives
# 32.5 degrees at the bottom, 34.9 overall - close
# to R 10 alone, and two knobs instead of one.
# The square further south (S = 5 m, west leg
# y = 12 m) gives 35.1 degrees. Neither beats the
# single R 10 knob, so neither is baked in.
# His hard rule, on every run: NO grass AND NO
# curb riding - the bottom fix holds it at every
# knob tried (0 grass, 0 curb throughout).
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
# GetDistance; the old semi-circle alone: 2094 / 2126 -
# history now, see the run below.)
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
print("path, 168 steps, about 166.82 m -")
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


# Run all three, same yard, same start, same goal.
# The preset path is the benchmark: 168 steps,
# about 166.82 m. The preset is continuous now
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
# not whatever A* finds today. Preset length in the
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
                    bend_east=BEND_EAST, bottom_r=BOT_R,
                    north_r=NORTH_R):
    """Takes in: the straight between the bend's
    two turns, in metres (5 m baked in), how
    far east the first turn starts (10 m baked
    in - the best-margin combo, Nov 13; the
    bend sweep holds E = 0 to measure each knob
    alone, see below), the bottom arc radius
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
print("North corner segment steps:",
      len(north_segment(NORTH_R)) - 1)
print("North corner segment length (continuous):",
      f"{preset_length(north_segment(NORTH_R)):.2f}")
pts_seg = north_segment(NORTH_R)
(ok_seg, first_seg, worst_seg, wst_seg, fo45_seg,
 fa45_seg, fo50_seg, fa50_seg, ff_seg,
 gr_seg, curb_seg,
 first_curb_seg) = combo_check(pts_seg,
                               headings_of(pts_seg))
over45 = ("none over the old 45"
          if fo45_seg is None else
          f"first over 45 at step {fo45_seg} "
          f"({fa45_seg:.1f} deg)")
over50 = ("none over the working 50"
          if fo50_seg is None else
          f"first over 50 at step {fo50_seg} "
          f"({fa50_seg:.1f} deg)")
print(f"North corner segment (turn only, "
      f"R {NORTH_R:.0f} m): "
      f"worst articulation {worst_seg:.1f} deg at "
      f"step {wst_seg}, {over45}, {over50}, "
      f"fail {ff_seg}, grass corners {gr_seg}, "
      f"curb {curb_seg}")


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
# Fake 5: a doctored total for the Hybrid route.
ok_dh, msg_dh = check_hybrid(cells_h, heads_h, cost_h + 10)
print(f"Doctored Hybrid total: route check "
      f"{'PASS' if ok_dh else 'FAIL'} - {msg_dh}")
print("  (expect FAIL - the measured total is real.)")
# Fake 6: the driver's preset route, run through the
# continuous checker. It is legal pavement and the
# length adds up - the arcs are gradual, so it is a
# valid route, not a planner route. The checker must
# PASS it (no false positive on the real route).
ok_p, msg_p = check_continuous(PRESET_PTS, PRESET_LEN)
print(f"Preset route: continuous check "
      f"{'PASS' if ok_p else 'FAIL'} - {msg_p}")
print("  (expect PASS - the arc preset is valid.)")
# Fake 7: the same preset route, through the fold
# check. The old sharp-corner preset turned 90
# degrees in 1 step and FAILED this. The arc preset
# spreads each 90 degrees over about 9 steps, so
# no 5-step window holds 90 degrees - it PASSES.
ok_fo, msg_fo = fold_check(headings_of(PRESET_PTS))
print(f"Preset route: fold check "
      f"{'PASS' if ok_fo else 'FAIL'} - {msg_fo}")
print("  (expect PASS - the arc spreads the turn.)")
# Fake 8: a doctored length for the preset itself,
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
# North corner radius sweep - the combo version.
# The tractor file sweeps the radius rule to STOP;
# here the question is the trailer: what does the
# north turn's radius do to the peak articulation?
# First judge the turn only - the segment, 30 steps
# west, the corner, 10 steps north - so the sharp
# corners at the bend do not hide the turn's own
# numbers. Then judge the full preset at each
# radius, so the baked-in radius is the one that
# keeps the whole preset under both limits. A wider
# turn should be kinder to the trailer: the peak
# falls as the radius grows.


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


print("--- North corner radius sweep (turn only) ---")
for radius in [4, 6, 8, 10]:
    pts_sp = north_segment(radius)
    hd_sp = headings_of(pts_sp)
    max_y = max(p[1] for p in pts_sp)
    off_sp = [p for p in pts_sp if point_blocked(*p)]
    first_off = off_sp[0] if off_sp else None
    (ok_sp, _, worst_sp, wst_sp, fo45_sp, fa45_sp,
     fo50_sp, fa50_sp, ff_sp,
     gr_sp, curb_sp,
     first_curb_sp) = combo_check(pts_sp, hd_sp)
    ok_t_sp, _ = turn_check(hd_sp)
    ok_f_sp, _ = fold_check(hd_sp)
    print("  R %.1f m: %d steps, max y %.1f, first off"
          " %s, turns %s, fold %s, worst artic %.1f deg"
          " at step %d, over 45 %s, over 50 %s,"
          " trailer fail %s, grass %d"
          % (radius, len(pts_sp) - 1, max_y,
             first_off,
             "PASS" if ok_t_sp else "FAIL",
             "PASS" if ok_f_sp else "FAIL",
             worst_sp, wst_sp,
             ("step %d" % fo45_sp
              if fo45_sp is not None else "none"),
             ("step %d" % fo50_sp
              if fo50_sp is not None else "none"),
             ff_sp, gr_sp))
print("A wider turn is kinder to the trailer: the peak")
print("falls as the radius grows. The corner stays on")
print("the pavement at every radius in the sweep - the")
print("room does not run out at STOP's column now.")
print("(The full-preset north sweep runs after the")
print("bottom fix below - it needs the bottom")
print("window to find the north window.)")

# --- CELL ---
# THE BEND FIX - one knob at a time. The error,
# the one change, the measured result, then the
# next. That sequence is the proof of concept.
# STEP 0 is the error: the old preset, one R 6 m
# bend arc. Knob 1 is his square (the straight
# between the two hard-right turns). Knob 2 is
# the bend radius (one wider arc). Knob 3 is the
# first turn further forward (east). Each step
# runs on its own and prints its own numbers:
# peak articulation (old 45 and working 50),
# grass corners AND curb contact, tractor and
# trailer, plus the bend window's own peak and
# closest approach to the grass edge.

print("--- Bend fix: one knob at a time ---")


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


print("STEP 0 - the error, one arc, R 6 m:")
print("(The bottom is held at R 6 m, its old value,")
print("in this whole sweep - so it measures the bend")
print("knob alone. The bottom fix is measured in the")
print("bottom sweep below, one knob at a time. The")
print("bend is held at E = 0 m here too - the preset")
print("now bakes in E = 5 m; see best-margin-combo.)")
bend_report("  one arc R 6",
            wide_bend_preset(6.0, bottom_r=6.0))
print("Knob 1 - the straight between the two")
print("hard-right turns (his square):")
for s in (3.0, 5.0, 8.0):
    bend_report(f"  square S={s} m",
                preset_points(bend_straight=s,
                              bend_east=0.0,
                              bottom_r=6.0))
print("Knob 2 - the bend radius (one arc):")
for r in (8.0, 10.0, 12.0):
    bend_report(f"  wide R={r} m",
                wide_bend_preset(r, bottom_r=6.0))
print("Knob 3 - the first turn further forward,")
print("on the one-arc bend:")
for e in (5.0, 10.0, 15.0, 20.0):
    bend_report(f"  one arc R 6, E={e} m",
                wide_bend_preset(6.0, bend_east=e,
                                 bottom_r=6.0))
print("Knob 3 on knob 2 - the wide arc, further")
print("forward (the rescue):")
for r in (10.0, 12.0):
    bend_report(f"  wide R={r} m, E=5 m",
                wide_bend_preset(r, bend_east=5.0,
                                 bottom_r=6.0))
print("Knob 3 on knob 1 - the square, further")
print("forward (the margin):")
bend_report("  square S=5 m, E=10 m",
            preset_points(bend_straight=5.0,
                          bend_east=10.0,
                          bottom_r=6.0))
print("The square is the fix: the bend peak falls")
print("48.2 to 34.9 degrees, 0 grass, 0 curb, at")
print("every straight length tried. The radius knob")
print("is kinder on the angle but worse on the")
print("grass at R 10 and 12. Further forward alone")
print("changes nothing on the one-arc bend - but it")
print("rescues the wide arc at E = 5 m, and buys")
print("margin on the square (0.47 m to 0.79 m).")
print("The combination with the best margin is the")
print("square S = 5 m with the turn 10 m further")
print("forward - BAKED IN Nov 13 (see")
print("best-margin-combo for the re-measure).")


def bottom_square_preset(s, r=ARC_R, west_y=14.5,
                         north_r=NORTH_R):
    """Takes in: the straight between the bottom
    square's two turns, the arc radius, and the
    west leg row.
    Does: builds the preset with the bottom arc as
    a SQUARE - 45-degree arc, straight, 45-degree
    arc - the same idea that fixed the bend. The
    turn starts at west leg + radius + straight
    along the diagonal, so the square ends on the
    west leg row. The west leg runs to STOP's
    column, then a corner north (R 10 m) and north
    up STOP's column to STOP - the drawing's
    ending, heading north into STOP.
    Produces: the continuous points, cell centres."""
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
    y1 = west_y + r + s * c45
    pts = [(START[0] + 0.5, START[1] + 0.5)]
    pts += straight_pts(10.5, 35.5, 91.5, 35.5)
    pts += arc_points(91.5, 29.5, ARC_R, 90.0, 45.0)
    pts += straight_pts(a1x, a1y, sx, sy)
    pts += arc_points(cx2, cy2, ARC_R, 45.0, 0.0)
    pts += straight_pts(exit_x, exit_y, exit_x, y1)
    pts += arc_points(exit_x - r, y1, r, 0.0, -45.0)
    e1x = exit_x - r + r * c45
    e1y = y1 - r * c45
    e2x = e1x - s * c45
    e2y = e1y - s * c45
    pts += straight_pts(e1x, e1y, e2x, e2y)
    cx3 = e2x - r * c45
    cy3 = e2y + r * c45
    pts += arc_points(cx3, cy3, r, -45.0, -90.0)
    pts += straight_pts(cx3, west_y,
                        63.5 + north_r, west_y)
    pts += arc_points(63.5 + north_r,
                      west_y + north_r, north_r,
                      270.0, 180.0)
    pts += straight_pts(63.5, west_y + north_r,
                        63.5, 35.5)
    return pts


def bottom_wide_preset(r, north_r=NORTH_R):
    """Takes in: a bottom arc radius, and the
    north turn radius (10 m).
    Does: builds the preset with the bottom arc as
    ONE wider arc. The turn starts earlier (y =
    14.5 + R) so the west leg stays at y = 14.5.
    The west leg runs to STOP's column, then a
    corner north and north up STOP's column to
    STOP - the drawing's ending.
    Produces: the continuous points, cell centres."""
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
    y0 = 14.5 + r
    pts = [(START[0] + 0.5, START[1] + 0.5)]
    pts += straight_pts(10.5, 35.5, 91.5, 35.5)
    pts += arc_points(91.5, 29.5, ARC_R, 90.0, 45.0)
    pts += straight_pts(a1x, a1y, sx, sy)
    pts += arc_points(cx2, cy2, ARC_R, 45.0, 0.0)
    pts += straight_pts(exit_x, exit_y, exit_x, y0)
    pts += arc_points(exit_x - r, y0, r, 0.0, -90.0)
    pts += straight_pts(exit_x - r, 14.5,
                        63.5 + north_r, 14.5)
    pts += arc_points(63.5 + north_r,
                      14.5 + north_r, north_r,
                      270.0, 180.0)
    pts += straight_pts(63.5, 14.5 + north_r,
                        63.5, 35.5)
    return pts


def bottom_late_preset(y0, r=ARC_R, north_r=NORTH_R):
    """Takes in: where the bottom turn starts
    (its y), the arc radius, and the north turn
    radius (6 m).
    Does: builds the preset with the bottom turn
    starting further south (later). The west leg
    drops; the west leg runs to STOP's column,
    then a corner north and north up STOP's
    column to STOP - the drawing's ending.
    Produces: the continuous points, cell centres."""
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
    west_y = y0 - r
    pts = [(START[0] + 0.5, START[1] + 0.5)]
    pts += straight_pts(10.5, 35.5, 91.5, 35.5)
    pts += arc_points(91.5, 29.5, ARC_R, 90.0, 45.0)
    pts += straight_pts(a1x, a1y, sx, sy)
    pts += arc_points(cx2, cy2, ARC_R, 45.0, 0.0)
    pts += straight_pts(exit_x, exit_y, exit_x, y0)
    pts += arc_points(exit_x - r, y0, r, 0.0, -90.0)
    pts += straight_pts(exit_x - r, west_y,
                        63.5 + north_r, west_y)
    pts += arc_points(63.5 + north_r,
                      west_y + north_r, north_r,
                      270.0, 180.0)
    pts += straight_pts(63.5, west_y + north_r,
                        63.5, 35.5)
    return pts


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


print("--- Bottom fix: one knob at a time ---")
print("STEP 0 - the error, one arc, R 6 m:")
print("(The bend is held at E = 0 m in this sweep -")
print("it measures the bottom knob alone. The preset")
print("now bakes in E = 5 m; see best-margin-combo.)")
bottom_report("  one arc R 6",
              preset_points(bottom_r=6.0,
                            bend_east=0.0))
print("Knob 1 - the square (turn, straight, turn):")
for s in (1.0, 2.0, 3.0, 5.0, 7.0):
    bottom_report(f"  square S={s} m",
                  bottom_square_preset(s))
print("Knob 2 - the bottom radius (one arc):")
for r in (8.0, 10.0):
    bottom_report(f"  wide R={r} m",
                  bottom_wide_preset(r))
print("Knob 3 - the bottom turn further south,")
print("on the one-arc bottom:")
for y0 in (18.0, 16.0):
    bottom_report(f"  one arc R 6, turn at y={y0} m",
                  bottom_late_preset(y0))
print("Square plus wider radius:")
for s, r in ((3.0, 8.0), (2.0, 8.0)):
    bottom_report(f"  square S={s} m, R={r} m",
                  bottom_square_preset(s, r))
print("Knob 3 on knob 1 - the square, further south:")
bottom_report("  square S=5 m, west leg y=12 m",
              bottom_square_preset(5.0, west_y=12.0))
print("The wider arc is the fix: the bottom peak")
print("falls 48.2 to 29.7 degrees at R 10 m, 0 grass,")
print("0 curb, and the overall peak moves back to the")
print("bend's 34.9 degrees - the bottom arc stops")
print("being the weak point at all. The square's best")
print("is S = 3 m (36.9 degrees); the square plus R 8")
print("reaches 32.5 degrees at S = 2 m. Further south")
print("alone changes nothing on the angle (48.2 at")
print("every y0) - position does not change a turn's")
print("sharpness. Baked in: the wider arc, R = 10 m.")
print("--- North corner on the full preset ---")
print("(The turn-only sweep above showed R 6 at 48.2")
print("degrees - over the old 45, under the working")
print("50. The question here is what it does to the")
print("whole preset, and which radius to bake in.)")
print("(The bend is held at E = 0 m here - the sweep")
print("measures the north knob alone. The preset now")
print("bakes in E = 5 m; see best-margin-combo.)")
for r in (6.0, 8.0, 10.0):
    north_report(f"  north R={r} m",
                 preset_points(north_r=r,
                               bend_east=0.0))
print("Baked in: the wider arc, R = 10 m - the north")
print("corner peaks at 29.2 degrees, under both")
print("limits, and the overall peak moves back to the")
print("bend's 34.9 degrees - the north corner stops")
print("being the weak point at all.")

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
    Does: draws the yard once per planner, plus the
    driver's preset and the swing - A* blue, Hybrid
    magenta, the best RRT green, the preset red (the
    benchmark), the swing orange (a model guess).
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
    for seed, path_r, len_r, nodes_r in rrt_runs:
        if path_r is None:
            continue
        if best_len is None or len_r < best_len:
            best_len = len_r
            best_r = path_r
    routes = [("A* grid (53/530) - combo worst 0.0",
               path_a, "blue"),
              ("Hybrid A* (53/530) - combo worst 0.0",
               cells_h, "magenta"),
              ("Driver preset - square bend (168/"
               "1668) - combo worst 34.9",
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
            pts = route
        else:
            pts = [(c[0] + 0.5, c[1] + 0.5)
                   for c in route]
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
# 1. The preset's worst articulation is 34.9 degrees
#    at step 101 - the bend's square. Under the old
#    45-degree limit that is a PASS (34.9 < 45); under
#    the working 50 it is a PASS (34.9 < 50); against the
#    coupling range 45-60 it sits below the range. The
#    north turn peaks at 29.2 degrees at step 154, the
#    bottom arc at 29.7 at step 104. Why does the angle
#    peak where it does - and what would bring it down?
#    (Clue: the tractor eases in on the arc, about 6
#    degrees a step; the trailer, 9.575 m behind,
#    follows smoothly. The peak now is the STEADY turn,
#    not a transient. The old 45-degree-arc peak was
#    51.5 at step 45 - a transient after each
#    45-degree arc.)
# 2. The radius sweep builds the north corner at R 4,
#    6, 8, 10 m. What happens to the peak as the
#    turn gets wider - and what runs out first?
#    (Clue: the peak falls as the radius grows. The
#    corner stays on the pavement at every radius - the
#    room does NOT run out now. At R 4 the peak is
#    past the coupling range even steady (80.0 in the
#    circle test) - what does that say about the
#    tightest turn the driver could take?)
# 3. A* and Hybrid A* find the lane run (53/530) and
#    the trailer follows it clean - worst 0.0 degrees,
#    no grass. The preset is 168 steps and the
#    turn peaks at 34.9 degrees. What does the
#    lane run miss that the preset does - and what
#    does that say about what planners minimise?
#    (Clue: the lane run never goes to the bays. The
#    preset is a maneuver, not a trip to a goal cell -
#    the goal cell does not say what the job is.)
# 4. The north turn is a MODEL GUESS, not the driver's
#    path. What is the guess exactly - and what would
#    you ask him to confirm before this file claims
#    the numbers? (Clue: the west leg row y = 14,
#    the turn radius R 10 m, STOP (63, 35), the
#    parking lot north of the lane, the fence line,
#    the west block's pavement. And the turn's grass
#    (0 corners) - and what the radius sweep says
#    about a wider turn?)
# 5. The bend was a PARTIAL fail: 4 grass corners,
#    worst 0.47 m over the edge, bend peak 48.2
#    degrees. One knob at a time: the square fixed
#    it (bend 34.9 degrees, 0 grass, 0 curb, at
#    S = 3, 5, 8 m); the wider arc did not (R 10
#    and R 12 fail at the shoulder's west end);
#    further forward alone did not (same 4 corners
#    at every E). Which knob fixed it - and why
#    does the wider arc fail at R 10 and 12 - and
#    why does going further forward rescue it?
#    (Clue: the straight lets the trailer catch
#    up and straighten out before the second
#    turn. The wider arc starts further west, so
#    the rear swings past the shoulder's west
#    end, x = 79, where the grass edge drops to
#    y = 38. Going further forward moves the
#    whole turn east of that end. And the new
#    hard rule: no grass AND no curb riding -
#    what does the curb check add that the grass
#    check alone would miss?)
# Answers are WITHHELD. Study first, like a Lague
# episode. Predict before you run. Explain after.
#
# One change to try himself, prediction first: in the
# combo check call for the preset, set TRAILER_LEN
# to 6.0. Predict whether the worst angle falls,
# rises, or stays - then run it. The answer is
# withheld - run it and see. (The planners move the
# tractor only; the trailer is judged, not planned.)
print("Done. This draft closes when you can explain, in")
print("your own words: why the arc's angle peaks where")
print("it does, why the old sharp corner made it worse,")
print("and what is still a guess - the arc cells, PC's")
print("spot, and the 50-degree limit (old 45 visible).")


