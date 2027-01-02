# Perception → planner: the integration, described

**Design note — described, not built.** The study below runs offline, on
recorded data. Nothing in this page is wired into the live loop today: the
loop's own perception is the simulator's, and no run in this repo has ever
taken a signal from the study. This page exists so a reviewer can see where
the signal *would* land, and what it would change, without anyone claiming
the loop is already closed.

**What the study measures.** **Rule of Nines: Finding the Long Tail of
Grau KITTI on Grey Asphalt** — *Faint, Still, Rare: night, winter, small
animals* — takes a frozen PointPillars-class LiDAR detector and grades it
on recorded driving data (KITTI and CADC), one change at a time, against
predictions registered before each run. Its headline instrument is a
paired ablation on identical actor placements: vehicle coincident share
22/480 live → 276/480 muted → 372/480 zeroed, Wilson 95% intervals
non-overlapping, Cohen's h 1.29–1.72; leakage audit 75 drives, zero
duplicates. Read plainly, the study is a confidence picture by condition:
it measures *where* detection gets fragile — darkness, snow cover, small
objects — class by class (vehicle, pedestrian, bike), with intervals
instead of adjectives.

**Where the signal would land.** At the supervisor seam — the same seam
where this stack already takes graded inputs and turns them into caution.
The integration is a table, not a model: each measured condition class
carries the coincident share the study graded for it, and when the
operating condition matches a class whose measured share is low, the
supervisor prices detections in that class as lower-confidence and buys
margin with the levers it already has. A possible small road user at
night, in a class the study measured as faint, widens its caution zone
and caps the approach speed while the class stays unresolved; a gate or
crossing decision that would proceed on a single confident look requires
a second confirming look first. The planner does not change. The follower
does not change. What changes is how much proof the supervisor demands
before it spends the margin — the same trade the behaviour layer makes
at a gate, where conflicts resolve by waiting, never by pricing a closer
pass.

**What would have to be true before this is claimed.** A runtime build
that tags the live condition, looks the class up, and applies the priced
caution — then a graded run of that build against predictions registered
before it, in the open, with its misses standing. Until that build exists
and grades, this page stays what it is: the seam, surveyed and named, on
the record as design.
