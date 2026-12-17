# AutoE2E Capstone — Full Official Protocol Evaluation

This project reproduces the vendor's official KITScenes validation evaluation on the public release, using both published checkpoints (`kitscenes-epoch-5` and `nuplan-epoch-5`) over 117 partitions and 11,035 samples. The vendor's published full-set reference for the kitscenes checkpoint is ADE @ 3 s 0.744916487594762.

An earlier scoped grading run in this folder, on 110 samples, measured ADE@3s 0.4136 (1s 0.1292 / 2s 0.2330 / 5s 0.9384), FDE@3s 1.0304, and coverage 0.78125.

Entry point: `autoe2e-capstone.ipynb`.
