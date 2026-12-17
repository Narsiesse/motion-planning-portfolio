# #3 — Post-hoc OOD scores: energy and Mahalanobis

This study computes two post-hoc out-of-distribution scores \u2014 energy and Mahalanobis \u2014 for the transfer Run 0 detector, and grades their true-positive vs false-positive separation against the raw score's, under pre-registered predictions OOD-P1 to OOD-P4. Energy is computed over each detection's own head-group class logits; Mahalanobis uses the 64-d shared-conv feature at the detection's anchor, with class Gaussians fitted on validation detections.

Verification checks in this folder: the score machinery passed synthetic tests, and an extractor smoke run on 10 frames of validation drive 2018_03_06_0001 reproduced the saved detections exactly (worst difference 0.00e+00). The full score comparison run is not recorded in this folder.

Entry point: `bib-ood-scores.ipynb`. Full record: `bib-ood-build-note.md`.
