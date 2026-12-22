import json, math, random, time

T0 = time.time()
W, H = 60, 40
MAX_RANGE = 15.0
RAYS = 72
STEP = 0.2
P_HIT, P_FREE = 0.70, 0.40
L_OCC = math.log(P_HIT / (1.0 - P_HIT))    # +0.8473 per hit
L_FREE = math.log(P_FREE / (1.0 - P_FREE))  # -0.4055 per pass-through
L_MIN, L_MAX = -4.0, 4.0                    # clamp: bounds how sure a cell can get
OCC_P, FREE_P = 0.75, 0.35                  # classification thresholds on p(occupied)
SEED = 20261221

# Ground truth: 1-cell-thick wall segments (x0, y0, x1, y1) inclusive, plus solid boxes.
SEGMENTS = [
    (0, 0, 59, 0), (0, 39, 59, 39), (0, 0, 0, 39), (59, 0, 59, 39),  # border
    (15, 0, 15, 14), (15, 19, 15, 39),      # wall with a gap at y 15..18
    (30, 10, 30, 39),                        # wall, open below y 10
    (30, 25, 44, 25),                        # horizontal wall
    (45, 28, 55, 28), (45, 36, 55, 36),      # enclosed room (no opening):
    (45, 28, 45, 36), (55, 28, 55, 36),      # its interior is never observed
]
BOXES = [(22, 28, 23, 29), (38, 6, 39, 7), (8, 30, 9, 31)]


def ground_truth(extra_boxes=()):
    cells = set()
    for x0, y0, x1, y1 in SEGMENTS + BOXES + list(extra_boxes):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                cells.add((x, y))
    return cells


def scan(pose, gt, rng):
    """One simulated lidar scan. Returns (free_cells, hit_cells) as sets."""
    px, py = pose[0] + 0.5, pose[1] + 0.5
    free, hit = set(), set()
    for i in range(RAYS):
        ang = 2.0 * math.pi * i / RAYS
        dx, dy = math.cos(ang), math.sin(ang)
        dist = STEP
        endpoint = None
        while dist <= MAX_RANGE:
            cx, cy = int(px + dx * dist), int(py + dy * dist)
            if not (0 <= cx < W and 0 <= cy < H):
                break
            if (cx, cy) in gt:
                endpoint = dist
                break
            dist += STEP
        if endpoint is None:
            end = MAX_RANGE
        else:
            end = endpoint + rng.gauss(0.0, 0.15)  # range noise, metres
        d = STEP
        while d < end - STEP:
            cx, cy = int(px + dx * d), int(py + dy * d)
            if 0 <= cx < W and 0 <= cy < H:
                free.add((cx, cy))
            d += STEP
        if endpoint is not None:
            cx, cy = int(px + dx * end), int(py + dy * end)
            if 0 <= cx < W and 0 <= cy < H:
                hit.add((cx, cy))
    hit -= free  # a cell seen through by another ray this scan is not a hit
    return free, hit


def apply_scan(logodds, free, hit, clamp=True):
    for x, y in free:
        logodds[y][x] += L_FREE
    for x, y in hit:
        logodds[y][x] += L_OCC
    if clamp:
        for x, y in free | hit:
            logodds[y][x] = max(L_MIN, min(L_MAX, logodds[y][x]))


def sigmoid(l):
    return 1.0 / (1.0 + math.exp(-l))


# ---- Main mapping run: sweep of poses, seeded range noise ----
gt = ground_truth()
rng = random.Random(SEED)
logodds = [[0.0] * W for _ in range(H)]
observed = [[False] * W for _ in range(H)]
poses = []
for x in range(5, 56, 5):
    for y in range(5, 36, 5):
        if (x, y) in gt:
            continue
        if 45 < x < 55 and 28 < y < 36:
            continue  # inside the enclosed room: no pose can be there
        poses.append((x, y))
for n, pose in enumerate(poses):
    free, hit = scan(pose, gt, rng)
    apply_scan(logodds, free, hit)
    for x, y in free | hit:
        observed[y][x] = True
    if (n + 1) % 20 == 0 or n + 1 == len(poses):
        print("[LAP %5.1fs] main sweep scan %d/%d" % (time.time() - T0, n + 1, len(poses)), flush=True)


def metrics(grid, gt_cells):
    tp = fp = fn = free_pred = free_right = unknown = 0
    for y in range(H):
        for x in range(W):
            p = sigmoid(grid[y][x])
            if p >= OCC_P:
                if (x, y) in gt_cells:
                    tp += 1
                else:
                    fp += 1
            elif p <= FREE_P:
                free_pred += 1
                if (x, y) not in gt_cells:
                    free_right += 1
            else:
                unknown += 1
            if (x, y) in gt_cells and p < OCC_P:
                fn += 1
    return {
        "tp": tp, "fp": fp, "fn": fn,
        "occupied_precision": round(tp / (tp + fp), 4) if tp + fp else None,
        "occupied_recall": round(tp / (tp + fn), 4) if tp + fn else None,
        "free_precision": round(free_right / free_pred, 4) if free_pred else None,
        "unknown_cells": unknown,
    }


main = metrics(logodds, gt)
interior = [(x, y) for x in range(46, 55) for y in range(29, 36)]
interior_unknown = all(not observed[y][x] and logodds[y][x] == 0.0 for x, y in interior)
clamp_hit = any(abs(logodds[y][x]) >= L_MAX - 1e-9 for y in range(H) for x in range(W))
print("main:", main, "interior_unknown:", interior_unknown, "clamp_reached:", clamp_hit)

