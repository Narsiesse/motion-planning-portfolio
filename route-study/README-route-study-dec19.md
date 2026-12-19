# FROBI–Wiser route study — how we present it
Dec 19, 2026. Built from his naming ruling that morning and the harvest receipts.
Grade: desk synthesis from verified receipts (grade a seams/counts, grade b transcript).

## The naming rule (locked by his word, Dec 19)
- **Public, always: FROBI and Wiser.** Talk, Git, website, interviews — "the FROBI–Wiser shuttle run."
- **In-house only: Wismer** (and any real site, street, or company name). It lives in desk receipts and his commentary, never in shipped material.
- Not secrecy, courtesy: nobody is robbed because a name slipped, and he is right that this is not the Pentagon. The vague names are professional etiquette toward the sites he drives for, and they keep the reader on the engineering instead of the map. If a real name ever shows in a frame, it is a small courtesy fix, not a disaster.

## Correction to the six audit fixes he approved
Fix 5 in `dec19-audit-board/audit-dec19.md` said change README "the Wiser build" to "the Wismer build." His later word reverses that: **Wiser is the public name, so fix 5 is cancelled — Wiser stays.** Apply fixes 1, 2, 3, 4, 6 only:
1. Website: detector blind on "faint, still, rare cases — night, winter, small animals" (not winter alone).
2. Website: "36 of 50 methods have been run and graded — night, winter, and small-animal cases."
3. Website: "I chose a bounded one on purpose" (I, not we).
4. README: "Release v1.0.1, archived at DOI: 10.5281/zenodo.25333962."
5. ~~Wiser → Wismer~~ **cancelled, Wiser stays public.**
6. README: C++/ROS heading dated Dec 18, 2026; Nav2 row = Smac Hybrid A* benchmarked Dec 14, FAIL 0.43 m short, same checker; broader integration in progress.

## What goes on Git, what stays home
**On Git (the route study):**
- Contact sheets (5 s sheets first; 10/15 s as the resolution comparison), captioned by event, not by place: "signal approach," "roundabout yield," "dark stretch," "focus-failure case."
- Landmark sequence + sign inventory by type and timestamp (16 median, 11 bike-lane, 9 pedestrian, 4 trail, max-50 ×4+, yield, roundabout) — types and order, no street names.
- Measured receipts: 838.7 s continuous night driving both directions, seams audio-matched; dwell 18.5 s confirmed picture + audio silence; speed profile 42 readings, median 46.5 km/h; brightness map per second; blur 5:15–5:55 as a named perception-degradation case.
- Behaviour-tree draft graded against the timed landmarks, and the route-to-simulation write-up.
- The sampling rule: sample interval must be shorter than the shortest event you claim to time.

**Stays home (in-house):**
- Raw videos and commentary audio (real names spoken, Tesla screen, exact entrances).
- Transcript and desk receipts with real names (Wismer, Campus Drive, Waterloo fire station).
- Anything with a readable plate, a property entrance close-up, or a street-name sign legible in frame. Check each sheet frame before push; crop or swap that frame, keep the rest.

## How he talks about it (30 seconds, interview-safe)
"I drive a shuttle loop at night between two distribution sites — I call them FROBI and Wiser in the repo. I recorded the run both ways, stitched it seam-checked, and harvested it like data: sign inventory by type with timestamps, signal dwell timed two independent ways, speed and brightness profiles, and a focus-failure case I caught myself. That becomes a route model — landmark sequence first, odometer anchors next — so the planner work is tested against a real road's hard spots, not just a yard I invented. Claims stay fenced to what the frames support; distances wait for the odometer run."

## README section, ready to paste
### FROBI–Wiser shuttle route study (v1, night)
A measured route model of a real night shuttle loop between two distribution
sites (named FROBI and Wiser here). Two seam-checked drives, 838.7 s
continuous in both directions, harvested as data: sign inventory by type
with timestamps (48 sign calls), signal dwell timed by picture and audio
independently (18.5 s), speed profile from in-frame readings (42 samples,
median 46.5 km/h), per-second brightness map, and a logged focus-failure
case. Contact sheets at 5/10/15 s show why sampling interval must be
shorter than the shortest event claimed. v1 is sequence and timing;
distances wait for odometer anchors (v2), signs both ways and entrance
detail are v3. Raw video stays private; everything claimed here is
supported by the frames and audio in the receipts.

## Next, in order
1. Apply audit fixes 1–4 and 6 at the seat (website + README, one commit each). Fix 5 does not ship.
2. Frame-check the contact sheets for readable street signs/plates, then add the route-study section above with the 5 s sheets.
3. Video 3 on upload: seams first, same harvest, same naming.
4. Day run + odometer anchors = v2, one variable changed.
