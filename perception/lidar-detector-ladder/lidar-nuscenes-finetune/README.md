# LiDAR nuScenes fine-tune — repairing the detector on nuScenes-mini

The full-scale detector fine-tuned on the eight training scenes of nuScenes-mini and graded on the two validation scenes, against the unfine-tuned detector graded on the same scenes.

At the 0.3 reference threshold and IoU 0.5, Car recall rose from 0.03364485981308411 before fine-tuning to 0.21495327102803738 after, and Car precision from 0.002688172043010753 to 0.011487363899710319. Pedestrian recall rose from 0.0011185682326621924 to 0.03355704697986577. All three registered predictions for the run recorded true in the summary.

Entry point: `lidar-nuscenes-finetune-local.ipynb`. Full record: `lidar-nuscenes-finetune-build-note.md`; run summary in `lidar_nuscenes_finetune_summary.json`.
