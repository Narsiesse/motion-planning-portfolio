# Wiser run — Dec 3, 2026 (build wave)

**His label (Dec 3, 22:29 ruling): this run is Wiser V2.** The folder keeps its run5 name; in every record the run is cited as Wiser V2. Not to be confused with V9 (= FROBI, the island build) — two separate builds, two separate yards.

**Design rule (his, Dec 3, 22:30): obstacles are DO-NOT-HIT — hard blocked cells only.** No penalty dials, no soft costs in this build: trailers, buildings — blocked, never priced. Verified against the code at the desk Dec 3: the only "penalty" text in the run/planner code is the comment quoting his standing rule ("100% penalty, never a soft cost"); obstacles are implemented and graded as blocked cells.

**What this is:** Wiser Run 5 — the path search over the yard as his Dec 2, 2026 ground measurements fixed it, with the full trailer set placed as do-not-hit blocked ground, searched with the footprint-aware planner. A numbered run in the Wiser line (Runs 2–4 in this folder), packaged in the footprint package's pattern: `code/wiser_run5.py` + `run_all.py` (one command, headless, log in `run-output/run_log.txt`, resumable via stage markers), route artefact `run-output/route.json`, map `run-output/wiser-run5-map.svg`, summary `run-output/wiser_run5_summary.json`.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

## Yard provenance

The yard is the Run 4 world: the Run 2 yard (rebuilt Nov 17, 2026 on his own drawn line; frame 206 × 157 m, 1 m grid) with the entry-stretch trailer row replaced by his Dec 2, 2026 night-shift measurements. His ground measurements govern because the satellite images do not show enough — trailers under tree cover are invisible from above (his ruling, Dec 2). This run does not re-derive the world: the script loads `wiser-run4.py` itself and checks the searched world against it cell by cell — **WORLD CHECK: equal, 8,908 blocked cells** — so the world searched here is the record's own world, not a copy of a copy.

Per-item sources:

