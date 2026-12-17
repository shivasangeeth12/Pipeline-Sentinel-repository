@echo off
setlocal
cd /d "%~dp0"
set "PY=py -3"
where py >nul 2>nul
if errorlevel 1 set "PY=python"
if not exist ".sentinel\keys.json" if not defined HINDSIGHT_API_KEY if not defined HINDSIGHT_URL (
  %PY% sentinel.py setup
  if errorlevel 1 goto finish
)
choice /c YN /m "Use Groq as well as Hindsight? A Groq key is required for Y"
if errorlevel 2 (
  %PY% sentinel.py demo --interactive --live
) else (
  %PY% sentinel.py demo --interactive --live --ai
)
:finish
pause
