@echo off
title YAQIZ server
cd /d "%~dp0"
echo Starting YAQIZ on http://localhost:8000 ...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0server.ps1"
echo.
echo The server stopped. If you see a red error above, send a screenshot of this window.
pause
