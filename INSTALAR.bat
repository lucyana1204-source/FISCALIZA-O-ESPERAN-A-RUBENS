@echo off
chcp 65001 >nul
title Instalador - LF STUDIO DIGITAL
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalador\instalar.ps1"
echo.
pause
