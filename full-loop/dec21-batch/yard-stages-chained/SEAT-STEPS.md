# Seat steps (VM)

1. Mac terminal (`%`): download zip, confirm landed, then
   scp ~/Downloads/yard-stages-chained-dec21.zip narsiesse@192.168.64.3:~/
2. Green VM terminal (`narsiesse@beulah:~$`):
   unzip -o ~/yard-stages-chained-dec21.zip -d ~/yard-stages-chained-dec21 && cd ~/yard-stages-chained-dec21 && bash RUN.sh
   Screenshot final lines. Chain takes several minutes; stage
   lines print as each stage finishes.
3. Mac terminal (`%`):
   scp narsiesse@192.168.64.3:~/yard-stages-chained-dec21/yard-stages-chained-results-dec21.json ~/Downloads/yard-stages-chained-true.json
   Attach yard-stages-chained-true.json (unique name, newest in
   Downloads; avoids the old-overwrite Date Added trap).
