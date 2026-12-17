# Stage 3 — Persistence over residual candidates

Stage 3 applies the persistence rule to the ground-residual candidate stream from Arm 1, selecting a configuration on the validation partition against a fixed selection rule before any test evaluation.

Result: the full pre-registered grid was graded on 14 validation drives (1,324 frames). The selection outcome was `SELECTION_EMPTY`: no configuration met FP/frame \u2264 20 with precision \u2265 0.10. The best FP/frame was 40.4 and the precision ceiling was 0.1099. Recall was preserved, reaching Car 0.7011 and Pedestrian 0.8136 at gate 5.0, k = 2, min pts 3, with FP/frame 89.6 and precision 0.0766. The test partition was not read by this build.

Entry point: `bib-stage3.py`. Full record: `bib-stage3-build-note.md`.
