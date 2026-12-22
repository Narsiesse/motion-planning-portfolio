@echo off
cd /d %~dp0
py run_hal_socketcan.py
echo RUN FINISHED - send hal-socketcan-results-dec21.json
pause
