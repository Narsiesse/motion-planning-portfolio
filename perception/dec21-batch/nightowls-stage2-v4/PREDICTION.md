# NightOwls stage 2 v3 — prediction registered before seat run

Seat: 3060. Stage1 READY_STAGE2_TRAIN: train 5115 / val 1279, overlap 0,
pool 6394 annotated in part001 (E:\nightowls-subset).
One variable: fine-tuning. Same Faster R-CNN MobileNetV3-Large FPN (COCO pretrained),
same frozen val, same checker. Fine-tune = backbone body frozen, FPN+RPN+ROI heads,
2 epochs, batch 4, lr 0.002 SGD, seed 20261221.
GT: pedestrian+bicycledriver+motorbikedriver mapped to person (label 1), disclosed.
Metric: recall at fixed FP/image (primary 0.1, also 1.0), IoU>=0.5 greedy matching,
threshold grid 0.01-0.95. Independent checker recounts from saved raw detections+GT.
Kill rule: fine-tuned recall@0.1FP must BEAT pretrained, else BAR_MISS stands.
Prediction: fine-tuned beats pretrained at 0.1 FP/img (night domain shift).
Fence: 384 resized subset one part; no full/original-res claim; add outside 50, count unchanged.

v3 fix (env only, design/bars identical): FRESH venv E:\nightowls-venv-v3, prep-env
untouched. Root cause v1: unpinned latest torchvision vs torch 2.7.1 (DLL entry-point,
torchvision::nms missing). v2 in-place force-reinstall into prep-env BLOCKED again:
locked _C.pyd left corrupt/partial torchvision (entry-point toScalarType, nms missing
after reinstall). v3 installs torch==2.7.1+cu126 + torchvision==0.22.1+cu126 +
pillow==11.2.1 TOGETHER in one pip command into the fresh venv, then smoke_env.py
verifies exact pins + a real nms call + CUDA before training; runner re-verifies and
never pip-installs. Sized: ~2.5 GB download, ~6 GB disk on E:, pip cache on E:;
COCO weights ~70 MB to E:\nightowls-subset\torch-cache. Marker file skips reinstall
on rerun; checkpoint per epoch in E:\nightowls-subset\stage2 resumes eval.
Laps: timestamped [LAP ...] from second zero (venv/install/smoke), eval every 25
batches, TRAIN every 50 steps with mean loss, also appended to lap.log.

v4 fix (data only, design/bars identical): v3 seat BLOCKED train 0 val 0 -
manifest/annotations read, GT filter emptied both, pretrained eval wasted on
empty val. v4 censuses first (manifest counts/samples, annotation files,
category counts, raw bbox max/sample, image dims, GT keys, intersections),
decides bbox coordinate space from census numbers (normalized / already-384 /
original-res scaled by image dims), stem-remap fallback, gates train>=2500
val>=600 BEFORE any model build else BLOCKED_DATA_CENSUS with census in JSON.
Reuses v3 venv E:\nightowls-venv-v3 (smoke re-verified, no reinstall).
