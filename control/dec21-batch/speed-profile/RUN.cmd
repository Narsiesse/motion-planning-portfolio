@echo off
set PYTHONUTF8=1
cd /d %~dp0
python run_speed_profile.py
echo RUN FINISHED - send speed-profile-results-dec21.json
pause
