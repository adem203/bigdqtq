@echo off
REM Mini Netflix - Windows Batch Launcher
REM This script sets up the environment and runs the pipeline

setlocal enabledelayedexpansion

echo.
echo ===============================================================================
echo.
echo  MM   MM II NN   N II     NN  EE TTTTTT FFFFFF LL II XX   XX
echo  MMM MMM II NNN  N II    NNN  EE   TT   FF     LL II  XX  XX
echo  MM M MM II NNNN N II   NNNN  EEEEE   FF      LL II   XXXX
echo  MM   MM II NN NNN II  NN NNN EE     FF      LL II    XX XX
echo  MM   MM II NN  NN II NN  NN EE TTTTTT FF     LL II   XX   XX
echo.
echo  SPARK-POWERED RECOMMENDATION SYSTEM
echo.
echo ===============================================================================
echo.

REM Check Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

echo ^[1/5^] Checking Python installation...
python --version
echo.

REM Install/Update pip
echo ^[2/5^] Updating pip...
python -m pip install --quiet --upgrade pip
if errorlevel 1 (
    echo WARNING: Could not update pip
)
echo.

REM Install requirements
echo ^[3/5^] Installing dependencies...
python -m pip install --quiet -r requirements.txt
if errorlevel 1 (
    echo WARNING: Some dependencies may not have installed
)
echo.

REM Check for PySpark
echo ^[4/5^] Verifying PySpark installation...
python -c "import pyspark; print('PySpark version:', pyspark.__version__)" 2>nul
if errorlevel 1 (
    echo Installing PySpark...
    python -m pip install --quiet pyspark
)
echo.

REM Run pipeline
echo ^[5/5^] Launching Mini Netflix Pipeline...
echo.
python run_pipeline.py

pause
