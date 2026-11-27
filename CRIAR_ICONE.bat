@echo off
chcp 65001 >nul
title Criar icone - LF STUDIO DIGITAL
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalador\criar_icone.ps1"
echo.
echo Se apareceu OK acima, procure "LF STUDIO DIGITAL" na Area de Trabalho e no Menu Iniciar.
pause
