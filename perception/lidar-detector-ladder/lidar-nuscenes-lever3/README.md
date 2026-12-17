# LiDAR nuScenes lever 3 — peak-decode discipline

A decode-policy comparison on the fine-tuned detector, graded on the nuScenes-mini validation scenes: the standard per-class decoder against a peak decoder that takes one score-ordered list of peaks across all classes, capped at 50 per frame.

At the stack picks and IoU 0.5, peak decoding moved Car precision from 0.011487363899710319 to 0.03573023671281822 and Car recall from 0.21495327102803738 to 0.14953271028037382. Pedestrian precision moved from 0.0030111412225233363 to 0.00984898227183191, with recall from 0.03355704697986577 to 0.016778523489932886.

Entry point: `lidar-nuscenes-lever3-local.ipynb`. Full record: `lidar-nuscenes-lever3-build-note.md`; run summaries in `lidar_nuscenes_lever3_summary.json` and `lidar_nuscenes_lever3_summary-repro-nov30.json`.
