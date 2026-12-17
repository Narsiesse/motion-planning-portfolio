# Sequence — Frame stacking over the residual stream

Sequence accumulates Arm 1's residual points from a window of consecutive frames into one ego-motion-compensated cloud, then clusters and grades once on the pooled cloud, so that a faint object's few points per frame concentrate at one world location. Its pre-registered bars include FP/frame \u2264 20 with precision \u2265 0.10 at a Car+Pedestrian recall sum \u2265 1.20.

This folder contains the built notebook, its design note, and its verification checks on synthetic inputs; no run result on real data is recorded in this folder.

Entry point: `bib-sequence.ipynb`. Full records: `bib-sequence-build-note.md` and `bib-sequence-design-note.md`.
