@echo off
setlocal
cd /d "%~dp0"
if not exist "dist\MemCleaner.exe" (
    echo Executavel nao encontrado. Gere primeiro a pasta dist com build.bat.
    pause
    exit /b 1
)
start "" "dist\MemCleaner.exe"
