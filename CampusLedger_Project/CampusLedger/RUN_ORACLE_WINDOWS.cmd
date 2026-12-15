@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\run-oracle-windows.ps1"
if errorlevel 1 echo Oracle checks did not pass. Read the output above.
pause
