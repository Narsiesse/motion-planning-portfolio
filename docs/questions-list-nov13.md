# Questions list — all Colabs — Nov 13, 2026

Work through this offline and come back less often. Do a batch, then send ONE message with all the answers in it, short, in your own words. No screenshots back and forth — text only.

Colab steps, every time: download the file WITHOUT opening it, then Colab File > Upload notebook, pick the file, Run all. Never paste .ipynb contents.

NOTE on preset numbers: the preset is changing right now (E=5 bake finishing). Check each run against the numbers printed in that file's README — not against numbers from memory. If a run's numbers don't match its README, say which file, which step, and what it printed.

## ★ INTERVIEW KEEPERS — starred Nov 14 (his yes)

His best own-words answers, starred as they land. At packaging these assemble into interview prep and the demo script — no archaeology.

- ★ **Error vs no path** (Day 9, §3): "An error is a straight fix — obvious, up front, the reason stated so it can be fixed easily. A no path is a troubleshooting exercise." The planner returns NO PATH; he troubleshoots the why and corrects it.
- ★ **RRT doctrine** (§4 / addendum): "RRT good when we do not know the space or yard" — known yard, the driver's preset is truth; unknown yard, RRT explores.
- ★ **A\* and the preset** (§4): A* found the cheapest route, not the successful one; the preset is the driver's experience entering as the ballot.
- ★ **Hybrid A\*** (addendum, Nov 14): better motion cannot fix a wrong objective — cheapest is not the driven path when a set path is ground truth.
- ★ **Coarse / fine** (Day 12, §3): fine buys accuracy at cost; coarse is cheaper but can lose a gap — and he recognized the pattern unprompted inside the FROBI exit solve.

## 1. TODAY — grass-5 run (Days 19–23) — DO FIRST

- File: `days19-23-cost-change.ipynb`
- Change GRASS_PRICE 10 to 5, in the cell `GRASS_PRICE = 10 # the one change: 0 in Scenario 1, 10 in 2`. Nothing else.
- Run it. Check: **15 steps, cost 208**. Trust the TOTAL lines and the checker PASS lines.
- IGNORE the hardcoded "expect" lines (they still say expect 21 / expect 214, 214 vs 318, real total 214). Those are stale labels, not a wrong run.
- Question, in your own words: why does the third route (15 steps, 208) beat the road (214) at grass 5, when at grass 10 the road won?

## 2. E05 / E06 explain-backs

- E05 Q3 (retry — the meaning first): the planner gives back EVERY cell on the route. The code cuts it down to only the direction-change waypoints (the corners). Question: why does the follower only need the turning points, not every cell?
- E06 Q5: what did you learn from Lague, and what did you make your own? (Reworded Nov 14 at his pushback — "borrow" was the wrong word; he learned from a credited teacher.)
- Links: E05 https://youtu.be/dn1XRIaROM4 — E06 https://www.youtube.com/watch?v=T0Qv4-KkAUo

## 3. The Colab redo — one at a time, in order

**Nov 14, his method: Q TIME FIRST.** He is answering each day's
pointed question now, from the list; the hands-on re-run of each
Colab comes LATER, separately. So in this section, "ANSWERED"
means the question is explained in his own words — the re-run
of that notebook stays owed until he does it.

For each: upload, Run all, check it runs clean, then explain it back in your own words (what it does, what changed, what you learned). Files in order: day4-7, day8, day9, days10-11, day12, days13-14, days15-16, days17-18, days19-23, FROBI feasibility, layers, comparison.

