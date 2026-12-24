@echo off
rem Abre o IndySim. GODOT = caminho do Godot 4.7.1. Opcional: Jogar.bat --stpete   ou   Jogar.bat --taruma
if "%GODOT%"=="" set "GODOT=%USERPROFILE%\Desktop\Engine\Godot_v4.7.1-stable_win64.exe"
start "" "%GODOT%" --path "%~dp0game" --fullscreen -- %*
