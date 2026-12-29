# Inflation replay — pricing the 15 m widened strip on paper (Dec 29, 2026)

**Job:** the desk programme's arc-trace replay item — compute, from the shipped
geometry and the Nav2 inflation cost function, what the widened (15 m) strip
and a corrected inflation radius do to the two convicted S2 mechanisms: the
people-zone gate trap and the @5/@6 spawn pin. No seat, no new world — this
prices the geometry before the widened build spends a run on it.

**Grade: (b).** Every input is traced to a file below, the formulas reproduce
every recorded checkpoint exactly (centreline ≈ 50, Δyaw_crit 20.2°, sweeps
1.04 / 2.05 / 2.73), and the arithmetic is closed-form. It is not (a): no
widened world exists yet, so nothing here has been measured against a live
costmap — the widened build's Phase 0 re-run is the (a) seam, and its 0b
sampled-cell audit is the check that convicts or confirms these numbers.

---

## Parameters used — each traced to its file

| Parameter | Value | Source |
|---|---|---|
| Footprint | 13.0 × 7.5 m, corners [±6.5, ±3.75] | `nav2_params.yaml` lines 128 / 187, `mineloop-s2-patch-v19-dec29/` (identical in v17) |
| Inscribed radius | 3.75 m (half the 7.5 m width) | params header, same file; S2-DESIGN §5.2 |
| `cost_scaling_factor` | **0.72** | `nav2_params.yaml` lines 140 / 208 (local + global inflation layers), v19 pack tree; v17 lines 137 / 205 — identical |
| `inflation_radius` (current) | **12.47 m** (= minimum turning radius, AP-14) | same lines; params header derivation |
| Corrected radius (proposed) | **4.0 m** (footprint radius 3.75 + ~0.25 m buffer) | the widened build's candidate value, per the Dec 29 environment audit (footprint + margin rule) |
| Cost function | cost = 253 · exp(−0.72 · (d − 3.75)) for 3.75 < d < inflation_radius; 253 at d ≤ 3.75; 0 at d ≥ inflation_radius | Nav2 inflation layer, as specified for this replay |
| Walls, current strip | faces at \|y\| = 6.0 (walls \|y\| ∈ [6,7]); 12 m gap at x ∈ [4294, 4306] | DIAGNOSIS-S2-BRINGUP, v16 entry |
| Walls, widened strip | faces at \|y\| = 7.5 (walls out only; centreline and zones untouched) | the Dec 29 widening ruling |
| People-zone polygon | x ∈ [4290, 4310], y ∈ [−10, 10] | S2-DESIGN §2.1 |
| Spawn / placement pose | (4150.0, 0.0) — `PASS_START_X = 4150.0` | `run_mineloop_s2.py` line 95, v19 tree; 0c placement record in DIAGNOSIS |
| Per-side clearance | corridor half-width − 3.75 → **2.25 m** (12 m), **3.75 m** (15 m) | derived |
| RPP projection | `max_allowed_time_to_collision_up_to_carrot` 1.0 s; lookahead min 5.4 / max 18.0 m; collision check throws iff a projected footprint pose costs **≥ 254 (LETHAL)** — 253 inscribed cells do NOT throw | params lines 98–108; KNOWN-SOLVES-v19 Q1 (Jazzy `collision_checker.cpp` read) |
| Spawn curvature assumption | R_spawn = 12.47 m (the regulation scale), carried from the recorded model | KNOWN-SOLVES-v19 Q3, rank 1 |

**Cross-check on the cost function:** the params header records that csf 0.72
was *solved* so the centreline reads ≈ 50: `(253−1)·exp(−k·(6.0−3.75)) ≈ 50`.
Nav2's shipped code uses the 252 factor; the task formula uses 253. Both are
computed below — they differ by ≤ 0.2 cost units everywhere, and the 252
variant (49.87 → 49 in the integer grid) matches the v16 desk replication's
observed "every pose that planned sat at centre ≤ 49." The replay's formula
is validated against the seat record either way.

---

## 1. Centreline cost and the free channel — 12 m vs 15 m, old vs corrected radius

Distance from the centreline to the nearest wall face: 6.0 m (12 m strip),
7.5 m (15 m strip). The inflation layer prices each cell by its distance to
the *nearest* obstacle, so at the centreline each wall's halo gives the same
value and the composed cost equals it (halos do not add).