Points to hit while you redo:
- Day 8: circle r=1. Point / 1-cell gap = 15 steps; circle / 1-cell gap = no path; circle / 3-cell gap = 15 steps. Why does the circle need the bigger gap? **ANSWERED Nov 14, in his own words — correct and complete:** the point is the object NOT at scale (an idea of the object); the circle is the object AT scale, so the gap must fit the whole body — the reference point can only travel where the full real size fits; he named it himself as the first step toward representing objects accurately in 2D, building toward the grid yard.
- Day 9: edge / invalid start-goal. **ANSWERED Nov 14:** edge half in his own words — correct: a cell whose centre is free but the body hangs outside the fence is NOT usable. Invalid start/goal: right instinct (it would be a collision in the real yard), one correction given — Day 9's planner does not answer "no path"; it stops BEFORE searching with a PLAIN ERROR saying why, because bad input and no-route are different failures with different fixes. **Explain-back completed in his own words Nov 14, 09:19: the error message names the fault accurately ("the start is in the wall"); a bad start means the request is broken, so the fix is a new, valid start position. Day 9 CLOSED.**
- Days 10–11: rectangle 4x2, the whole rectangle must fit every step. (Scenario J notation is broken in the notebook — skip it, don't fix it now.) **PART ANSWERED Nov 14:** unaided, he answered the DAYS 13–14 question early and right — the request must match the facing (a north-facing truck told to travel east would have to SLIDE sideways, which is impossible), and the model's movement rules must match the real vehicle's. Banked as his own statement of why facing enters the model. Coverage check **ANSWERED Nov 14, in his own words:** all 8 covered cells must satisfy the request at every step — an opening must be large enough for the whole body. One light note given: an unfit placement is simply never offered (the route through it does not exist = no path); the plain error is reserved for an invalid start/goal (Day 9's rule). Days 10–11 question CLOSED.
- Day 12: fine vs coarse grid. **ANSWERED Nov 14, in his own words — correct and complete:** fine buys accuracy at more cost (time/work); coarse is cheaper and faster but can lose a gap or fine detail; the trade-off must be understood so the grid is chosen for the goal. His follow-up — "is the localization problem like this?" — answered: the estimator gap was witness COVERAGE (nothing in range on the climb), not resolution; but the MAP side of FROBI is exactly this lesson — the compressed gate cross-section, the raster seam, and photo-grade geometry (coarse) vs his tape (fine). Day 12 CLOSED.
- Days 13–14: state = cell + facing; goal = cell AND facing; goal facing WEST unreachable — why? **DEFERRED Nov 14 (his call): out of context without the notebook in hand — this explain-back rides WITH the Colab re-run for 13–14, not ahead of it. Q time works where his recall is live; the earliest notebooks need the file open.
- Days 15–16: turn = one move, cost 2; turn at (13,6); THREE turns; a zigzag in the grid = an arc in the real world.
- Days 17–18: follower look-ahead 2 vs 4 — why is 2 better for the yard and 4 for a long road turn?
- Days 19–23: see section 1.

## 4. Comparison run + explain-back

- Files: `planner-comparison-tractor/`, `planner-comparison-combo/` (under `planning/flagship-yard/layers/`).
- Run both. Check the preset numbers against the README.
- Questions: why does A* find the 53-step lane run and not the turn? Why does Hybrid find the same lane run? Why does RRT wander (5 seeds, all fail)? Why is the preset the truth here — known yard?
- **A\* + preset ANSWERED Nov 14, in his own words — correct:** A* wants the cheapest path and did what it does; cheapest is not always the successful route, and a more expensive route is not wrong. The preset comes from his driver experience — combos he has watched navigate this yard; his familiarity is the difference maker. It is "his yard," so he can defend the decision directly instead of needing a site visit to verify — the known-yard case. **RRT ANSWERED Nov 14, in his own words — core correct:** it is random exploration by name and nature ("you can't change a leopard's spots"); choosing RRT gives wandering, and if it did not wander, something would be wrong. Explanation given back: it grows a tree toward random points with no cost compass (plain RRT), each seed draws a different path; RRT* rewires toward cheaper parents over time but still optimizes cost to a goal cell, so it converges to the lane run, never the manoeuvre. **Hybrid ANSWERED Nov 14, in his own words — correct:** Hybrid A* is not solving for the known path; it does the opposite — it searches for a cheap path and applies its algorithm. The steering model changes HOW it moves, not WHAT it wants, so the lane run wins again. **Section 4's questions are now all answered.**

## 5. FROBI feasibility run + explain-back

- File: `frobi-feasibility/frobi-feasibility.ipynb`
- Scenario A (PC on the road): no path. Question: why is "no path" a real answer, not an error?
- Scenario B (PC parked): 20 steps, cost 208. Back-up: 5 steps straight south into B7. Checker PASS; doctored total FAIL.
- Question: why is grass a hard no-drive here, not a price?

## 6. Layers 1–10 + Yard B + drive — one at a time

- Each: run it, explain it back. Files under `planning/flagship-yard/layers/` (layer-1-moving-pc, layer-2-grass-penalties, layer-3-tracking-error, layer-4-backup-tracking, layer-5-exit-loop, layer-6-people-and-combos, yard-b-one-quadrant, frobi-yard-b-drive, layer-7-bay7-dock, layer-9-night-rain-visibility, layer-8-one-in-one-out, layer-10-about-to-enter-b7).
- One-change exercises — predict FIRST, then run, then explain (answers withheld):
  - Layer 2 (grass penalties): grass 20 — which wins, road or shortcut?
  - Layer 7 (Bay 7 dock): dock with lock overridden AND chocks set — pass or fail?
  - Layer 9 (night rain): see_every = 2, push 0.2 — biggest error?
  - (Yard B one-change is shelved — skip it.)

