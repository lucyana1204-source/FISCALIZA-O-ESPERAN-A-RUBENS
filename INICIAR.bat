@echo off
chcp 65001 >nul
title LF STUDIO DIGITAL
cd /d "%~dp0"
if exist "ferramentas\ffmpeg\bin" set "PATH=%CD%\ferramentas\ffmpeg\bin;%PATH%"
if not exist ".venv\Scripts\python.exe" (
  echo O sistema ainda nao foi instalado. De duplo clique em INSTALAR.bat primeiro.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m lfstudio abrir
if errorlevel 1 pause
