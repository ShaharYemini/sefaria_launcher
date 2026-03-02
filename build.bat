@echo off
:: ============================================================
::  Sefaria Launcher – Build Script
::  Run this once on any Windows PC that has Python installed.
::  It will create  dist\SefariaLauncher.exe
:: ============================================================

echo [1/3] Installing required packages...
pip install pyinstaller keyboard pystray Pillow --quiet

echo [2/3] Building exe...
pyinstaller ^
    --onefile ^
    --noconsole ^
    --name SefariaLauncher ^
    sefaria_launcher.py

echo [3/3] Done!
echo.
echo  The exe is at:  dist\SefariaLauncher.exe
echo.
echo  To run on startup automatically:
echo    Press Win+R, type:  shell:startup
echo    Copy SefariaLauncher.exe into that folder.
echo.
pause