## 7. Integration Colabs + whole-stack — look + explain-back

- Files: `behaviour-layer-frobi/`, `tracking-error-turn/`, `checker-on-turn/`, `cost-on-turn/`, `whole-stack-frobi/`.
- Behaviour: A (all clear), B (PC on road), C (person), D (oncoming combo, hold beside PC) — what does the tree decide in each, and why?
- Tracking: look-ahead 2 vs 4 on the turn — biggest error, where, and why there? One-change: look-ahead 3 — predict first.
- Checker: what does the checker catch that the planner can't see itself?
- Cost: why does no grass price flip the turn itself? Flip at grass 1 — why 1 here and 10–30 in Days 19–23?
- Whole-stack: the five layers on the one turn — walk it end to end in your own words.
- HOLD: cost one-change (grass goal (100,60) at grass 10) — do NOT run it yet. Beulah re-verifies it on the new preset first.

## 8. The six new builds — look + explain-back

- `planner-finds-the-turn/`: Hybrid finds 54 steps / 556 — but arrives folded 47.5°. Why does the preset's extra cost buy a straight trailer? What would the goal need to say for the trailer to arrive straight?
- `best-margin-combo/`: explain why E=5 ties E=10 on every check. (Your call already made — E=5 baked.)
- `north-turn-sweep/`: R 4/6/8/10 gives 63.0 / 48.2 / 36.6 / 29.2. Why does R 10 win HERE when the square won at the bend?
- `rrt-star-turn/`: why does RRT* converge to the lane run, never the preset? Why did only seed 11 pass (by 0.01°)?
- `live-replan/`: WAIT vs detour A6 — when do you wait, when do you take A6? Why does detour A fail by 0.08 m?
- `exit-optimizer/`: why does Hybrid find NO drivable exit from STOP? (Your showing later judges it.)

## 9. MIT Lecture 4 (focused time, Mac)

- Video: https://www.youtube.com/watch?v=nFTQ7kHQWtc (MIT 6.S094: Recurrent Neural Networks for Steering Through Time, 1:15:59)
- The 5 study-first questions Beulah sent Nov 12 are in the Nov 12 chat — study the video first, then answer in your own words.

## 10. RRT self-test (sent Nov 9)

- In the Nov 9 chat — still open. Answer in your own words.

## 11. README Q&A (combo README Q1–Q5)

- Answers in bold italics. One at a time: study the answer, then say it back in your own words.
- Q1 arcs instead of sharp corners; Q2 45 to 50; Q3 square instead of wider arc; Q4 grass hard line vs angle a number; Q5 expand past the quadrant to the whole yard.

## 12. Days 24–27 — the six assessment tests (Nov 28–Dec 1)

1. Run from a fresh environment (brand-new Colab, upload, Run all, works with no help).
2. Explain the main functions.
3. Modify an unfamiliar yard layout.
4. Diagnose an introduced bug.
5. Identify a result that looks right but violates a rule.
6. Explain what you learned and what you made your own.

## 13. Later — your showings (not questions)

- Show the way out most drivers take at Yard A (the exit path).
- Drive lights 3 and 4 names + the roundabout's first-exit road name, when you have them.
- Parking-lot patch (x 60–67, y 38–39, north of the gate road at STOP) — grass or pavement? Your call.
- Real STOP is about 15–20 m further west in the deeper parking lot in front of the bays — deal with it later, noted.

## Added Nov 14 — localization lesson (owed, focused time)

He asked (01:25) to be taught localization later, plain-words first, because it is "deep unknown water" in a way the earlier topics were not. Session plan when he calls it: (1) the plain-words meaning of the layer (earn your pose; truth vs estimate; drift; fixes; landmarks; course-over-ground; why one bearing cannot separate heading from position error); (2) walk the v1 and v2 numbers as the worked example, including the 180-degree lock and the bisection; (3) his explain-back in his own words. Source-first rule applies like E05/E06.

## Addendum — Nov 14 Q time (beyond the original list)

- Hybrid A* teaching pass given Nov 14 (his request, 11:05), anchored to his builds: state (x, y, heading), motion primitives, Reeds–Shepp shot, Smac in Nav2. **Explain-back COMPLETED Nov 14, 11:34, in his own words — correct:** Hybrid buys continuous, drivable motion where A* hops; but neither solves for the driven path, because cheapest is not always the path to the waypoints and the end target, and better motion cannot fix a wrong objective when a set path is the ground truth. One word tightened: Hybrid is not random (that is RRT) — its freedom is cost-search, not chance.
- His original idea banked the same morning: the experienced-driver layer (see ideas-bank-nov12.md).
