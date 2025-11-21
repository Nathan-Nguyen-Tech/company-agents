@echo off
REM ============================================================================
REM BackOffice Kho Agent - Automated Windows Installer
REM Version: 2.0.0
REM ============================================================================

echo.
echo ============================================================================
echo   BackOffice Kho Agent - Windows Installation
echo ============================================================================
echo.

REM Check Python version
echo [1/7] Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.10 or higher.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% found

REM Check Python version >= 3.10
python -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo [ERROR] Python version must be 3.10 or higher!
    echo Current version: %PYTHON_VERSION%
    pause
    exit /b 1
)

echo.
echo [2/7] Creating virtual environment...
if exist venv (
    echo [SKIP] Virtual environment already exists
) else (
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created
)

echo.
echo [3/7] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment activated

echo.
echo [4/7] Upgrading pip...
python -m pip install --upgrade pip --quiet
echo [OK] Pip upgraded

echo.
echo [5/7] Installing dependencies...
echo This may take a few minutes...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    echo Try running: pip install -r requirements.txt
    pause
    exit /b 1
)
echo [OK] Dependencies installed

echo.
echo [6/7] Verifying installation...
python -c "from agents.backoffice_kho_agent import BackOfficeKhoAgent; print('[OK] Agent module loaded successfully')"
if errorlevel 1 (
    echo [ERROR] Agent module failed to load
    echo Please check your installation
    pause
    exit /b 1
)

echo.
echo [7/7] Testing Google Sheets connection...
python -c "import gspread; from google.oauth2.service_account import Credentials; print('[OK] Google Sheets packages installed')"
if errorlevel 1 (
    echo [WARNING] Google Sheets packages not properly installed
    echo You may need to configure service account credentials
)

echo.
echo ============================================================================
echo   Installation Complete!
echo ============================================================================
echo.
echo Next steps:
echo   1. Place your service-account-key.json in Config\ folder
echo   2. Update agents\backoffice_kho_agent\config.yaml with your spreadsheet ID
echo   3. Run: setup_claude_desktop.bat to configure Claude Desktop
echo.
echo To test the installation:
echo   venv\Scripts\activate
echo   python test_backoffice_kho_manual.py
echo.
echo For detailed setup guide, see: SETUP_GUIDE.md
echo ============================================================================
echo.
pause
