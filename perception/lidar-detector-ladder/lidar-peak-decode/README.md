# LiDAR peak decode — the full-scale detector decoded by peaks

The full-scale detector's decoder replaced with peak decoding: one score-ordered list of heatmap peaks across all classes, capped at 50 per frame, with the detector weights and grading unchanged.

The folder contains local and Colab editions of the notebook, its build note, and a Colab chain checklist. The build note records the desk smoke run: validation detections at 0.30 fell from 1,480 to 395 under peak decoding, and Car false positives at IoU 0.5 fell from 601 to 234 with Car true positives unchanged at 2. No full-scale graded result is recorded in this folder.

Entry points: `lidar-peak-decode-local.ipynb` and `lidar-peak-decode-colab.ipynb`. Full record: `lidar-peak-decode-build-note.md`.
