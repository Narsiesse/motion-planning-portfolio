# LiDAR nuScenes GT-sampling — cut-and-paste fine-tune

A fine-tune from the nuScenes fine-tuned weights in which Pedestrian and Cyclist instances from the training scenes are cut and pasted into training frames, graded on the validation scenes under both the standard and peak decoders.

After 10 epochs, under the standard decoder at the stack picks and IoU 0.5: Car precision 0.009481037924151697, recall 0.17757009345794392; Pedestrian recall 0.03355704697986577, unchanged from the starting weights; Cyclist true positives 0, against 1 for the starting weights. All four registered predictions for the run recorded false in the summary.

Entry point: `lidar-nuscenes-gtsample-local.ipynb`. Full record: `lidar-nuscenes-gtsample-build-note.md`; run summary in `lidar_nuscenes_gtsample_summary.json`.
