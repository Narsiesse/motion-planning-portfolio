# LiDAR nuScenes v2 — hard-negative fine-tune

A hard-negative fine-tune from the nuScenes fine-tuned weights: false-positive cells mined on the training scenes receive extra loss weight, and the result is graded on the validation scenes under both the standard and peak decoders.

After 10 epochs, under the peak decoder at the stack picks and IoU 0.5: Car precision 0.030090684253915912, recall 0.13644859813084112, against 0.03573023671281822 and 0.14953271028037382 for the starting weights. Under the standard decoder: Car precision 0.010113147091218584, recall 0.18878504672897195. All three registered predictions for the run recorded false in the summary.

Entry point: `lidar-nuscenes-v2-local.ipynb`. Full record: `lidar-nuscenes-v2-build-note.md`; run summary in `lidar_nuscenes_v2_summary.json`.
