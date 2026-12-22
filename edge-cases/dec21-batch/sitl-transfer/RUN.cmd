@echo off
cd /d %~dp0
py run_sitl_transfer.py
echo RUN FINISHED - send sitl-transfer-results-dec21.json
pause
