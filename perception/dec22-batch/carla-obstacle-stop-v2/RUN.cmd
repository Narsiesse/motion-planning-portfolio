@echo off
set PYTHONUTF8=1
cd /d %~dp0
if exist carla-obstacle-stop-results-dec22-v2.json del carla-obstacle-stop-results-dec22-v2.json
if not exist "E:\content\venv\Scripts\python.exe" (
  echo BLOCKED venv python missing at E:\content\venv\Scripts\python.exe
  pause
  exit /b 2
)
"E:\content\venv\Scripts\python.exe" run_carla_obstacle_stop.py
echo RUN FINISHED - send carla-obstacle-stop-results-dec22-v2.json
pause
