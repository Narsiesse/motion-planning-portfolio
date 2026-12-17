# CommonRoad — Independent Drivability-Checker Audit of Released Planners


Showpiece staging piece, built 2026-11-16. Nothing here is published, pushed, or part of any repository.

---

## What CommonRoad is

CommonRoad (Technical University of Munich) is a benchmark suite for motion planning on roads. Each scenario is a self-contained planning problem — an XML file carrying the lanelet road network, the obstacles (static and dynamic), and a goal region. A planner's output counts as a *solution* only if the official **CommonRoad Drivability Checker** verifies all three of:

1. **Collision-free** — the ego vehicle never overlaps an obstacle.
2. **Kinematically feasible** — the trajectory can be executed by a kinematic single-track (bicycle) vehicle model, parameterised from a real Ford Escort. A path can be collision-free and still be something no car could drive; only this check catches that.
3. **Road-compliant** — the trajectory stays within the road boundaries.

Solutions that pass and reach the goal are ranked by the **TR1 cost function**, which combines longitudinal jerk, steering rate, lane-centre offset, and obstacle distance. Feasibility grading is this benchmark's native language: a trajectory is feasible or it is not, under a named vehicle model, by a named checker — never "good" or "bad" by opinion.

The evaluation protocol is modest by design: a desktop Intel Core i7, at most **2 cores**, a **6-hour timeout**, CPU-only, no GPU. That is why this whole piece runs on a CPU Colab runtime.

## Published reference points (the numbers this audit speaks to)

| Reference point | Figure | Source, as described |
|---|---|---|
| 2024 competition, cross-year comparison on interactive benchmarks | **TUM-2024 solved 243 of 360**; **SB-2023 (Stony Brook, 2023 winner) solved 186**; **62 solved by neither** | Results of the 2024 CommonRoad Motion Planning Competition for Autonomous Vehicles (Huang et al., TUM; arXiv:2512.19564). Same report: TUM-2024 achieved substantially higher scenario coverage within the fixed compute budget, while SB-2023 produced lower TR1 costs on the benchmarks both solved. |
| Shared-benchmark cost comparison | On the **131 benchmarks solved by both**, SB-2023's mean TR1 cost was **~40% lower** than TUM-2024's | Same 2024 competition report. Coverage and cost pull in opposite directions — which is exactly why a single headline number hides the story. |
| FRENETIX planner (open-source, TUM AVS) | **88% success on 1,750 scenarios** (1,539 solved; the rest infeasible, collisions, or over the time limit — with no published split between those three) | Trauth et al., "FRENETIX: A High-Performance and Modular Motion Planning Framework for Autonomous Driving" (arXiv:2402.01443; IEEE Access 2024), and the 2023 competition results report (arXiv:2411.06425), which repeats the 1,539 / 1,750 figure. |
| Risk-aware planner study, 1,000 scenarios graded with the drivability checker | Feasibility rates: **Frenetix 83%**, the authors' **hybrid 96%**, a **learned-primitive variant under 45%** (over 55% of its scenarios violating vehicle constraints) | 2025/26 TUM risk-aware-planner paper grading 1,000 CommonRoad scenarios with the drivability checker (research notes, Nov 16, 2026). TO-VERIFY before any external use: exact paper title/venue and whether the 83/96/<45 split uses the same scenario subset for all three planners. |

Read together, the rows show the soft spot: the field publishes *how many* and *at what cost*, but not *which kind of failure* the failures are. A planner at 83% feasibility could be failing on collisions (a safety story), on kinematic infeasibility (a vehicle-model story — the learned-primitive row hints at exactly this), or on goal-misses and timeouts (a search/completeness story). Three different fixes — and the published numbers cannot tell them apart.

## The build: a per-failure-type audit

This piece builds the machine that can tell them apart:

- Run a planner (target: the open-source FRENETIX planner) over **public** CommonRoad scenarios.
- Judge **every** output trajectory with the official drivability checker — but call the checker's verdicts **one at a time**, not as one combined pass/fail.
- Decompose every failure by type: **COLLISION** vs **KINEMATIC_INFEASIBLE** vs **GOAL_MISS** vs **ROAD_NONCOMPLIANT** vs **TIMEOUT**, per scenario type.
- Report the decomposition next to the published reference points above (243/186 coverage, ~40% TR1 gap on shared solves, FRENETIX 88%, feasibility 83/96/<45).

**The unpublished part:** nobody has published that failure-type decomposition for the open-source FRENETIX planner across the public scenario database. The 88% and 83% figures exist; the split underneath them does not.

**Proposed second layer (scaffolded, marked as proposed):** the benchmark grades every trajectory against a passenger-car parameter set (Ford Escort). The checker's parameter library also ships a **TRUCK** set (`VehicleType.TRUCK`, kinematic single-track). Re-grade "feasible" car trajectories under the truck parameters and ask: *does a feasible car trajectory stay feasible for a long-wheelbase vehicle?* In this build, the feasibility-only version of that re-grade **runs** (see Status); the full solution-level re-grade (truck collision footprint, boundary, goal) is scaffold-only and is not claimed.

## Files in this staging folder

- `README.md` — this file.
- `commonroad-audit.ipynb` — Colab notebook (CPU runtime is fine — the benchmark protocol itself is CPU-only). Installs the pinned packages, builds a minimal scenario, runs the checker verdict-by-verdict, breaks a trajectory on purpose, and runs the truck feasibility re-grade.
- `audit_starter.py` — standalone starter. Loads a scenario XML given as a command-line argument; if none is given, looks for a scenario bundled with the installed packages, else constructs the built-in minimal scenario. Generates the naive constant-velocity baseline, runs the checker if importable, and prints the structured verdict plus the failure-type classification. Without the packages installed it degrades honestly to a `LOAD_ERROR` report naming the exact import failure (verified).
- `smoke_run.log` — the full local smoke-run record: installs, the version-incompatibility failure and its fix, the starter run, the no-packages degradation run, and the notebook execution.

