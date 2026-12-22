# Seat steps (VM) - vm-claim-gate-dec21

1. Mac terminal (`%`): download zip, confirm landed, then
   scp ~/Downloads/vm-claim-gate-dec21.zip narsiesse@192.168.64.3:~/
2. Green VM terminal:
   unzip -o ~/vm-claim-gate-dec21.zip -d ~/vm-claim-gate-dec21 && cd ~/vm-claim-gate-dec21 && bash RUN.sh
   Screenshot final lines.
3. Mac terminal (`%`):
   scp narsiesse@192.168.64.3:~/vm-claim-gate-dec21/claim-gate-results-dec21.json ~/Downloads/vm-claim-gate-dec21-true.json
   Attach vm-claim-gate-dec21-true.json.
