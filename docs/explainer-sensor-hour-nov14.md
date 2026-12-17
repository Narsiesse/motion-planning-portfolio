# The Sensor Hour — a first-principles explainer (Nov 14)

*What one hour of research, argument, and building actually
established — in plain words, root first. Written for the repo;
the review and explain-back are still Narsiesse's to do.*

## The root

A research pass compared this portfolio to a typical new
motion-planning graduate's. The verdict: ahead on engineering
judgement, behind on a few surface items the hiring screen
looks for. This hour was spent closing the honest ones — with
the access actually available, at $0.

## 1. ROS — what ours is, and whose part is whose

The ROS package in this repo is two nodes — a planner and a
checker — on the yard problem, written by AI at the driver's
direction, like every build here. The driver's part is the
install session where he runs it, then the review and the
explain-back. That block is scheduled Nov 20–22.

The typical graduate's ROS evidence is a different shape: a
small lab robot running the standard Nav2 stack in a
simulator. Different animal, not a bigger one.

## 2. Nav2 and Smac — the algorithm was already here

Nav2 is the standard ROS navigation stack. Its Smac planner
is Hybrid A* — the same algorithm hand-built in this repo —
in production form. (Its SmacPlanner2D is grid A*, likewise.)

So a benchmark was built (`smac-benchmark/`): the yard
exported as a Nav2 map, the Smac configuration written for
the combo, and both home planners run on the same
START-to-STOP problem and graded by the repo's own checker:

- Grid A*: 27 steps, cost 342 — reproduces the recorded
  comparison exactly; the combo judge fails it (island clip,
  peak articulation 71.2°).
- Hybrid A*: 62 steps, cost 644, peak 47.5° under the 50°
  line; the combo judge still fails it on grass.

The Smac lane is prepared and honestly labelled NOT RUN — it
executes with one command after the ROS install, and the
checker grades its path by articulated rules, which Nav2
itself does not do (it plans for a rigid body).

Standing lesson, re-measured: handed a bare goal cell, both
planners find a legal path; neither finds a drivable combo
route. That is the preset's reason to exist.

## 3. Real sensor data — the question and the perspective

Every localization number in this repo came from simulated
sensors — noise invented in code. "Real sensor data" means
recordings from actual sensors on an actual vehicle, with a
truth file to grade against. Universities publish them free
(NCLT, KITTI, EuRoC).

The perspective, filed in the v5 README at the driver's
ruling: this work is a feasibility study, solved appropriately
for its level with the access at hand — tape, photos,
simulation. No one expects sensor data from a self-taught
junior without money or access to sensors; the graduates' data
came off a university's equipment. The one free route — public
recordings — was then taken anyway.

## 4. The first real run — what reality did

The estimator's core (dead reckoning + GPS fixes +
course-over-ground) was fed Michigan's NCLT recording of
2013-04-05: 30 minutes, 1,942 m of truth path.

- The wheels over-counted distance by 7.6% (the simulation
  had assumed 1%).
- Typical GPS fixes were ~3.3 m out — and once, the GPS lied
  for ~45 seconds, reporting positions up to 799 m away.
- Dead reckoning alone drifted to 908 m over 30 minutes — a
  timescale the 3-minute yard runs never reach.
- With GPS: typical error ~9 m, but worst error 804 m —
  the estimator blended the lying fixes whole. It had no
  outlier rejection, because simulated GPS had never lied,
  so the core never needed any.

## 5. The fixes — and what the fixes taught

Three fixes, each aimed at one named failure:

1. **Refuse wild fixes** — a fix more than 25 m from the
   dead-reckoned position is rejected, not blended. The gate
   was set from the fix-error distribution (median 3.3 m,
   95th percentile 12.1 m), not from the burst.
2. **Heading only on a long baseline** — course-over-ground
   counts only when fixes are 30 m+ apart.
3. **Calibrate the wheel scale** — measured on a separate
   stretch (0.9282), applied to the graded window, never
   measured on it.

The re-grade on identical data: **worst error 804 → 58 m,
mean 33.3 → 9.0 m.** All 31 wild fixes were refused. The
remaining 58 m is drift accumulated during the ~97 seconds
the burst forced the estimator to fly blind.

Two further lessons were earned the hard way, and are in the
record in bug form:

- A gate alone **locks you out**: refuse too long and your
  own error grows past your gate, so you refuse the honest
  fixes too. The standard companion is **re-acquisition**:
  when 8 refused fixes agree with each other, believe them.
- A frozen receiver can **fool the agreement test** by
  repeating one wrong position. The guard is a **correction
  cap**: a re-acquisition may not jump further than the gate
  plus the distance travelled since the last accepted fix.

## 6. The second day — the fixes travel, the wound has a name

The same fixed estimator, gates frozen, ran on a second
NCLT day (2013-02-23). No wild fix was ever blended — each
fix did its named job on a different day's noise. Typical
error again ~9 m.

But late in that run it collapsed (worst 430 m) through a
door the fixes never treated: a 93-second total GPS outage,
then biased fixes, arriving while the heading — uncorrected
for a long stretch — had drifted past 90°. Re-acquisition
recovered position before the data ran out.

The named open wound, carried forward honestly: **heading
over long timescales.** Position has three defences now;
heading has none that survived real data.

## 7. The two timelines

- **Start to working** (the public-recording plan): one
  evening of builds, because the estimator already existed —
  the work was an adapter, then three small fixes. The
  human cost is review and explain-back sessions.
- **In the wild at the yard**: the software could run live
  after the ROS block. Field use is not gated by time but by
  access — a sensor-fitted truck and the owner's yes. That
  belongs to a first employer's fleet, not to a feasibility
  study. The study's job — prove the approach, measure it,
  name what would settle the rest — is done.

## Where the detail lives

- `localization-real-data/` — both runs, the fixes, the
  charts, and `HOW-TO-public-sensor-data.md`, the step-by-step
  how-to for repeating all of it.
- `smac-benchmark/` — the benchmark and the waiting Smac lane.
- `localization-run2-v5/README.md` — the adopted yard
  estimate and the perspective note. v5 still stands; the
  real-data runs grade the estimator's core only.
