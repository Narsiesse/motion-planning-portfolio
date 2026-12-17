# CommonRoad — First Run Against a REAL Public Scenario (2026-11-16)


**Outcome in one line:** a real public scenario — **DEU_A9-2_1_T-1**,
a 2020a highway scenario from the official CommonRoad scenario
repository — was downloaded, loaded, and parsed, and the official
drivability checker ran end to end on the starter's baseline
trajectory. The baseline was **collision-free, road-compliant, and
kinematically feasible (car and truck parameter sets), but it did
NOT reach the goal** — the correct audit classification is
**GOAL_MISS**. The starter script's own printed classification
overstates this (it printed a soft "PASS"); that defect was found
by this run, is analysed below, and is reported here rather than
smoothed over. No PASS is claimed for this run beyond the
individual verdicts that actually returned True.

---

## The scenario (real, public, identified)

| Field | Value |
|---|---|
| Scenario ID / benchmark ID | **DEU_A9-2_1_T-1** |
| Source | Official CommonRoad scenarios repository, `gitlab.lrz.de/tum-cps/commonroad-scenarios` |
| Repo path | `scenarios/recorded/hand-crafted/DEU_A9-2_1_T-1.xml` |
| Branch fetched | `2020a_scenarios` (the repo's default branch), via the GitLab repository-files API, 2026-11-16 |
| File size | 65,703 bytes |
| XML header | `commonRoadVersion="2020a"`, authors Mona Beikirch, Markus Koschi, Sebastian Lutz (Technical University of Munich), source "Bing Maps", header date 2020-11-16 |
| Scenario tags | speed_limit, highway, parallel_lanes, comfort, **lane_change**, multi_lane, no_oncoming_traffic |

**Parsed content** (read back with commonroad-io in the run
environment):

- `dt` = 0.1 s; **3 lanelets** (30622, 30624, 30626);
  **2 dynamic obstacles, 0 static obstacles**;
  **1 planning problem** (id 10).
- Initial state: position (0, 0), orientation 0, **velocity
  33.0 m/s** (~119 km/h — an Autobahn scenario).
- Dynamic obstacles: id 1 at (21.38, 3.74) at 35.0 m/s;
  id 2 at (26.75, −3.34) at 27.0 m/s.
- Goal: a polygon centred at **(174.07, −1.82)**, on lanelet
  **30622**, to be reached within time steps **0–50**. (Goal
  geometry read back in a separate inspection snippet in the same
  environment; a first probe used a wrong attribute name for the
  goal region and errored — the read-back was completed via the
  stored attribute. The checker run itself was unaffected.)

## Environment (the recorded working pin, verified present)

Sandbox venv (the smoke run's environment, reused), Python 3.12.3.
`pip list` verified on 2026-11-16 to match the README's recorded
pin set exactly — no reinstall was needed or performed:

```
commonroad-io                  2024.3
commonroad-drivability-checker 2025.4.0
commonroad-clcs                2025.2.0
commonroad-vehicle-models      3.0.2
triangle                       20250106
osqp                           0.6.7.post3
```

## What ran, exactly

```
python3 audit_starter.py /tmp/cr_real/DEU_A9-2_1_T-1.xml
```
(run with the venv's python; the downloaded XML was held in
sandbox scratch at `/tmp/cr_real/`, not in this staging folder —
re-fetch it from the repo path above.)

Exit code: **0**. The starter loaded the scenario through its
argument path (the path the README listed as written-but-unexercised),
built its standard baseline — **kinematic single-track forward
simulation, zero steering / zero acceleration inputs, 51 states** —
and ran every checker verdict separately, as designed.

Baseline result: final position **(165.0, 0.0)** — straight ahead
at the initial 33.0 m/s for the full 5.0 s window, holding y = 0.

## Checker verdicts (verbatim structured output)

```json
{
  "checker_available": true,
  "solved_all_problems": true,
  "starts_at_correct_state": true,
  "goal_reached": "UNAVAILABLE",
  "obstacle_collision": false,
  "ego_collision": false,
  "boundary_collision": false,
  "solution_feasible": true,
  "valid_solution": "UNAVAILABLE",
  "tr1_cost_raw": "Total costs for benchmark KS1:TR1:DEU_A9-2_1_T-1:2020a:\n9.228398999921161\nPartial costs for solution of planning problem 10:\nJlon:\t1.1986768324104955e-09\nSR:\t0.0\nD:\t6.81544398823045\nLC:\t2.4129550104920345",
  "truck_ks_feasible_PROPOSED": true,
  "classification": "PASS (per-check verdicts; combined valid_solution unavailable)"
}
```

Notes the starter recorded alongside:

```
goal_reached:   GoalNotReachedException: Ego vehicle has not reached
                the goal in planning planning problem solution 10.
valid_solution: GoalNotReachedException: Ego vehicle has not reached
                the goal in planning planning problem solution 10.
```

stderr carried only the nanobind "leaked instances" warnings from
the checker's compiled collision module at exit — cosmetic, the
same class of warning recorded in the smoke run.

## The honest classification: GOAL_MISS — and a defect found in the starter

Read the verdicts one by one, which is the audit's whole method:

- **Collision-free:** obstacle, ego, and boundary collision checks
  all returned False. The straight baseline passed between the two
  dynamic obstacles and stayed on the road.
- **Kinematically feasible:** `solution_feasible` True under the
  Ford Escort KS parameter set, and the proposed truck re-grade
  (`truck_ks_feasible_PROPOSED`) also True — expected for a
  straight line, and it confirms the re-grade executes on a real
  scenario, not just the built-in toy.
- **TR1 cost computed:** total **9.228** (Jlon ≈ 0, SR = 0,
  D = 6.815 obstacle-distance term, LC = 2.413 lane-centre term) —
  the cost machinery runs on a real benchmark ID.
- **Goal NOT reached.** In drivability-checker 2025.4.0,
  `solution_checker.goal_reached()` does not return False when
  the goal is missed — it **raises `GoalNotReachedException`**.
  The starter's per-check recorder caught the exception and stored
  `"UNAVAILABLE"`, and the combined `valid_solution()` died on the
  same exception internally. The exception text is unambiguous:
  the ego has not reached the goal.
- Note also `solved_all_problems: true` — returned True by this
  checker version even with the goal unreached. One more reason
  this audit decomposes verdicts instead of trusting any single
  one.

**Why the miss is the correct outcome, not a surprise:** the goal
polygon sits at x ≈ 174.1 in the adjacent lane (centre y ≈ −1.82,
lanelet 30622); the baseline ended at (165.0, 0.0) — short of the
goal in x and a lane over in y. The scenario is tagged
**lane_change**. A zero-input, hold-your-lane baseline cannot
solve a lane-change problem; it was naive on purpose, and on a
real scenario its naivety now has a name in the taxonomy:
**GOAL_MISS**.

**The defect this run exposed (in `audit_starter.py`, not in the
checker):** `classify()` tests `verdicts.get("goal_reached") is
False` for the GOAL_MISS branch — but the recorded value here is
the *string* `"UNAVAILABLE"`, not False. Execution fell through to
the final branch, `if feasible and verdicts.get("goal_reached")`,
where the non-empty string `"UNAVAILABLE"` is truthy — so the
starter printed `PASS (per-check verdicts; combined
valid_solution unavailable)` for a trajectory that did not reach
its goal. On the built-in minimal scenario the goal *was* reached,
so this path never fired in the smoke run; only a real scenario
with an unreached goal could expose it. **The starter's printed
classification for this run is wrong; the correct classification
is GOAL_MISS, and this report supersedes the printed line.**

Recommended fix, recorded for the joint review — **not applied
here**: in the `goal_reached` record, catch
`GoalNotReachedException` specifically and store `False` (it is a
verdict, not an unavailability). With False stored, `classify()`
returns GOAL_MISS correctly and `valid_solution`'s UNAVAILABLE
remains honestly explained by the same note.

## What this run closes, and what it does not

**Closed:**

- The README's open TO-VERIFY — *"loading a downloaded public
  scenario is the starter's argument path … not yet exercised
  against a real scenario file"* — is now exercised end to end:
  download → parse → baseline → decomposed verdicts → TR1 cost →
  truck feasibility re-grade, all on a real public scenario.
- The failure taxonomy now has a second verified member on real
  data: GOAL_MISS (alongside the synthetic PASS and the synthetic
  teleport KINEMATIC_INFEASIBLE from the smoke run).

**Still scaffold-only / not done (unchanged from the README):**

- **No real planner has been run.** FRENETIX has still not been
  installed or executed. The trajectory graded here is the
  starter's zero-input straight line — the audit machine was the
  thing being tested, not any planner.
- The truck layer remains feasibility-only; no full truck
  solution re-grade (footprint, boundary, goal) exists.
- TIMEOUT remains taxonomy-only; batch running and
  per-scenario-type aggregation are not built.
- The `classify()` fix above is recommended, not applied.
- The 83/96/<45 feasibility figures in the README remain
  TO-VERIFY before any use outside this staging folder.

*Assistance note (standing method): this build was produced with AI assistance, directed and reviewed by Narsiesse — the same method statement carried across the portfolio.*

---

## FIX APPLIED — joint review, Nov 16, 2026, 21:05 (his approval)

The recommended fix above was reviewed jointly (defect walked with
coordinates: `record()` at the goal_reached call, `classify()` lines
253/257) and **applied on Narsiesse's word** the same evening.

**The change** (one recording site in `audit_starter.py`): `goal_reached`
is no longer recorded through the generic `record()` helper. It is
recorded by a dedicated block that catches
`solution_checker.GoalNotReachedException` specifically and stores
`False` — the verdict it is — with the exception text kept in the
notes. Any other exception still stores `"UNAVAILABLE"`. Nothing else
in the file changed; `classify()` needed no edit once the verdict is
stored honestly.

**Verification, same evening** (environment rebuilt to the recorded
pins; scenario re-fetched from the same GitLab path — 65,703 bytes,
identical header):

- Real scenario DEU_A9-2_1_T-1: `"goal_reached": false`,
  `"classification": "GOAL_MISS"` — the printed line now matches the
  honest classification this report established.
- Every other verdict identical to the pre-fix run: collisions false
  ×3, `solution_feasible` true, truck re-grade true, TR1 total
  9.228398999921161 (digit-for-digit), `valid_solution` still
  `"UNAVAILABLE"` with the same exception note, final position
  (165.0, 0.0). Exit code 0.
- Regression: the built-in minimal scenario still classifies
  **PASS** — the reached-goal path is untouched by the change.

The defect item is CLOSED. The starter's remaining open items are
unchanged (no real planner run; truck layer feasibility-only;
TIMEOUT taxonomy-only; the 83/96/<45 figures still TO-VERIFY).
