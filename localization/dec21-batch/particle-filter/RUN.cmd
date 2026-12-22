@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
python run_particle_filter.py
echo RUN FINISHED - send particle-filter-results-dec21.json
pause
