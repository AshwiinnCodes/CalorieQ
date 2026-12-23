@echo off
setlocal EnableExtensions DisableDelayedExpansion
title CalorieQ Launcher
cd /d "%~dp0" || goto :failed

echo.
echo ========================================
echo           CalorieQ Launcher
echo ========================================
echo.

if not exist "app.py" (
    echo ERROR: Extract the entire project ZIP before running start.bat.
    goto :failed
)
if not exist "fine_tuned_food_model.h5" (
    echo ERROR: The trained model file is missing.
    goto :failed
)

rem Keep the environment outside OneDrive and the project folder.
set "VENV=%LOCALAPPDATA%\CalorieQ\venv"
set "PY=%VENV%\Scripts\python.exe"

if exist "%PY%" (
    "%PY%" -c "import sys, struct; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,12) and struct.calcsize('P') == 8 else 1)" >nul 2>&1
    if not errorlevel 1 goto :environment_ready
    echo ERROR: The existing CalorieQ environment cannot be used.
    echo Rename the folder "%VENV%" and run this launcher again.
    goto :failed
)

echo Creating the Python environment...
py -3.11 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 (
    py -3.11 -m venv "%VENV%"
    goto :check_environment
)
py -3.12 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 (
    py -3.12 -m venv "%VENV%"
    goto :check_environment
)
py -3.10 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 (
    py -3.10 -m venv "%VENV%"
    goto :check_environment
)
python -c "import sys, struct; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,12) and struct.calcsize('P') == 8 else 1)" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Install 64-bit Python 3.11 from https://www.python.org/downloads/
    echo Select Add Python to PATH during installation, then run this file again.
    goto :failed
)
python -m venv "%VENV%"

:check_environment
if errorlevel 1 goto :failed
if not exist "%PY%" goto :failed

:environment_ready
rem Install on the first run or if the dependency list has changed.
if not exist "%VENV%\calorieq-requirements.txt" goto :install
fc /b "requirements.txt" "%VENV%\calorieq-requirements.txt" >nul 2>&1
if errorlevel 1 goto :install
"%PY%" -c "import importlib.util as u; import sys; sys.exit(0 if all(u.find_spec(m) for m in ('flask','werkzeug','tensorflow','pandas','numpy','PIL','requests','dotenv')) else 1)" >nul 2>&1
if not errorlevel 1 goto :launch

:install
echo Installing requirements. The first run may take several minutes...
"%PY%" -m pip install --upgrade pip
if errorlevel 1 goto :failed
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto :failed
copy /y "requirements.txt" "%VENV%\calorieq-requirements.txt" >nul
if errorlevel 1 goto :failed

:launch
echo Starting CalorieQ. Loading the AI model...
echo Keep this window open while using the application.
"%PY%" launch.py
if errorlevel 1 goto :failed
echo CalorieQ has stopped.
pause
exit /b 0

:failed
echo.
echo CalorieQ could not start. Review the error above.
pause
exit /b 1
