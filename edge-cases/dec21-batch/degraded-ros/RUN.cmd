@echo off
cd /d %~dp0
py run_degraded_ros.py
echo RUN FINISHED - send degraded-ros-results-dec21.json
pause
