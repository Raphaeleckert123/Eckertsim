@echo off
rem Abre o IndySim. Opcional: Jogar.bat --stpete   ou   Jogar.bat --taruma
start "" "C:\Users\Raphael\Desktop\Engine\Godot_v4.7.1-stable_win64.exe" --path "%~dp0game" --fullscreen -- %*
