# Seat steps (VM) - Road-leg RETURN FINAL short tile (60 m, westbound)

1. Mac terminal (`%`): download zip, confirm landed, then
   scp ~/Downloads/road-leg-returnfinal-dec21.zip narsiesse@192.168.64.3:~/
2. Green VM terminal (`narsiesse@beulah:~$`):
   unzip -o ~/road-leg-returnfinal-dec21.zip -d ~/road-leg-returnfinal-dec21 && cd ~/road-leg-returnfinal-dec21 && bash RUN.sh
   Screenshot final lines. Drive ~20 s at cruise.
3. Mac terminal (`%`):
   scp narsiesse@192.168.64.3:~/road-leg-returnfinal-dec21/road-leg-returnfinal-results-dec21.json ~/Downloads/road-leg-returnfinal-true.json
   Attach road-leg-returnfinal-true.json (unique newest name).
