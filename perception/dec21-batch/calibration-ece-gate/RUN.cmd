@echo off
cd /d %~dp0
set PYTHONUTF8=1
set PYTHONUNBUFFERED=1
echo [LAP %TIME%] Calibration ECE gate - 3050 - primary 10 equal-width bins, T=0.75
echo [LAP %TIME%] Reading C:\content\bib-calibration\calib_scores.jsonl - no bootstrap in this pack
py run_calibration_ece_gate.py
if errorlevel 9009 python run_calibration_ece_gate.py
echo [LAP %TIME%] RUN FINISHED - send calibration-ece-gate-results-dec21.json
pause
