# Seat steps (VM) - vm-publish-chain-dec21

1. Mac terminal (`%`): download zip, confirm landed, then
   scp ~/Downloads/vm-publish-chain-dec21.zip narsiesse@192.168.64.3:~/
2. Green VM terminal:
   unzip -o ~/vm-publish-chain-dec21.zip -d ~/vm-publish-chain-dec21 && cd ~/vm-publish-chain-dec21 && bash RUN.sh
   Screenshot final lines.
3. Mac terminal (`%`):
   scp narsiesse@192.168.64.3:~/vm-publish-chain-dec21/publish-chain-results-dec21.json ~/Downloads/vm-publish-chain-dec21-true.json
   Attach vm-publish-chain-dec21-true.json.
