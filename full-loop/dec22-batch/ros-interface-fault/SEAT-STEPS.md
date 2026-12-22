# Seat steps — Mac VM (green VM terminal)
Installs nothing. Run time about 1.5 min.

1. Mac: download ros-interface-fault-dec22.zip, confirm landed.
2. Mac terminal (%):
   scp ~/Downloads/ros-interface-fault-dec22.zip vm-host:~/
3. Green VM:
   cd ~ && unzip -o ros-interface-fault-dec22.zip -d ros-interface-fault-dec22 && cd ros-interface-fault-dec22 && bash RUN.sh
4. Screenshot final lines. Mac terminal:
   scp vm-host:~/ros-interface-fault-dec22/ros-interface-fault-results-dec22.json ~/Downloads/
5. Attach JSON + screenshot, even on BLOCKED.
