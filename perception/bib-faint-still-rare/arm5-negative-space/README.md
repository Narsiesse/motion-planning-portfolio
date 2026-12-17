# Arm 5 — Negative space: verification of residual candidates

Arm 5 models the road surface and flags what is not road, as a verification stage for candidates proposed by the other arms. It scores Stage 3's promoted residual tracks (validation configuration gate 5.0, k = 2, min pts 3; recorded validation Car 0.7011 / Pedestrian 0.8136, FP/frame 89.616, precision 0.0766) with four pre-registered signatures, graded BEFORE vs AFTER on the validation partition only.

This folder contains the built verification stage and its verification checks; no end-to-end run result on the full corpus is recorded in this folder.

Entry point: `bib-negativespace-verify.ipynb`. Full record: `bib-negativespace-verify-build-note.md`.
