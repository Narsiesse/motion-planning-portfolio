# Capstone C1 grading — Dec 3, 2026 (desk, grade (a): summary file in hand)

Source: capstone-summary-session4-dec3.json (SS8 output of session 4, pod
awkward_emerald_gerbil, A100; pinned revision 40a75cf8a26b60f6b094125e3924fe0bdb427b02).

C1 as pre-registered (autoe2e-capstone-build-note.md):
1. Kitscenes arm completes all 117 partitions — MET: 117/117 partitions,
   11,035/11,035 samples, status COMPLETE, no pending partitions.
2. Pooled ADE @ 3 s within 0.70-0.79 of the published 0.744916487594762 —
   MET: measured 0.7474937550612148. Delta vs published: +0.002577267466452815
   (+0.35%). The band's centre was the published figure itself; the run
   landed 2.6 mm from it.
3. Coverage reproduces 0.78125 — MET exactly: valid_horizon_coverage
   0.78125 (551,750 / 706,240 valid timesteps).

C1 VERDICT: PASS — all three registered conditions.

Supporting numbers (pooled, full set): ADE 1s 0.1470 / 2s 0.3737 /
3s 0.7475 / 5s 1.9473; FDE 3s 2.0278; mean abs longitudinal 1.4018 m,
lateral 0.9959 m; nonfinite predictions 0. Route IoU family ~0.999
(labelled weighted-mean approximation, as designed). Sample-UID digest
28c03331e86d6296... identical between pooled_metrics and pooled_ade_set.
Session-3 interim (85/117, PARTIAL) was 0.7579; the completed set
tightened to 0.7475.

Still open: C2 + C4 (nuplan arm, session 5; summary shows nuplan
PARTIAL 0/117 as expected). C3 grades when this run's per-arm digests
are compared against the Colab run of record (kitscenes digest here:
28c03331e86d6296d2a1c4da29bc5b28a06dc86a38bd3dc282224a8f06f03146).
