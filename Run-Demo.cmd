@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python sentinel.py demo --interactive
) else (
  py -3 sentinel.py demo --interactive
)
if errorlevel 1 echo Review the message above. Python 3.11 or newer is recommended.
pause
