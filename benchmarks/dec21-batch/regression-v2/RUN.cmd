@echo off
cd /d %~dp0
set PYTHONUTF8=1
echo Regression suite Dec21 v2 - 26 cases - 3050
python run_regression_dec21.py
echo RUN FINISHED - send regression-dec21-v2-results.json
pause
