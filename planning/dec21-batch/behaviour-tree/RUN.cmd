@echo off
set PYTHONUTF8=1
cd /d %~dp0
python run_behaviour_tree.py
echo RUN FINISHED - send behaviour-tree-results-dec21.json
pause
