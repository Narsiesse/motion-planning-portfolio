# LiDAR SSL pretraining — building the base

Self-supervised pretraining of the detector's pillar encoder and backbone on unlabelled CADC winter LiDAR, using masked reconstruction of the bird's-eye map (70% of occupied cells and 20% of empty cells masked). The run exports a detector initialisation for later fine-tuning.

The full run trained on 4,123 frames for 30 epochs; training loss fell from 0.8380075084377628 to 0.6169558274884557. On held-out training frames the model's masked-cell loss was 0.5665278321504593 against a corpus-mean baseline of 1.0060702028870583, a ratio of 0.5631096423735927 against the 0.8 bar.

Entry point: `lidar-ssl-pretrain.ipynb`. Full record: `lidar-ssl-pretrain-build-note.md` and `ssl-fire-packet-nov30.md`; run summary in `lidar-ssl-pretrain-summary.json`.
