@echo off
set PYTHONUTF8=1
cd /d %~dp0
if exist carla-sensor-slice-results-dec22-v5.json del carla-sensor-slice-results-dec22-v5.json
if not exist "E:\content\venv\Scripts\python.exe" (
  echo BLOCKED venv python missing at E:\content\venv\Scripts\python.exe
  pause
  exit /b 2
)
"E:\content\venv\Scripts\python.exe" run_carla_sensor_slice.py
echo RUN FINISHED - send carla-sensor-slice-results-dec22-v5.json
pause
