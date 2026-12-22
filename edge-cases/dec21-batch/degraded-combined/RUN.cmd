@echo off
cd /d %~dp0
py run_degraded_combined.py
echo RUN FINISHED - send degraded-combined-results-dec21.json
pause
