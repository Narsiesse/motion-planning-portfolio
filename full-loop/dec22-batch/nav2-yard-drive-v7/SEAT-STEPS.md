# Seat steps v7 - Mac VM (green VM terminal)
v7: plan gate + gated FollowPath. Bars unchanged. Installs nothing.

1. Mac: download ros-nav2-drive-dec22-v7.zip, confirm landed.
2. Mac terminal (%):
   scp ~/Downloads/ros-nav2-drive-dec22-v7.zip narsiesse@192.168.64.3:~/
3. Green VM:
   cd ~ && unzip -o ros-nav2-drive-dec22-v7.zip -d ros-nav2-drive-dec22-v7 && cd ros-nav2-drive-dec22-v7 && bash RUN.sh
4. Screenshot final lines. Mac terminal:
   scp narsiesse@192.168.64.3:~/ros-nav2-drive-dec22-v7/ros-nav2-drive-results-dec22-v7.json ~/Downloads/
5. Attach JSON + screenshot, even on BLOCKED.
