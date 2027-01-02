# Perception — stage contract

**What goes in.** Real winter driving data (the CADC dataset) and a
PointPillars-class LiDAR detector, frozen — the programme changes one thing
at a time around it and grades what moves.

**What comes out.** Per-method verdicts against predictions registered
before each run: recall and coincident-share figures with intervals, leakage
audits, and the misses printed at the same size as the passes.

**The graded result.** This stage carries the research programme:
**Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt** —
*Faint, Still, Rare: night, winter, small animals.* Fifty methods against
the objects a detector misses first; **36 of 50 run and graded**, the
programme in progress. Headline: Paired ablation on identical actor
placements: vehicle coincident share 22/480 live → 276/480 muted → 372/480
zeroed; Wilson 95% intervals non-overlapping, Cohen's h 1.29–1.72; leakage
audit 75 drives, zero duplicates. Beside it stand the misses at full size —
the xyz-only retrain missed all three of its registered predictions on real
data, and that is on the record. In this repo the programme is the
supporting rigour evidence for the motion-planning stack; its full ledger
lives in `perception/bib-faint-still-rare/`.

**Where the notebook lives.** `perception/` — the programme ledger and the
detector builds; the dated working record is under
[`../docs/lab-notes/`](../docs/lab-notes/). How a confidence signal of
this kind would feed the planner at runtime — at the supervisor seam, as
priced caution — is written down in
[`INTEGRATION.md`](INTEGRATION.md), labelled there as what it is: a
design note, described and not built.
