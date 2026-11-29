@echo off
setlocal
cd /d "%~dp0"
title Wuyou Helper - Startup
echo ==================================================
echo Wuyou Helper - startup diagnostics
echo First setup may take minutes. Keep this window open.
echo Arknights PC needs administrator input privileges.
echo Approve the Windows permission prompt when it appears.
echo ==================================================
echo [1/3] Looking for Python...
python -c "import sys; print(sys.executable)" 2>nul
if not errorlevel 1 goto use_python
py -3 -c "import sys; print(sys.executable)" 2>nul
if not errorlevel 1 goto use_py
echo ERROR: No usable Python found.
echo Install Python 3 with Tcl/Tk and pip, then retry.
goto finish
:use_python
echo [2/3] Checking dependencies and starting helper...
python -u bootstrap.py
goto result
:use_py
echo [2/3] Checking dependencies and starting helper...
py -3 -u bootstrap.py
:result
if errorlevel 1 echo ERROR: Startup failed. Please send startup.log.
echo [3/3] Helper process ended.
:finish
echo Diagnostic log: %~dp0startup.log
echo You can send a screenshot of this window.
pause
endlocal