- **Entry-stretch trailer row (the turn / elbow row):** his Dec 2, 2026 on-site count from the cab — **13 reefers, 53 ft each**, gaps **2–4 ft** (0.6–1.2 m), a solid row with no truck-passable gap anywhere; the **four at the east end, on the bend, have been there a long time and match the aerial photos** and are the reference anchors. Recorded in `files/open-board-nov29.md` (Dec 2, 23:58 EST entry) and built into Run 4 (`wiser-run4/wiser-run4-note.md`).
- **The 3rd/4th-trailer gap question:** Run 3 (Dec 1) modelled four trailers at 0.5 m spacing from a Feb 2022 still; its A* threaded a 1-cell slot at x=116 between the 3rd and 4th modelled trailers. His Dec 2 ground truth replaced the photo read: the real row is 13 and solid — the slot is a grid artefact (the 0.9 m modelled gap still rounds to one free column at x=116), not a real through-gap. Run 5 grades that artefact physically (below).
- **Pacing cross-check:** his 25-pace average (two walks, Dec 2) from the building to the first roof ≈ 18.5 m at his height-estimated pace (~0.74 m, from 5'9"); the row's west end at x 70 sits within ~2 m of the ~x 72 the pacing predicts. Labelled agreement, not a fit (Run 4 note). The 25-pace line's endpoints are still his to pin exactly — named here as the one unpinned item; it does not move the row, which is anchored on the bend end.
- **Everything else in the yard** (plant building, docked rows, stored blocks, small detached building, fences and gates, the grade at the south foot): as modelled since Run 2 from his drawn line, unchanged in Runs 3–4, carried unchanged here.

## Trailer set provenance — ground knowledge, per his rule

His standing Wiser rule: trailers = hard constraint, 100% penalty, never priced as soft cost, never sourced from the satellite image alone. In this build every trailer cell is in the planner's blocked set (verified in-run: all 3,282 trailer cells ⊆ blocked set), and grade (a) tests the routes against the trailer set specifically.

| Set | Placed | Source |
|---|---|---|
| Entry row at the turn | **13 individual reefers**, 3 m wide × 16 m long each, band y 100..115, starts x 70, 74, 78, 82, 86, 90, 94, 98, 101, 105, 109, 113, 117 (pitch 3.9 m = 3 m unit + 0.9 m gap, the middle of his 2–4 ft band), anchored on the east end x 117..119 (the bend anchors) — 624 cells | His Dec 2, 2026 on-site count and spacing, from the cab (ground knowledge) |
| Docked trailers along the building's east wall | **2 blocks** as modelled since Run 2 — (40,102)–(54,148) north of the empty bay, (40,56)–(54,90) south of it — 1,230 cells | His drawn line (Run 2, Nov 17, 2026). The record carries these as whole docked rows, not individual units; **no per-unit count for them exists in the record and none is invented here** |
| Stored trailers near the trees, east side | **2 blocks** as modelled since Run 2 — (172,96)–(192,132), (172,58)–(192,88) — 1,428 cells | His drawn line (Run 2); the lane runs west of them |

Total trailer ground: **3,282 cells**.

## Planner used — and why

**The footprint-aware A*** from tonight's `wiser-footprint/` package. Its world fits this run's yard exactly — it is fill-for-fill the Run 4 world (proven by the in-run WORLD CHECK against `wiser-run4.py`, not assumed) — and its scenario is this run's scenario: the entry leg, GATE_IN (75, 150) → STOP (150, 66). It plans over (cell, travel direction, trailer-heading bucket) with both real rectangles (tractor 6.0 × 2.6 m, trailer 16.15 × 2.6 m) checked at every pose, a 0.4 m planner safety margin, and a 45° planning articulation margin (5° under his 50° line). The Runs 2–4 point A* is run alongside as the comparison, and his road (the entry preset) is the reference — the Runs 3–4 comparison structure.

## Result

```
GetDistance check (FROBI house numbers): 34 28 (expect 34 28)
WORLD CHECK: footprint-package world == wiser-run4.py blocked set: True (8908 blocked cells)
TRAILER SET: 13 entry-row reefers (624 cells), docked blocks 2 (1230 cells),
  stored blocks 2 (1428 cells); total trailer cells 3282; all blocked: True
HIS ROAD (entry preset): 137 steps, cost 1458
POINT A* (Runs 2-4 machinery): 92 steps, cost 1188
FOOTPRINT A* (this run): 102 steps, cost 1248 (5794 expansions)
```

**Route found.** The footprint planner's route: diagonal to the row's north side, a wide swing around its **east end** (through (135, 107)), south on x=135, diagonal into the stop point (150, 66). Full path in `run-output/route.json`.

## The grade — by outcome

**(a) No routing over trailer ground.**

- **This run's route (footprint planner): PASS.** Path cells on trailer ground: **0**. Swept footprint vs the trailer set alone: **0 contact poses of 523**, minimum trailer clearance **0.20 m** (at the trailer, mid-swing by the row's east end), peak articulation **44.8°** — under his 50° line. Against the full blocked set the same sweep gives 0 contacts of 523, min clearance 0.20 m.
- **The comparison convicts the point planner, again and harder:** its path cells also touch 0 trailer cells — the failure is at footprint level. Swept vs trailer ground: **195 contact poses of 503**, min trailer clearance **0.00 m**, peak articulation **51.8°** (over the line). First contact: **tractor at hitch (105.5, 119.5) against trailer cell (109, 115)** — the nose is already over the row before the x=116 slot is even reached. A point fits through a 3 ft gap; the combo does not.
- **His road:** 0 trailer cells, 0 contact poses of 593, min trailer clearance **4.35 m**, peak articulation **30.8°** — the comfortable drive, as in Runs 2–4.

**(b) Comparison against the path he actually drives.** His road is the reference: **137 steps, cost 1458** — reproduced in this run, not quoted. The footprint route costs **1248 — 210 less than his road** — and is the cheapest route the full-size combo can actually drive on this yard. The point A*'s 1188 (−270) is not a real price: it is 60 cheaper than the footprint route only because it drives through the trailer row's ground (195 contact poses). The footprint planner's extra 60 over the dogleg is spent in exactly the place the dogleg was cheating: swinging around the east end of the row instead of through it.

## Verification grade

**Grade (a)** — ran here end-to-end at this desk: `python3 run_all.py` completed with SMOKE PASS and end state "all stages done or gate-stopped" (log in `run-output/run_log.txt`); a second `run_all.py` run printed `SKIP (marker exists)` — resumability verified. The smoke is not a rubber stamp: it passes only if the world equals the Run 4 file's blocked set, his road reproduces at 1458, the point record reproduces at 1188, and the footprint route exists with 0 trailer-cell incursions, 0 swept trailer contacts, and swept peak articulation ≤ 50°. Stated limits: same 1 m grid and chase-model trailer as Runs 2–4 (no steering-rate or turn-radius model); entry leg only — the back-in / pull-out / exit legs stand as Runs 2–4 recorded them and are not re-planned here; the docked and stored trailer blocks carry no per-unit counts in the record (named above, not invented).

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse
