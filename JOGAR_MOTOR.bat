@echo off
cd /d "%~dp0"
if not exist build\motor.exe (
  echo O motor ainda nao foi compilado. Rode: python build.py motor
  pause
  exit /b 1
)
start "" build\motor.exe game
