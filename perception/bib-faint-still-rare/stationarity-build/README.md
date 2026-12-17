# Stationarity — The world frame as a discriminator

Stationarity transforms Stage 3's promoted residual tracks into the world frame and measures each track's drift, dwell, and corridor membership, testing whether suppressing out-of-corridor static tracks cuts false positives at fixed recall. Corridor margins are registered at 2.0 / 3.5 / 5.0 m from the ego path centreline, with the headline at 3.5 m, and the pose gate requires median 5-frame window drift of long-dwell tracks \u2264 0.30 m.

This folder contains the built notebook, its design note, and its verification checks on synthetic inputs; no run result on real data is recorded in this folder.

Entry point: `bib-stationarity.ipynb`. Full records: `bib-stationarity-build-note.md` and `bib-stationarity-design-note.md`.