| Corridor | Radius | d to wall face | Centreline cost | Zero-cost channel | Below-50 channel |
|---|---|---|---|---|---|
| 12 m | 12.47 (current) | 6.0 m | **50.1** (49.9 with 252) | **none** — max d in the corridor is 6.0 < 12.47; the whole cross-section sits inside both halos | **none** — below-50 needs d > 6.002 m; the corridor's best point is 6.0. The centreline sits *on* the 50 line |
| 12 m | 4.0 (corrected) | 6.0 m | **0** | **4.0 m wide** (\|y\| < 2.0) | the whole corridor except the inscribed bands at the walls |
| 15 m | 12.47 (current) | 7.5 m | **17.0** | **none** — 2 × 12.47 m of halo still overlaps a 15 m corridor | **~3.0 m wide** (\|y\| < 1.50) |
| 15 m | 4.0 (corrected) | 7.5 m | **0** | **7.0 m wide** (\|y\| < 3.5) | the whole corridor except the inscribed bands |

**Read:** widening alone (15 m, old radius) cuts the centreline cost 50 → 17
but leaves *no* zero-cost channel — the ghost walls still meet in the middle,
exactly Grok's coupling point. The radius correction alone (12 m, 4.0 m)
zeroes the centreline. Only the pair gives a 7.0 m band of genuinely free
road down the middle of the strip.

## 2. Initial cost at the spawn poses — the 2×2 "before/after" numbers

All four rungs (@2/@4/@5/@6) spawn at the **same** placement pose (4150, 0);
only the commanded speed differs. The walls are continuous at x = 4150 (the
gap is at the gate, x ∈ [4294, 4306]), so the spawn centre-cell cost equals
the centreline cost of §1:

| Spawn pose (all rungs) | 12 m, R 12.47 | 15 m, R 12.47 | 12 m, R 4.0 | 15 m, R 4.0 |
|---|---|---|---|---|
| (4150, 0) — @2, @4, @5, @6 | **50.1** | **17.0** | **0** | **0** |

