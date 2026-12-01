@echo off
setlocal
cd /d "%~dp0"
python -m PyInstaller --noconfirm --clean --onefile --windowed --name MemCleaner --icon "assets\memcleaner-logo.ico" --add-data "assets\memcleaner-logo.png;assets" memcleaner.py
if errorlevel 1 (
    echo Falha ao compilar. Verifique se Python e PyInstaller estao instalados.
    pause
    exit /b 1
)
echo Executavel criado em dist\MemCleaner.exe
pause
