# FROBI to Wiser drive — v2, HIS route
# v1 ran on the Google Maps route (the bridge street -> the avenue ->
# the Yard B street). His ground truth (Nov 12) supersedes it: out the gate,
# right on the Yard A street, quick right onto the avenue, then
# straight to the Wiser entry — on the avenue itself, about
# 150 m past the cross street, on the left, at the end of a concrete
# median, across from a small mall.
# Decision points on his route (his road reports, Nov 14): four
# lights along the avenue (the second at the arena entry); one
# roundabout where the avenue meets the cross street (he takes
# the 2nd exit). Their ORDER along the road in this model
# is approximate — fine-tune item.
# The road distance for HIS route is an ESTIMATE (see README): the
# segment lengths are rough pieces that sum to it, to be replaced by
# his measured drive. The method does not change when they do.

import math

# ---------- the straight line (verified maths) ----------
# The site coordinates are not published: they are read from a
# private data file, yard_sites_private.json, kept beside this
# script and excluded from the repository (see .gitignore). The
# file holds {"yard_a": [latitude, longitude],
#             "yard_b": [latitude, longitude]}.
import json
import os

_SITES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "yard_sites_private.json")
with open(_SITES_FILE, encoding="utf-8") as _f:
    _SITES = json.load(_f)
FROBI = tuple(_SITES["yard_a"])   # Yard A
WISER = tuple(_SITES["yard_b"])  # Yard B

def haversine_km(a, b):
    r = 6371.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp = math.radians(b[0] - a[0])
    dl = math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))

STRAIGHT_KM = haversine_km(FROBI, WISER)

# ---------- his route, segment by segment (ESTIMATES) ----------
# (name, km, decision point at the end of the segment)
SEGMENTS = [
    ("FROBI gate to end of driveway",            0.15, None),
    ("Right on FROBI Ave",                   0.35, None),
    ("Quick right, the avenue to light 1",       0.90, "light 1"),
    ("The avenue to the roundabout",             0.80, "roundabout (2nd exit)"),
    ("The avenue to light 2",                    0.70, "light 2 (arena entry)"),
    ("The avenue to light 3",                    0.60, "light 3"),
    ("The avenue to light 4",                    0.50, "light 4"),
    ("Past the cross street to the median end, left in", 0.60, "Wiser entrance gate (FOB)"),
]
ROAD_KM = sum(s[1] for s in SEGMENTS)

SPEED_KMH = 50.0          # stated assumption, urban road, not measured
MOVING_S = ROAD_KM / SPEED_KMH * 3600

# ---------- waits (SIMULATION numbers, stated) ----------
RED_LIGHT_S = 30          # a red light costs 30 s, a green costs 0
ROUNDABOUT_BUSY_S = 15    # a busy roundabout costs 15 s, clear costs 0
FOB_GATE_S = 20           # stop, FOB, sliding gate opens — every entry
PAD_GATE_S = 10           # pull forward on the pressure pad, gate opens
STOP_SIGN_S = 5           # the stop sign at the Wiser exit — every exit

def outbound(reds, roundabout_busy):
    waits = FOB_GATE_S + reds * RED_LIGHT_S
    if roundabout_busy:
        waits += ROUNDABOUT_BUSY_S
    return MOVING_S + waits, waits

def inbound(reds, roundabout_busy):
    # leaving Wiser: stop sign + pressure-pad gate, every time
    waits = STOP_SIGN_S + PAD_GATE_S + reds * RED_LIGHT_S
    if roundabout_busy:
        waits += ROUNDABOUT_BUSY_S
    return MOVING_S + waits, waits

# ---------- checker ----------
def check_time(reported, reds, roundabout_busy, direction):
    fn = outbound if direction == "out" else inbound
    total, _ = fn(reds, roundabout_busy)
    return "PASS" if abs(reported - total) < 0.51 else "FAIL"

def check_distance(claimed_km):
    if abs(claimed_km - STRAIGHT_KM) < 0.05:
        return "FAIL (straight line claimed as road distance)"
    return "PASS" if abs(claimed_km - ROAD_KM) < 0.005 else "FAIL"

# ---------- run ----------
print("Straight line FROBI -> Wiser: %.2f km (haversine, verified maths)"
      % STRAIGHT_KM)
print("His route, road distance: %.2f km — ESTIMATE (segments below;"
      % ROAD_KM)
print("  the Maps route on different roads measured 5.3 km)")
print("\nSegments:")
for name, km, point in SEGMENTS:
    print("  %-46s %4.2f km  %s" % (name, km, point or ""))
print("  distance checker on the segment sum:", check_distance(ROAD_KM))
print("  distance checker on the straight line:", check_distance(STRAIGHT_KM))

print("\nMoving time at 50 km/h: %.0f s" % MOVING_S)
out_a, w = outbound(0, False)
out_b, w = outbound(2, True)
in_a, w = inbound(0, False)
in_b, w = inbound(2, True)
print("\nOUTBOUND  A (all green, roundabout clear, FOB stop): %.0f s" % out_a)
print("OUTBOUND  B (two reds, roundabout busy):             %.0f s" % out_b)
print("RETURN    A (stop sign + pad gate, lights green):    %.0f s" % in_a)
print("RETURN    B (two reds, roundabout busy):             %.0f s" % in_b)
print("ROUND TRIP A: %.0f s (%.1f min) | B: %.0f s (%.1f min)"
      % (out_a + in_a, (out_a + in_a) / 60, out_b + in_b, (out_b + in_b) / 60))
print("\nChecker: outbound B as reported:", check_time(out_b, 2, True, "out"))
print("Checker: outbound B with waits left out:",
      check_time(MOVING_S, 2, True, "out"), "(expect FAIL)")
print("\nv2 — his route; distance an estimate until his timed drive.")
