@echo off
setlocal
cd /d "%~dp0"
py -3.12 -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto :error
py -3.12 -m PyInstaller --noconfirm --clean --windowed --onedir --name "VOID Counter Picker" --icon "assets\void_icon.ico" --add-data "assets;assets" main.py
if errorlevel 1 goto :error
echo.
echo Build erfolgreich: dist\VOID Counter Picker\VOID Counter Picker.exe
echo Zum Erstellen des Installers: ISCC.exe VOID_COUNTER_PICKER.iss
pause
exit /b 0
:error
echo BUILD FEHLGESCHLAGEN. Bitte die Fehlermeldung pruefen.
pause
exit /b 1
