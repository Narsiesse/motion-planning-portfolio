@echo off
cd /d %~dp0
set PYTHONUNBUFFERED=1
set PYTHONUTF8=1
set VENV=E:\nightowls-venv-v3
echo [LAP %TIME%] NightOwls stage2 v4 - census first, reuses v3 venv - 3060
echo [LAP %TIME%] v3 BLOCKED train 0 val 0 stands; v4 censuses data and gates BEFORE model build
if not exist "%VENV%\Scripts\python.exe" (echo BLOCKED_VENV_MISSING - rerun v3 pack first to create venv & pause & exit /b 1)
"%VENV%\Scripts\python.exe" smoke_env.py
if errorlevel 1 (echo BLOCKED_SMOKE - screenshot this window & pause & exit /b 1)
echo [LAP %TIME%] smoke PASS - census laps next, then training only if census gate passes
"%VENV%\Scripts\python.exe" run_nightowls_stage2.py
echo [LAP %TIME%] RUN FINISHED - send nightowls-stage2-v4-results-dec21.json
pause
