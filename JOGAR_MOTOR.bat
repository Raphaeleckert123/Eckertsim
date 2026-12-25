@echo off
cd /d "%~dp0"
if exist build\motor.exe (start "" build\motor.exe game) else (start "" game\bin\EckertSim.exe game)
