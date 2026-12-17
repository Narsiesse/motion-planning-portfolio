# The STOP fix — his ground-truth measure applied (Nov 29, 2026)
### Yard A, Run 2 map lineage (tape-corrected map)

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

**His order (Nov 29):** "don't waste time on that, just do it for now — only fix is a ground truth measure." He lifted his own Nov 13 deferral. The fix is the ground-truth correction only — no redesign, nothing else moved.

**The ground truth (his, Nov 13, 01:32** — `exit-driver-loop/README.md`, `questions-list-nov13.md`, `resurvey/resurvey-questions-nov13.md`**):** the real STOP sits ~15–20 m further west in the deeper parking lot in front of the bays; in front of B7 is open parking — no grass. Deferred Nov 13 ("deal with it later, noted"), ordered applied Nov 29.

## The change (one knob)

| | Before | After |
|---|---|---|
| STOP cell | (67, 45) | **(50, 45)** |
| STOP point | (67.0, 45.0) | **(50.0, 45.0)** |
| Shift | — | **17.0 m due west** (Δx −17, Δy 0) |

The map rasterizes at 1-m cells, so cells and metres are the same numbers. **Why 17 m:** it is the middle of his stated 15–20 m band. His measure is a ballpark — a STOP is a condition, not a point (straight, in line with the bay, in the open lot) — and the map names no feature inside the band that picks one end over the other, so the band's middle is the honest single value. The value was chosen before the run and was not adjusted after it. The row does not move: y = 45 is the row the entry's north arc (R 10) delivers, one radius north of the west row (y = 35) — the manoeuvre is unchanged, the west leg runs 17 m longer. The new cell is open pavement (verified in the run: not blocked, not in a docked trailer).

**Files.** New versioned map `frobi-map-run2-stopfix-nov29.py` beside the tape file, which is **not overwritten** — a diff of the two files shows the delta is exactly the banner, the STOP constants, the header's STOP line, the picture's STOP label and the picture's filename. New picture `frobi-map-run2-stopfix-nov29.png`. The run is `stop-fix-run-nov29.py`. The original Run 2 map and the feasibility draft are untouched.

## The run (desk, end-to-end, grade (a))

Run 2's own machinery throughout: the tuned preset (trial 217) and its `true_judge`; the back-up judged as the tape job judged it (`footprint_check` + `combo_check` on the straight STOP → B7 segment); A* and the exit loop judged as cell paths (`check_route` + footprint + combo). The exit carries the Nov 28 re-anchored waypoints, (127, 44) included. Predictions P1–P4 were stated in the run file's header before it ran.

**Controls reproduce the record digit-for-digit:** on the unshifted tape map the preset reads 91 steps / cost 897 (the Nov 13 tuned-preset record) and the exit reads 142 steps / cost 1504, checker PASS (the Nov 28 re-anchor record).

| Measure | Before (STOP 67, 45) | After (STOP 50, 45) |
|---|---|---|
| Preset (entry): steps / length / cost | 91 / 89.73 m / 897 | 108 / 106.73 m / 1067 |
| Preset: whole peak / bend peak | 29.2° / 15.1° | 29.2° / 15.1° (unchanged) |
| Preset verdict | checker PASS, NO ISSUES | checker PASS, NO ISSUES |
| Back-up: steps / length | 44 / 44.18 m | 46 / 45.88 m |
| Back-up line off B7's column | 5.2° | 16.5° |
| Back-up combo | PASS — peak 0.0°, grass 0, curb 0 | PASS — peak 0.0°, grass 0, curb 0 |
| Back-up footprint (whole segment) | FAIL — see below | FAIL — see below |
| A* START → STOP (control) | 27 steps / 342; route PASS; combo FAIL 71.2° (standing) | 42 steps / 500; route PASS; combo FAIL 45.4° (standing) |
| Exit loop (control) | 142 / 1504, checker PASS, trailer grass 0 | 142 / 1504, checker PASS, trailer grass 0 — identical to the digit |

**Predictions graded:** P1 (preset passes, steps/cost rise by about the shift, peaks unchanged) **HELD** — exactly +17 steps / +170 cost. P2 (back-up ≈45.9 m, grass 0) **HELD** — 45.88 m, grass 0. P3 (back-up combo still PASSes) **HELD**. P4 (exit identical to the digit) **HELD**.

**Clear of B6:** nothing is docked west of B7 in this build (the five docked trailers are all east of B7), and the back-up's combo judge — the judge that counts hard contacts — passes with 0 grass and 0 curb: the angled reverse threads B7's notch (face-x 61–65) and touches nothing on either side of it. The final-approach corners that cross the frame edge span face-x ≈ 62.1–64.8, inside the notch's span.

## The one flag, decomposed — not smoothed

The run file's composite verdict printed **FINISH VERDICT [NEW]: FAIL**. The sole failing component is the back-up's whole-segment `footprint_check`, and it fails **identically on the unshifted control**, for a reason that has nothing to do with the shift: in the last 3 steps of the back-up the tractor's corners cross the yard frame's south edge (y < 0) as the rig centres on the bay point (63, 1) — the segment ends at the bay point and the 6 m tractor reaches past the frame edge behind it. Both maps: 5 offending corners, last 3 steps only, grass 0 throughout. This is why the standing build judges the back-up in portions. The composite formula in the run file is left exactly as printed; this record decomposes it rather than re-printing a friendlier verdict.

The shift's one located side effect sits inside that same flag: the first crossing corner deepens from −0.03 m (control) to −0.25 m, and the deepest from −2.03 m to −2.16 m — the angled approach (16.5° off the column, against 5.2°) puts the rig's tail slightly further past the frame edge in the final steps. Same count, same steps, same cause; ~0.1–0.2 m deeper. Reported, not repaired — any change to the back-up's end geometry would be a redesign, and his order was the ground-truth fix only.

**Conclusion the evidence supports:** every judge that passed on the unshifted build passes on the shifted build; the finish verifies end-to-end at the ground-truth STOP — path exists, the preset arrives straight and in line, the back-up runs as one straight reverse into B7 with the combo clean, and the exit is untouched to the digit. Nothing that stood was broken by the move.

**Verification grade: (a)** — ran end-to-end at the desk, output in hand; both controls reproduced their filed records digit-for-digit before the shifted numbers were read.

**Anonymization:** this is an internal working record and keeps the build's working names, as the existing records do; anything outward-facing drawn from it says Yard A / Yard B only.

## Files

- `frobi-map-run2-stopfix-nov29.py` / `.png` — the fixed map (new version) and its picture.
- `stop-fix-run-nov29.py` — the run: STOP facts, preset, back-up, A* control, exit control, composite verdict, all on both maps.
- This record.
