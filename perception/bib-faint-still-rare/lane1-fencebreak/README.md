# Lane 1 — Fence-break: camera-trap teacher, zero-shot on CADC cameras

Lane 1 runs a camera-trap teacher (MegaDetectorV6) zero-shot over CADC driving cameras and grades its per-class recall against projected CADC cuboids on the frozen validation partition, at threshold 0.2 and IoU rule 0.3.

Result: Car recall was 0.0311 (7,291 found of 234,162 projected) against a bar of \u2265 0.30; Pedestrian recall was 0.1424 (3,646 of 25,605) against a bar of \u2265 0.10; Truck recall was 0.0 (0 of 17,883). The mechanics verdict recorded in `val_summary-dec1.json` is FAIL. A smoke run over 40 images produced 38 detections at 0.2 in 385.19 s (9.63 s per image).

Entry points: `fencebreak_lane1.py` and `fencebreak_lane1_gpu.py`; GPU notebook `lidar-fencebreak-lane1-gpu.ipynb`. Full record: `lidar-fencebreak-lane1-build-note.md`.
