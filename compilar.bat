@echo off
cd /d "%~dp0"
taskkill /im "MC Autoupdate.exe" /f >nul 2>&1
rem Usa el Python de Windows, no el de msys64
set "PY="
for /d %%d in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%d\python.exe" set "PY=%%d\python.exe"
for /d %%d in ("%LOCALAPPDATA%\Python\pythoncore-3*") do if exist "%%d\python.exe" set "PY=%%d\python.exe"
if not defined PY goto error
"%PY%" -m pip install --upgrade pyinstaller pillow requests
if errorlevel 1 goto error
"%PY%" -m PyInstaller --noconfirm --onefile --noconsole --name "MC Autoupdate" --icon "%CD%\icono.ico" --distpath . --workpath "%TEMP%\pyi" --specpath "%TEMP%\pyi" sincronizador.py
if errorlevel 1 goto error
echo.
echo LISTO: se creo "MC Autoupdate.exe". Ya podes cerrar esta ventana.
pause
exit /b
:error
echo.
echo Python usado: "%PY%"
echo ERROR: no se pudo compilar. Mandale una captura de esto a Claude.
pause
