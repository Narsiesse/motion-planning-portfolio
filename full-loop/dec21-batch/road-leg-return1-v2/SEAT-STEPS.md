# Seat steps (VM) - Road-leg RETURN tile 1 v2 (1000 m, westbound)

1. Mac terminal (`%`): download zip, confirm landed, then
   scp ~/Downloads/road-leg-return1-v2-dec21.zip narsiesse@192.168.64.3:~/
2. Green VM terminal (`narsiesse@beulah:~$`):
   unzip -o ~/road-leg-return1-v2-dec21.zip -d ~/road-leg-return1-v2-dec21 && cd ~/road-leg-return1-v2-dec21 && bash RUN.sh
   Screenshot final lines. Drive ~215 s at cruise.
3. Mac terminal (`%`):
   scp narsiesse@192.168.64.3:~/road-leg-return1-v2-dec21/road-leg-return1-v2-results-dec21.json ~/Downloads/road-leg-return1-v2-true.json
   Attach road-leg-return1-v2-true.json (unique newest name).
