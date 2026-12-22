@echo off
cd /d %~dp0
py run_dwb_mppi.py
echo RUN FINISHED - send dwb-mppi-results-dec21.json
pause