Notes: (a) the footprint's *edge* cells at spawn sit 2.25 m (12 m) / 3.75 m
(15 m) from the wall face — inside/at the inscribed distance, so edge cells
read 253 under both radii in both widths. That is normal inscribed behaviour
and is **not** the throw condition: RPP throws only on a projected footprint
pose touching a 254 cell (KNOWN-SOLVES Q1). The pin was never the spawn
cell's cost — it is the projection geometry of §4. (b) These centre-cell
numbers are the ones the runner should log per run in the widened build
(Grok's start-pose cost instrument): the predicted before/after pair at the
spawn is **50 → 0**.

## 3. The gate trap — front-corner sweep vs yaw at the people-zone polygon

Recorded model (KNOWN-SOLVES-v19 Q1): a yawed truck's front corners sweep
laterally by ≈ 6.5 · sin(Δyaw) (half-length × sin yaw, rotation about the
centre). The sweep crosses the per-side clearance — putting a corner into a
wall cell, where a projected footprint pose reads 254 and RPP throws — at:

| Corridor | Clearance | Δyaw_crit = asin(clearance / 6.5) | Verdict vs record |
|---|---|---|---|
| 12 m | 2.25 m | **20.25°** | ✓ reproduces the recorded **≈ 20.2°** claim (v19 @2 stalled at 20.458°, on the threshold) |
| 15 m | 3.75 m | **35.23°** | new — the widened threshold |

Cross-check with the exact rectangle (corner extent E(θ) = 6.5·sinθ +
3.75·cosθ, first crossing of the wall-face half-width): 12 m → 23.1°;
15 m → 58.1° (the corner's maximum possible extent is 7.504 m, the
half-diagonal, reached at 60°). The recorded model is the *conservative*
one at both widths — it trips earlier than the exact corner geometry — so
the 35.2° figure understates the true headroom; the claim below uses the
conservative number.

**Read:** every stall yaw ever recorded on the strip (max 20.458°, v19 @2)
sits below the widened threshold with **14.8° of margin**; the stability bar
itself is \|yaw\| ≤ 10°, so a truck merely passing its own bar now crosses
the gate with 25° of geometric headroom instead of 10.2°. The trap is not
abolished — a yaw excursion past 35.2° would re-arm it — but it is removed
from the entire recorded operating envelope. The limit cycle that *feeds*
yaw into the trap is a separate problem (the lookahead rung), and this
replay does not claim width fixes it; width raises the price of the cycle's
worst excursions from "stall" to "nothing happens."

## 4. The spawn pin — RPP projection recompute for 15 m + corrected radius

Recorded model (KNOWN-SOLVES-v19 Q3): at spawn v = 0, the carrot clamps to
5.4 m; the projection arc is min(v_reg × 1.0 s, 5.4 m); the arc rotates the
virtual footprint by Δyaw = arc / 12.47 rad; corner sweep = 6.5 · sin(Δyaw);
throw iff sweep > clearance. The widened build changes only the clearance
(2.25 → 3.75 m). The corrected radius does **not** enter this arithmetic at
all — the throw is a 254-contact test, and 253-grade cost never throws —
which is itself a finding: **the pin is a width problem, not a cost
problem.**

| Rung | Arc | Δyaw in projection | Corner sweep | 12 m (clr 2.25) | 15 m (clr 3.75) |
|---|---|---|---|---|---|
| @2 | 2.0 m | 9.2° | 1.04 m | clear (+1.21) | **clear (+2.71)** |
| @3 | 3.0 m | 13.8° | 1.55 m | clear (+0.70) | **clear (+2.20)** |
| @4 | 4.0 m | 18.4° | 2.05 m | clear, marginal (+0.20) | **clear (+1.70)** |
| @5 | 5.4 m (carrot-capped) | 24.8° | 2.73 m | **CLIP (−0.48) — frozen from cycle 1** | **clear (+1.02)** |
| @6 | 5.4 m (carrot-capped) | 24.8° | 2.73 m | **CLIP (−0.48) — frozen from cycle 1** | **clear (+1.02)** |

Stronger form of the same result: at 15 m the sweep reaches the 3.75 m
clearance only at an arc of **7.67 m** — longer than the 5.4 m carrot cap,
the longest projection the checker can ever draw at spawn. Under the
recorded model, **no spawn projection at any commanded speed can touch a
wall cell on the 15 m strip.** Placement scatter eats margin but does not
close it: v19's worst recorded placement error (dyaw 0.0285 rad ≈ 1.63°)
pre-rotates the footprint, leaving ≈ 8.8° of angular headroom at @5/@6
against the 10.4° the geometry provides.

## Bottom line

**Yes — on paper, 15 m + corrected radius disarms both mechanisms, and the
two fixes divide the work cleanly:**

- **The pin is killed by the width alone.** Clearance 2.25 → 3.75 m moves
  every rung's spawn projection from clip-or-marginal to clear, with the
  longest possible projection (5.4 m) a full metre short of the wall. The
  corrected radius is irrelevant to the pin — it was never a cost effect.
- **The trap is disarmed for the recorded envelope by the width, and its
  cost-space half is removed by the radius.** The corner-sweep threshold
  rises 20.2° → 35.2° (conservative model; 58.1° exact), above every yaw
  the strip has ever produced. Simultaneously the corrected radius takes
  the gate approach's ambient cost field from a saturated corridor
  (centreline 50, no free channel, halos overlapping) to a 7.0 m zero-cost
  channel — so the planner's line through the gate is priced by the zone
  layer's states (40/120/254), not by wall halo.
- **Neither fix alone does both jobs.** 15 m with the old radius still has
  no zero-cost channel (centreline 17, halos overlapping) — the
  15 m + old-radius cell of the 2×2 is predicted to *drive* (pin and trap
  geometrically clear) but on a still-saturated cost field; 12 m with the
  corrected radius zeroes the costs but leaves @5/@6 pinned and the trap
  armed at 20.2°. That is the desk form of Grok's coupling point, and it
  makes the 2×2's four cells genuinely independent evidence.

**What this replay does NOT claim:** the yaw limit cycle itself (a
control-margin problem — the lookahead rung's claim, untouched here); the
spawn-curvature assumption R_spawn = 12.47 m, which is the recorded model's
load-bearing input and remains falsifiable from bundle logs per
KNOWN-SOLVES Q3; and any behaviour of the composed field at the gate gap
jambs beyond the corner-sweep model. The widened build's Phase 0 (0b
sampled-cell audit on the real composed costmap + the sweep itself) is
where these numbers go to be graded (a) or corrected.
