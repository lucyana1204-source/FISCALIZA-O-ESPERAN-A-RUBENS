@echo off
chcp 65001 >nul
title Atualizar - LF STUDIO DIGITAL
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalador\atualizar.ps1"
echo.
pause
