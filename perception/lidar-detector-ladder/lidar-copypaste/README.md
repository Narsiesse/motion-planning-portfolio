# LiDAR copy-paste augmentation — feeding the small classes

Copy-paste augmentation for detector training: labelled Pedestrian and Cyclist instances are pasted into training frames under stated placement rules, to increase the small classes' share of the training data.

The folder contains Colab and local editions of the notebook and its build note. The build note records the desk smoke run: 2 epochs on 24 frames, training loss 0.9225 → 0.6405, with all 47 smoke pastes proved point-for-point by the pasted-instance checker. No full-scale graded result is recorded in this folder.

Entry points: `lidar-copypaste-local.ipynb` and `lidar-copypaste-colab.ipynb`. Full record: `lidar-copypaste-build-note.md`.
