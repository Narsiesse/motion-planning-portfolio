# Detector with Boxes — YOLO Fine-Tune

This folder contains a notebook that fine-tunes a pretrained YOLO11n detector on the COCO128 dataset, which ships with bounding-box labels, and compares the pretrained and fine-tuned weights on the same held-out images. Its own split is 102 train / 26 validation images, with seed 0.

Entry point: `detector-yolo.ipynb`.
