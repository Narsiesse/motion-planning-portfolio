# Dimension Audit — MineLoop S2 course world (Dec 29, 2026)

**Purpose.** Every load-bearing dimension of the course as it exists today, read
from the pack files, set against its guideline referent — or marked INVENTED
where no standard stands behind it. Input to the section builds. **Audit only:
nothing in any pack was changed.**

**Sources read:** `mineloop-s2-widened-dec29/mineloop_world.sdf`,
`nav2_params.yaml` (+ variants), `zone_config.json`, `people_zone.py`,
`run_mineloop_s2.py`, `haul_truck_v1.sdf`, `BUILD-RECORD.md`,
`ASSUMPTION-INVENTORY.md`; design of record `S2-DESIGN-dec27.md`.
**Standards (desk-verified Dec 29, not re-derived):** Tannant & Regensburg
(2001) via SME Handbook ch. 13 — W = (1.5L + 0.5)·X, X = 7.5 m: one-way
2.0× = **15 m**, two-way 3.5× = **26.25 m**. Caterpillar (Holman 2006):
one-way 2–2.5×, two-way straights 3–3.5×, two-way corners 4× = **30 m**.
Berm height = axle height of largest vehicle (~2 m class). Cross slope
1.5–4% (2% optimum). Grades >8% avoided, 10% max. Superelevation ~4%.

**The truck (the X everything scales from):** 13.0 × 7.5 m footprint,
wheelbase 7.2 m, tyre radius 1.8 m, max steer 30° → turning radius 12.47 m
(`haul_truck_v1.sdf`; params `footprint`, `minimum_turning_radius: 12.47`).
These are vehicle geometry, derived, not guessed — **KEEP**, all rows below
scale from them.

## The audit table

