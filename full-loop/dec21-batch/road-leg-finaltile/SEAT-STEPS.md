# Seat steps (VM) - Road-leg FINAL short tile (170 m, eastbound)

1. Mac terminal (`%`): download zip, confirm landed, then
   scp ~/Downloads/road-leg-finaltile-dec21.zip narsiesse@192.168.64.3:~/
2. Green VM terminal (`narsiesse@beulah:~$`):
   unzip -o ~/road-leg-finaltile-dec21.zip -d ~/road-leg-finaltile-dec21 && cd ~/road-leg-finaltile-dec21 && bash RUN.sh
   Screenshot final lines. Drive ~45 s at cruise.
3. Mac terminal (`%`):
   scp narsiesse@192.168.64.3:~/road-leg-finaltile-dec21/road-leg-finaltile-results-dec21.json ~/Downloads/road-leg-finaltile-true.json
   Attach road-leg-finaltile-true.json (unique newest name).
