@echo off
chcp 65001 >nul
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalador\criar_icone.ps1"
echo.
echo Pronto. Procure "LF STUDIO DIGITAL" na Area de Trabalho e no Menu Iniciar.
pause