# ASCII map: # occupied, . free, ? unknown/uncertain. Top row is y=39.
print("mapped grid (# occupied, . free, ? unknown):")
for y in range(H - 1, -1, -1):
    row = ""
    for x in range(W):
        p = sigmoid(logodds[y][x])
        row += "#" if p >= OCC_P else ("." if p <= FREE_P else "?")
    print(row)

# ---- Unit arms: what one observation is worth ----
def sequence(events):
    l = 0.0
    for e in events:
        l = max(L_MIN, min(L_MAX, l + (L_OCC if e == "hit" else L_FREE)))
    return round(sigmoid(l), 4)


unit = {
    "one_hit_p": sequence(["hit"]),
    "two_hits_p": sequence(["hit", "hit"]),
    "one_free_p": sequence(["free"]),
    "two_free_p": sequence(["free", "free"]),
    "hit_then_free_p": sequence(["hit", "free"]),
}
print("unit arms:", unit)

# ---- Moved-obstacle arm: box scanned hard, then removed ----
box = (25, 20, 26, 21)
track = (25, 20)
ring = [(19, 20), (32, 20), (25, 14), (25, 27), (20, 15), (31, 26)]
rng2 = random.Random(SEED + 1)
clamped = [[0.0] * W for _ in range(H)]
unclamped = [[0.0] * W for _ in range(H)]
binary_latch = False  # naive map: once occupied, always occupied
gt_with = ground_truth([box])
gt_without = ground_truth()
for _ in range(10):  # box present: 10 rounds of ring scans
    for pose in ring:
        free, hit = scan(pose, gt_with, rng2)
        apply_scan(clamped, free, hit, clamp=True)
        apply_scan(unclamped, free, hit, clamp=False)
        if track in hit:
            binary_latch = True
p_before = round(sigmoid(clamped[track[1]][track[0]]), 4)
flip_round = None
for rnd in range(1, 9):  # box removed: 8 rounds of rays passing through its old cells
    for pose in ring:
        free, hit = scan(pose, gt_without, rng2)
        apply_scan(clamped, free, hit, clamp=True)
        apply_scan(unclamped, free, hit, clamp=False)
    if flip_round is None and sigmoid(clamped[track[1]][track[0]]) <= FREE_P:
        flip_round = rnd
moved = {
    "track_cell": list(track),
    "p_before_removal": p_before,
    "clamped_p_after": round(sigmoid(clamped[track[1]][track[0]]), 4),
    "unclamped_p_after": round(sigmoid(unclamped[track[1]][track[0]]), 4),
    "flip_round": flip_round,
    "binary_latch_still_occupied": binary_latch,
}
print("moved obstacle:", moved)

# ---- Independent checker: recount from the exported grid + ground truth only ----
exported = [[round(logodds[y][x], 4) for x in range(W)] for y in range(H)]
recheck = metrics(exported, ground_truth())
checker_ok = (
    recheck["tp"] == main["tp"] and recheck["fp"] == main["fp"]
    and recheck["fn"] == main["fn"] and recheck["unknown_cells"] == main["unknown_cells"]
    and abs(recheck["occupied_precision"] - main["occupied_precision"]) <= 0.001
    and abs(recheck["occupied_recall"] - main["occupied_recall"]) <= 0.001
    and all(L_MIN - 1e-9 <= exported[y][x] <= L_MAX + 1e-9 for y in range(H) for x in range(W))
    and all(exported[y][x] == 0.0 for x, y in interior)
    and abs(sigmoid(L_OCC) - unit["one_hit_p"]) <= 0.001
    and abs(sigmoid(2 * L_OCC) - unit["two_hits_p"]) <= 0.001
)
print("checker recount:", recheck, "checker_ok:", checker_ok)

bars = {
    "occupied_precision_ge_0.85": main["occupied_precision"] >= 0.85,
    "occupied_recall_ge_0.80": main["occupied_recall"] >= 0.80,
    "free_precision_ge_0.98": main["free_precision"] >= 0.98,
    "enclosed_interior_stays_unknown": interior_unknown,
    "clamp_bounds_held_and_reached": checker_ok and clamp_hit,
    "one_hit_uncertain_two_hits_occupied": unit["one_hit_p"] < OCC_P <= unit["two_hits_p"],
    "one_free_uncertain_two_free_free": unit["one_free_p"] > FREE_P >= unit["two_free_p"],
    "moved_box_flips_to_free": moved["clamped_p_after"] <= FREE_P and flip_round is not None,
    "unclamped_contrast_stays_occupied": moved["unclamped_p_after"] >= OCC_P,
    "binary_latch_contrast_stays_occupied": moved["binary_latch_still_occupied"],
    "checker_recount_ok": checker_ok,
}
prediction_pass = all(bars.values())
print("bars:", bars)
print("prediction_pass:", prediction_pass, "checker_pass:", checker_ok)

out = {
    "build": "occupancy-grid log-odds dec21",
    "grid": [W, H], "poses": len(poses), "rays_per_scan": RAYS,
    "max_range_m": MAX_RANGE, "seed": SEED,
    "l_occ": round(L_OCC, 4), "l_free": round(L_FREE, 4),
    "clamp": [L_MIN, L_MAX], "occ_threshold_p": OCC_P, "free_threshold_p": FREE_P,
    "segments": SEGMENTS, "boxes": BOXES,
    "main": main, "unit_arms": unit, "moved_obstacle": moved,
    "logodds_grid": exported,
    "bars": bars, "prediction_pass": prediction_pass, "checker_pass": checker_ok,
    "fence": "Synthetic 2D grid, 1 m cells, chosen walls, simulated rays with seeded "
             "Gaussian range noise; no sensor/hardware/standards claim; "
             "adds no study, 36/50 unchanged.",
}
with open("occupancy-grid-results-dec21.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("Wrote occupancy-grid-results-dec21.json - send this file back.")
