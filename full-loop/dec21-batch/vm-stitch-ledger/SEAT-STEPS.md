# Seat steps (VM) - vm-stitch-ledger-dec21

1. Mac terminal (`%`): download zip, confirm landed, then
   scp ~/Downloads/vm-stitch-ledger-dec21.zip narsiesse@192.168.64.3:~/
2. Green VM terminal:
   unzip -o ~/vm-stitch-ledger-dec21.zip -d ~/vm-stitch-ledger-dec21 && cd ~/vm-stitch-ledger-dec21 && bash RUN.sh
   Screenshot final lines.
3. Mac terminal (`%`):
   scp narsiesse@192.168.64.3:~/vm-stitch-ledger-dec21/stitch-ledger-results-dec21.json ~/Downloads/vm-stitch-ledger-dec21-true.json
   Attach vm-stitch-ledger-dec21-true.json.
