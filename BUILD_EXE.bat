@echo off
cd /d "%~dp0"
py -3.12 -m pip install -r requirements.txt pyinstaller
py -3.12 -m PyInstaller --noconfirm --clean --windowed --name "VOID Counter Picker" --icon "assets\void_icon.ico" --add-data "assets;assets" main.py
echo.
echo Build fertig. EXE: dist\VOID Counter Picker\VOID Counter Picker.exe
echo Danach VOID_COUNTER_PICKER.iss mit Inno Setup Compiler (ISCC.exe) bauen.
pause
