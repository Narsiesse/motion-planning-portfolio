# Seat steps v2 — Mac % / green VM $ pattern
v2 is an OVERLAY on the v1 folder already on the VM (yard_map,
yard_core, poses stay from v1; runner/params/RUN replaced).
Mac terminal (%): download nav2-plan-v2-dec21.zip, confirm landed, then
  scp ~/Downloads/nav2-plan-v2-dec21.zip narsiesse@192.168.64.3:~/
Green VM terminal (narsiesse@beulah:~$):
  unzip -o ~/nav2-plan-v2-dec21.zip -d ~/nav2-plan-dec21 && cd ~/nav2-plan-dec21 && bash RUN.sh
Screenshot final lines. Mac terminal (%):
  scp narsiesse@192.168.64.3:~/nav2-plan-dec21/nav2-plan-results.json ~/Downloads/
Attach nav2-plan-results.json here. Installs nothing; runner spawns
and kills its own map/planner/TF nodes, logs beside it.
