@echo off
set PYTHONUTF8=1
cd /d %~dp0
python run_one_loop.py
echo RUN FINISHED - send one-loop-results-dec21.json
pause
