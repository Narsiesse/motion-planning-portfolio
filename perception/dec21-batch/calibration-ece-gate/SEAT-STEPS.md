# Seat steps — 3050

1. Download calibration-ece-gate-dec21.zip and confirm it landed
   before doing anything with it.
2. Extract All; open the extracted calibration-ece-gate-dec21 folder
   (RUN.cmd at the top, no nested folder).
3. Double-click RUN.cmd. Lap lines print each stage; expect under
   a minute. Pure stdlib, no installs.
4. Screenshot the finished window (VERDICT line visible) and send
   back calibration-ece-gate-results-dec21.json.

What the verdict means:
- PASS: rows reproduce 0.1022 -> 0.0535 under the primary definition;
  a calibration bootstrap pack can be built next (not in this pack).
- VARIANT_MATCH: a different pre-registered binning matches; gate
  not passed until the definition is confirmed. Bootstrap blocked.
- BAR_MISS / BLOCKED_*: miss or blocker stands, labelled in the JSON.
  Bootstrap stays blocked. Send the JSON either way.
