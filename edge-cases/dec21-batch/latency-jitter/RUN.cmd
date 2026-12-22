@echo off
cd /d %~dp0
py run_latency_jitter.py
echo RUN FINISHED - send latency-jitter-results-dec21.json
pause
