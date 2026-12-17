@echo off
setlocal
cd /d "%~dp0"
echo Starting local Hindsight. The first model download can take several minutes.
docker compose -f compose.local.yaml up -d
if errorlevel 1 goto failed
set "HINDSIGHT_URL=http://127.0.0.1:8888"
set "HINDSIGHT_API_KEY="
set "BANK_ID=sentinel-tickets"
curl.exe -sSf --max-time 5 --retry 60 --retry-delay 3 --retry-all-errors "%HINDSIGHT_URL%/health/ready"
if errorlevel 1 goto failed
where py >nul 2>nul
if errorlevel 1 (
  python sentinel.py demo --live --interactive
) else (
  py -3 sentinel.py demo --live --interactive
)
echo Inspect your local Hindsight bank at http://127.0.0.1:9999
echo After presenting, stop the server using docker compose -f compose.local.yaml down
pause
exit /b
:failed
echo Check that Docker Desktop is running or use Run-Live.cmd for Hindsight Cloud.
pause
exit /b 1
