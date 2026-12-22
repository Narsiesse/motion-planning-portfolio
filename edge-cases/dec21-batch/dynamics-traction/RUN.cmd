@echo off
cd /d %~dp0
py run_dynamics_traction.py
echo RUN FINISHED - send dynamics-traction-results-dec21.json
pause
