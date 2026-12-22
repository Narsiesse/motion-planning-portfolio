@echo off
cd /d %~dp0
py run_own_plugin_vs_smac.py
echo RUN FINISHED - send own-plugin-vs-smac-results-dec21.json
pause
