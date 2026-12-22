@echo off
cd /d %~dp0
py run_probabilistic_prediction.py
echo RUN FINISHED - send probabilistic-prediction-results-dec21.json
pause
