@echo off
set PYTHONUTF8=1
cd /d %~dp0
python run_safety_shield.py
echo RUN FINISHED - send safety-shield-results-dec21.json
pause