| # | Dimension | Current value (file) | Referent | Verdict | Footprint effect |
|---|---|---|---|---|---|
| 1 | Corridor / strip width, S2 transit leg (plateau, x 4150–4450) | **15 m** — walls box_4/box_5/box_8/box_9 faces at y ±7.5 (`mineloop_world.sdf`, widened build) | T&R one-way floor 15 m (2.0×) | **KEEP** for a one-way leg. Pre-widening value was 12 m (faces ±6.0) — INVENTED, already corrected | Done: +3 m vs the 12 m course |
| 2 | Corridor width, west + ramp legs (x −20–2300) | **15 m** — box_0..box_3, box_6, box_7 also moved to faces ±7.5 | One-way 15 m **only if those legs are one-way.** Under his traffic-pattern rule, any leg the truck runs out-and-back on is a shared shuttle leg → **26.25 m** | **FLAG — undecided by design.** Correct-to-26.25 on every leg the joined loop runs as a shuttle; the declaration happens at the join, not here | +11.25 m width on each leg reclassified as shuttle |
| 3 | Two-way straight width | **Does not exist** — no two-way leg is built anywhere in the world | T&R / Cat two-way straights 26.25 m (3.5×) | **CORRECT-to-26.25 at build time** — a section build, not a fix to this pack | New section: +26.25 m band where built |
| 4 | Switchback / corner geometry | **Does not exist** — the course is one straight strip; there is no turn anywhere in the world | Cat two-way corners 4× = **30 m** running width; turn geometry must also clear the 12.47 m turning radius | **CORRECT-to-30 at build time** — a section build. No corner may be inherited from the FROBI course (his rule) | New section: 30 m band + turn apron |
| 5 | Ramp grade | **10%** — ground_ramp rises 30 m over x 2000–2300 (300 m run), pitch −0.0997 rad (`mineloop_world.sdf`) | T&R survey: >8% generally avoided, **10% max** | **KEEP, at the ceiling.** It sits exactly on the standard's maximum — defensible, but there is no headroom; any future ramp lengthening should target ≤8% | None (a ≤8% ramp for the same 30 m rise would need ≥375 m run: +75 m length if ever rebuilt) |
| 6 | Ramp width | **15 m** — box_2/box_7 follow the ramp at faces ±7.5 | One-way ramp = 15 m floor; a ramp is the classic one-way leg | **KEEP** (subject to the same shuttle-leg caveat as row 2: if the loop shuttles over the ramp, 26.25) | See row 2 |
| 7 | Ramp length | 300 m horizontal (301.5 m slope length) for a 30 m rise | No standalone standard — it is the grade (row 5) restated | **KEEP** as the consequence of row 5 | — |
| 8 | Berms — height | **1.8 m** — berm_0/berm_1 boxes 30 × 8 × 1.8 m at (2315, ±10) | Berm height = axle height of largest vehicle; ~2 m class for this truck (tyre radius alone is 1.8 m, so axle height ≈ 1.8 m) | **KEEP** — 1.8 m matches this truck's actual axle height; the "~2 m class" figure is the band, not a miss | None |
| 9 | Berms — position | Centres y ±10, inner faces at **y ±6** — i.e. **inside** the widened wall line (faces ±7.5), at the ramp top, x 2300–2330 | A berm belongs at the road edge, outside the running width — never inside it | **CORRECT at the full-loop build:** move outboard so the inner face sits at or beyond the running-width edge (≥ ±7.5 on a 15 m leg; ≥ ±13.125 if that leg is declared two-way). Off the S2 course (x 4150–4450) today — flagged in the pack's own BUILD-RECORD | Berm band relocates outboard by ≥1.5 m per side (15 m leg) or ≥7.1 m per side (two-way leg) |
| 10 | Gate gap | **12 m** opening in both walls, x 4294–4306 (`mineloop_world.sdf`) | **INVENTED as a dimension** — it is not a road width; it is the wall opening at the people-zone crossing (ASSUMPTION-INVENTORY claim 12). No haul-road standard governs a crossing gap | **FLAG — no standard exists.** KEEP as a course feature (the crossing is the stage's subject), but record it as a sim choice, not a derived width. Note it is *narrower* than the corridor it interrupts was ever meant to imply — it constrains nothing the truck drives through (the truck passes along the road, not through the gap) | None |
| 11 | People-zone polygon | **20 × 20 m** — x 4290–4310, y ±10 (`zone_config.json`) | **INVENTED as a dimension** — its provenance states the method (crossing box at the FROBI crosswalk anchor x=4300, "haul road 12 m wide") — the 12 m basis is stale: the road is now 15 m, and the polygon's y ±10 already overhangs both wall lines (±7.5) | **FLAG — re-derive or re-state at the next zone touch.** The polygon is a safety-zone geometry (its own ISO-derived ring, row 12), not a road dimension; but its recorded derivation cites a road width that no longer exists. Either re-run the derivation against 15 m or amend the provenance to state the 20 × 20 as a chosen crossing box | None expected (the polygon already spans past the walls) |
| 12 | Approach ring buffer | **62.98 m** (`zone_config.json`, `ring_buffer_m`) | ISO 13855 separation distance — the largest of three printed derivations (49.22 / 48.00 / 62.98), governing under the AP-02 doctrine; printed, never averaged | **KEEP** — a real referent, honestly derived. It is a safety-standard dimension, not a haul-road one; that is the correct family for a people zone | Sets the priced window ≈166 × 166 m around (4300, 0) — already in the design |
| 13 | Cross slope | **Absent** — all ground planes are flat or pitched only in the direction of travel (ramp); no lateral slope is modelled anywhere | T&R survey 1.5–4%, 2% optimum | **FLAG — not modelled.** CORRECT-to-2% only if a future build claims drainage/crowned-road realism; for the current flat-bench claims it is an absence to state, not a defect to fix silently | None (a modelled 2% crown changes elevation, not footprint) |
| 14 | Superelevation | **Absent** — no banked turn exists (there are no turns, row 4) | ~4% typical where curves are banked | **FLAG — applies at the switchback build:** the 30 m corner section decides banked (~4%) or flat, on the record | None |
| 15 | Spawn / start clearance (S2 course) | Start x 4150, goal x 4450, centreline y=0 (`run_mineloop_s2.py` PASS_START_X / PASS_END_X); lateral clearance wall-face to footprint edge = 7.5 − 3.75 = **3.75 m per side** at 15 m | T&R: 3.75 m/side = half a truck width per side — exactly the formula's edge-clearance term (0.5X total per lane edge allocation) | **KEEP** — the clearance is the standard's own arithmetic at the floor width. At the old 12 m it was 2.25 m/side, below the formula — one more count against the invented width | — |
| 16 | Inflation radius (functions as a course dimension: it sets the priced width of every wall) | **4.0 m** both costmaps (`nav2_params.yaml`); cell A variant carries the old **12.47 m** deliberately as the experiment's control cell | No haul-road standard — the referent is the truck: inscribed radius 3.75 + 0.25 buffer (INFLATION-REPLAY-15M). The old 12.47 was the *turning radius* reused as a cost radius — a category error, convicted in v19 | **KEEP 4.0** (claim config). Cell A's 12.47 is a frozen experimental control, not a course dimension — do not "correct" it | At 4.0 the widened strip holds a 7.0 m zero-cost channel; at 12.47 it held none |
| 17 | Cost scaling factor | **0.72**, unchanged (`nav2_params.yaml`) | No standard — a Nav2 tuning value; BUILD-RECORD shows the replay's field numbers are factor-independent at radius 4.0 | **KEEP** — recorded reasoning, not a guess; not a course dimension in effect | None |
| 18 | Footprint padding | **0.0** (`nav2_params.yaml`, both costmaps) | No standard | **FLAG — sim choice, stated.** The 0.25 m buffer lives in the inflation radius instead (row 16); padding 0 is defensible only because of that, and the record should keep saying so | None |
| 19 | Turning radius (planner) | **12.47 m** — Smac `minimum_turning_radius`, RPP `regulated_linear_scaling_min_radius` | Vehicle geometry: wheelbase 7.2 / tan(30°) — derived, AP-14 | **KEEP.** Note the coupling the switchback build must respect: a 30 m corner band against a 12.47 m radius is the standard's pairing (4× width), not two independent numbers | Governs row 4's apron |
| 20 | World extent / ground | Grounds span x −20–4780, y ±80 (160 m wide) across west / ramp / plateau (`mineloop_world.sdf`) | No standard — bench extent | **FLAG — will be outgrown.** A 26.25 m two-way leg fits inside ±80; a joined loop with a 30 m switchback, outboard berms (row 9) and turn aprons may not, depending on layout. The join build sizes the ground from the loop, not vice versa | See "What grows" |
| 21 | Zone prices (40 / 120 / 254) & creep 1.0 m/s, transit cap 8.0 m/s | `zone_config.json`, design §4.2 | [SIM CHOICE] per the design — ordering and anchors fixed (traversable in caution, lethal in exclusion), values chosen | **KEEP as declared sim choices** — they never claimed a standard; listed here so the audit's coverage is complete | None |

## What grows

The current world is a **15 m corridor** (12 m before Dec 29) inside a
4,800 × 160 m ground. Corrected to the standard, leg by leg:

- **One-way legs stay 15 m** — no growth. The S2 transit leg is already there.
- **Any leg declared a shared shuttle leg: 15 → 26.25 m** (+11.25 m of band).
  In the present world the candidates are the west and ramp legs — up to
  ~2,300 m of corridor that would widen by 11.25 m if the joined loop
  shuttles over them.
- **The switchback section is new ground: a 30 m band** plus its turn apron
  (sized by the 12.47 m radius) — the single largest new footprint item, and
  it does not exist in the world at all today.
- **Berms move outboard** ≥1.5 m per side on a one-way leg (≥7.1 m per side
  beside a two-way leg) — small, but it pushes the effective corridor furniture
  line out with the walls.
- **Ground extent:** the ±80 m grounds absorb the wider bands; whether they
  absorb the *joined loop's layout* (switchback + aprons + outboard berms) is
  a join-time measurement, not an assumption — row 20.

Plain summary: **the loop grows by roughly 11 m of width on every shared leg
and gains an entirely new 30 m corner section.** That growth is the cost of
the original guess — the 12 m (and the one-way assumption laid over a shuttle
pattern) priced the course below the standard, and the standard is not
negotiable downward.

## Sequencing note

- **Belongs to the 15 m section build (already partially built):** rows 1, 15,
  16, 17 — done in the widened pack and verified at the desk; row 11 (zone
  polygon provenance) should be re-stated when the zone is next touched, and
  row 10 (gate gap) recorded as a sim choice in the same pass. Row 13 (cross
  slope absent) is a statement to carry in the section's record, not a build.
- **Belongs to the 26.25 / 30 m section builds:** rows 3 and 4 (the sections
  themselves, built to the standard from the start — no legacy geometry to
  correct), row 14 (superelevation decision, on the record, at the switchback),
  and the switchback half of row 19 (radius-vs-band pairing check).
- **Belongs only at the join (traffic-pattern declaration):** row 2 / row 6
  (which existing legs are shuttle-shared and therefore widen to 26.25),
  row 9 (berm relocation, decided against the declared pattern), and row 20
  (ground sized from the joined loop). Nothing in this group should be built
  before the declaration exists — building first and declaring after is the
  corner-painting failure this audit exists to prevent.

## Audit grade and limits

**Grade: (b)** — every value above was read from the pack's own files and
cross-checked between at least two of them (SDF vs BUILD-RECORD vs params vs
runner); no seat measurement exists for the widened world yet, and none is
claimed. The path to (a) is the widened pack's seat run plus the section
builds consuming this table.

**Could not read / not present:** no switchback or corner geometry exists to
read (row 4); no cross-slope or superelevation is modelled to read (rows 13,
14); the v19 pre-widening world was not re-read file-by-file — its values
(12 m corridor, 12.47 inflation) are taken from the widened pack's own
BUILD-RECORD and SDF header, which state them explicitly.

## DECISIONS — Dec 29 ~11:28 (under his standing approval of MineLoop world build setups; no items held for approval)

Every FLAG above is converted to a build instruction:
1. **Traffic pattern: DECLARED.** The joined loop runs the shuttle pattern on its shared legs (the FROBI base pattern). Shared legs build at **26.25 m**; one-way circulation legs at 15 m; switchback 30 m. The west/ramp legs are shared legs → 26.25 m at the join.
2. **Ramp grade: rebuild at ≤8%** (the standard's preferred band), +75 m of run for the same 30 m rise. The 10% ceiling value does not carry into the loop build.
3. **Berms: relocate outboard** at the full-loop build so their inner faces clear the widened wall line; height stays 1.8 m (this truck's axle height).
4. **Gate gap + people-zone: provenance re-stated** against the corrected road in the section build records; the dead "12 m wide haul road" citation is struck. Dimensions re-derived from their own standard family at build time.
5. **Cross slope 2% and superelevation ~4%: modelled** in the section builds (they are currently absent; absence is a build task, not a warning).
6. **Ground extent: sized from the joined loop** at join time.

Standing rule restated (his word): only real limits — measured platform facts — are ever presented as limits. Everything else is a task with an owner, executed under the standing approval and recorded.

## Closure of the last two items — Dec 29 ~11:29 (his word: "there should be no flags at this point")
The FLAG verdicts existed because the audit brief itself carried a flag category — a desk brief failure, not missing information. Under the industry-standard decision rule every item had a decision available. The two items worded as "re-derive at build time" are now decided with values:
7. **Gate gap = 15 m** — the running width of the one-way leg it serves (the gap is a break in the wall line on that leg; the lane standard governs it directly). The invented 12 m does not carry.
8. **People-zone polygon: 20 × 20 m KEPT as the facility footprint** — desk judgment, recorded as such; its safety content is not the polygon size but the ring buffer around it, which is already derived (62.98 m, ISO 13855 family). Provenance re-stated accordingly; the dead 12 m citation is struck.
No flags remain in this audit. The FLAG category is removed from build-work verdicts: derive from the standard; where the standard is silent, decide from known practice and judgment and record the decision.

## Slopes — Dec 29 ~11:30 (his directive: add slopes where needed for a real-world setting)
- **Cross slope 2% applies to the current 15 m section build** (not only future sections): the widened pack is rebuilt with the sloped driving surface and re-checked in full before the seat; the claim is unchanged.
- **Superelevation ~4%** lands with the switchback build (no curves exist in the current section).
- **Ramp grade ≤8%** stands as decided.
