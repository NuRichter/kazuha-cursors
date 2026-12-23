@echo off
title Kazuha cursors
if not exist "%~dp0cursors\setup.ps1" (
  echo.
  echo   Please extract the zip first.
  echo   Right click the zip, choose Extract All, open the new folder and try again.
  echo.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0cursors\setup.ps1" -Uninstall
pause
