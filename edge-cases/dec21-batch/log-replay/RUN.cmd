@echo off
cd /d %~dp0
py run_log_replay.py
echo RUN FINISHED - send log-replay-results-dec21.json
pause
