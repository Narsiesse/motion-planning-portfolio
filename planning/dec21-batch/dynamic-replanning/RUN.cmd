@echo off
set PYTHONUTF8=1
cd /d %~dp0
python run_dynamic_replanning.py
echo RUN FINISHED - send dynamic-replanning-results-dec21.json
pause
