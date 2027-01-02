# The checker contract

One page, so a reviewer can see the checker could not have been gamed by
the planner even if someone tried.

## What the checker is

An independent program. The planner proposes a route; the checker —
written separately, reading the route as data — verifies it against the
measured yard. The planner never grades its own work, and the checker's
verdict is the one that ships.

## Fields the checker reads

- The route as a sequence of poses (position and heading at every step).
- Vehicle geometry: footprint corners, trailer dimensions, articulation
  angle at every step.
- The yard model: pavement, grass, curb, and obstacle cells, from the
  measured ground truth.
- The registered bars for the run: articulation limits, clearance minima,
  goal tolerance.

## Fields the checker ignores

- The planner's cost, its search statistics, and its internal scores.
- Which planner produced the route, and how long it took.
- The prediction registered for the run — the checker grades the route
  against the yard and the bars, not against what anyone hoped.
- Any field the producing build could edit after the fact. Where a
  record's integrity matters, the check is run from the frozen artifact,
  not from the builder's summary of it.

## What counts as a fail

Any one of: a footprint corner off pavement or on grass; a curb contact;
articulation over the registered limit at any step; a route that is not
continuous; a stated length that does not match the route's own geometry
(the doctored-total case below); failure to arrive inside the goal
tolerance. A fail is a finding: it stands in the record at full size, and
the next build answers it or registers why not.

## The negative tests — the checker catching fakes

The checker is itself tested, with doctored inputs, and the catches are
archived as regression guards:

- A preset with a **doctored length** (167.82 claimed against a true
  166.82) — FAIL, caught on the route's own geometry.
- **Jumping routes** — teleported poses and discontinuities — FAIL.
- A **90° jackknife** articulation planted in a route — caught.
- Every fake the builders have written since is kept in the suite: a
  checker that has never caught a fake is a checker nobody has tested.

## The method around the contract

Checks are frozen before grading; a fired check stands until an outside
read of the raw artifact overturns it. Predictions are registered before
runs (VRG: Verify, Reproduce, Grade), so the checker is never grading a
story written after the fact. The full internal machinery of that
discipline stays in-house; this page is its public face — the part a
reviewer needs to judge whether the grades in this repo mean anything.