## Licence

CommonRoad tooling (`commonroad-io`, `commonroad-drivability-checker`) is **BSD-3-Clause**. Caveat that must travel with any use: the road-boundary check bundles the third-party **Triangle** library (Jonathan Shewchuk's Triangle, via the pip package `triangle`) — **free for research, not for commercial products without a licence**. This was not abstract in the smoke run: without `triangle` installed, the boundary check raises an exception naming exactly that licence situation (see Status).

## Limitation

The final competition ranking runs on **non-public interactive scenarios**. A local reproduction can only target the **public scenario set plus the published protocol** (2 cores, 6-hour timeout, i7-class desktop, TR1 cost, official checker). Any audit result from this build is a statement about planner behaviour on the public set, not a reproduction of the official ranking.

---

## Status — honest record of the local smoke run (2026-11-16)

**The checker itself ran locally. End to end. This is a real run, not a plan.**

Environment: sandbox venv, Python 3.12.3. Full record in `smoke_run.log`.

**What installed:**

- `commonroad-io` — first installed at latest, **2026.1**.
- `commonroad-drivability-checker` — **2025.4.0**, installed cleanly.
- Then, for the full verdict set: `commonroad-clcs` **2025.2.0** and `triangle` **20250106**.

**What failed first, verbatim, and the fix:**

- With `commonroad-io 2026.1`, importing the checker failed: `ModuleNotFoundError: No module named 'commonroad.geometry.shape'`. The checker's 2025.4.0 metadata declares only `commonroad-io>=2023.1` with no upper bound, but 2026.1 moved that module. **Fix: pin `commonroad-io==2024.3`.** After the downgrade, every `commonroad_dc` import succeeds. The notebook and starter both carry this pin — an unpinned `pip install commonroad-io` today produces a broken checker, silently plausible until import time.
- Without `triangle`: the boundary check raised `Exception: This operation requires a non-free third-party python package triangle to be installed... Please refer to its license agreement for more details.` — and the combined `valid_solution()` call **died inside that check** instead of returning False. That behaviour is itself an audit finding, and it is why this build calls each verdict separately.
- Without `commonroad-clcs`: TR1 cost evaluation raised `ImportError: The CommonRoad Curvilinear Coordinate System package is required to use the RouteMatcher. Please install via 'pip install commonroad-clcs'.`
- First version of the built-in minimal scenario placed the ego at x = 0; the boundary check (with Triangle installed) raised a `CollisionException` because the ego footprint extends past the lanelet's start edge. The checker was right. Scenario fixed by starting the ego at x = 10 m.

**What the checker returned (final full run of `audit_starter.py`, exit code 0):**

```json
{
  "checker_available": true,
  "solved_all_problems": true,
  "starts_at_correct_state": true,
  "goal_reached": true,
  "obstacle_collision": false,
  "ego_collision": false,
  "boundary_collision": false,
  "solution_feasible": true,
  "valid_solution": true,
  "tr1_cost_raw": "Total costs for benchmark KS1:TR1:ZAM_Audit-1_1_T-1:2020a:\n4.005313555974495e-24\nPartial costs for solution of planning problem 1:\nJlon:\t4.00530976944215e-24\nSR:\t0.0\nD:\t0.0\nLC:\t3.7865323450608565e-30",
  "truck_ks_feasible_PROPOSED": true,
  "classification": "PASS"
}
```

TR1 cost ≈ 4.0e-24 is effectively zero, which is the correct answer for a perfectly straight, constant-speed, zero-jerk trajectory — the cost function agreeing with the obvious is a calibration check, not a result to brag about.

**Failure decomposition, verified in the other direction:** a trajectory with an instant 2 m sideways teleport at step 10 returned `trajectory_feasibility = False` under both the Ford Escort and the TRUCK parameter sets, and classifies as `KINEMATIC_INFEASIBLE`. The audit machine says PASS when it should and names the right failure when it shouldn't.

**Notebook verification:** `python3 -m json.tool` passes; `ast.parse` passes on all code cells and on `audit_starter.py`; the notebook's code cells (minus the pip-install cell) were executed in the same venv and produced the same verdicts, including the teleport catch and the truck re-grade table. Colab upload route per standing practice: download the `.ipynb` without opening it, then in Colab use File > Upload notebook, pick the file, Run all.

**What is still scaffold-only (not done, not claimed):**

- No real planner has been run. FRENETIX has not been installed or executed; the baseline here is a zero-input straight line.
- No public scenario XML has been loaded yet — neither installed package bundles one (verified by search of both package trees), so the smoke run used the built-in minimal scenario. Loading a downloaded public scenario is the starter's argument path, written and import-checked but **not yet exercised against a real scenario file (TO-VERIFY)**.
- TIMEOUT exists in the failure taxonomy only; there is no planner loop or time budget in the starter to time out.
- The truck layer re-checks kinematic feasibility only. Full truck solution re-grading (collision footprint, boundary, goal) is proposed, not built.
- The 83/96/<45 feasibility figures are carried from Nov 16 research notes; the exact source paper details are TO-VERIFY before any use outside this staging folder.
- Batch running, per-scenario-type aggregation, and any results table: not built. That is the audit itself, and it starts only after review.

*Assistance note (standing method): this build was produced with AI assistance, directed and reviewed by Narsiesse — the same method statement carried across the portfolio.*
