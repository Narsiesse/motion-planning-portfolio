# Arm 6 — Tone and material: per-channel separation

Arm 6 measures how object and road separate in each sensor channel, and builds a snow-state proxy taxonomy, producing per-channel and per-state scorecards that name the separating channels and states. Separation is measured as direction-free AUC with Cohen's d, with separation counted as present at pooled AUC \u2265 0.60.

This folder contains the built measurement stage and its verification checks; no end-to-end scoreboard result is recorded in this folder.

Entry point: `bib-tonematerial.ipynb`. Full record: `bib-tonematerial-build-note.md`.
