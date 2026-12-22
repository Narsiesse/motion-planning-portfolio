@echo off
cd /d %~dp0
py run_state_lattice.py
echo RUN FINISHED - send state-lattice-results-dec21.json
pause
