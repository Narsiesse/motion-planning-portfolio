@echo off
cd /d %~dp0
py run_patch13_instrument.py
echo RUN FINISHED - send patch13-instrument-results-dec21.json
pause
