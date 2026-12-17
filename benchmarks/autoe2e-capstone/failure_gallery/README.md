# Failure gallery — how this folder fills


This folder is **empty by design** until the evaluation actually runs in
Narsiesse's Colab/GPU session. A failure gallery with no run behind it
would be fabricated results, so nothing is pre-populated.

When the eval runs, Build-on 3 in `../autoe2e-showpiece.ipynb`:

1. Ranks every validation sample by ADE @ 3 s, worst first.
2. Takes the worst N (default 20).
3. Writes one subfolder per scene: `scene_<id>/` containing the predicted
   vs ground-truth trajectory data and a one-line `meta.json`
   (scene id, ADE, FDE, feasibility verdict, scenario bucket).
4. Rebuilds `index.csv` in this folder: one row per gallery scene.

Licence note: do **not** copy KITScenes camera images into this folder
for any public version — KITScenes-Multimodal data is CC BY-NC 4.0 and
the checkpoints are CC BY-NC-SA 4.0. Trajectory plots drawn from the
numbers are fine; source camera frames are not redistributed here.
