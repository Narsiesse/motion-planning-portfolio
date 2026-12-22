Mac terminal (%): scp ~/Downloads/gazebo-drive-v7-dec21.zip narsiesse@192.168.64.3:~/
Green VM terminal (narsiesse@beulah:~$): unzip -o ~/gazebo-drive-v7-dec21.zip -d ~/gazebo-drive-dec21 && cd ~/gazebo-drive-dec21 && bash RUN.sh
Screenshot final lines. Mac (%): scp results json back, attach.


V4 fix: base_link raised 0.12 m, base cylinder length 0.2 m so it no longer rests on ground plane anchoring robot while wheel odometry integrates. Consistency gate: odom displacement >5 m with true displacement <25% aborts BLOCKED_POSE_INCONSISTENT. Bars unchanged.
