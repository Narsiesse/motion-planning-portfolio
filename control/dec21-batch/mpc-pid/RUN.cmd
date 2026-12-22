@echo off
cd /d %~dp0
py run_mpc_pid.py
echo RUN FINISHED - send mpc-pid-results-dec21.json
pause
