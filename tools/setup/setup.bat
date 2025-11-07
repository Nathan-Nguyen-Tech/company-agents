@echo off
REM Company Agents Setup Script for Windows
REM Tu dong cai dat va cau hinh moi truong

echo.
echo ========================================
echo    Company Agents Setup Script
echo ========================================
echo.

REM Check Python
echo [*] Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://www.python.org/
    pause
    exit /b 1
)

python -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3.10+ is required
    python --version
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python version: %PYTHON_VERSION%
echo.

REM Navigate to project root (2 levels up from tools/setup/)
cd ..\..

REM Create virtual environment
echo [*] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [INFO] Virtual environment already exists
)
echo.

REM Activate virtual environment
echo [*] Activating virtual environment...
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo [*] Upgrading pip...
python -m pip install --upgrade pip --quiet
echo [OK] pip upgraded
echo.

REM Install dependencies
echo [*] Installing dependencies...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed
echo.

REM Create .env file
if not exist ".env" (
    echo [*] Creating .env file...
    copy .env.example .env >nul
    echo [OK] .env file created (you may need to edit it)
) else (
    echo [INFO] .env file already exists
)
echo.

REM Generate sample data
echo [*] Generating sample data...
cd data\sales
python create_sample_data.py
if errorlevel 1 (
    echo [ERROR] Failed to generate sample data
    cd ..\..
    pause
    exit /b 1
)
cd ..\..
echo.

REM Test agent
echo [*] Testing Sales Agent...
python -c "from agents.sales_agent import SalesReportAgent; agent = SalesReportAgent(); print('[OK] Sales Agent loaded successfully')"
if errorlevel 1 (
    echo [ERROR] Failed to load Sales Agent
    pause
    exit /b 1
)
echo.

REM Summary
echo.
echo ========================================
echo [OK] Setup Complete!
echo ========================================
echo.
echo Project structure:
echo    - data\         : Sample sales data files
echo    - reports\      : Generated reports will be saved here
echo    - agents\       : Agent implementations
echo    - mcp_servers\  : MCP servers for Claude Desktop
echo.
echo Next steps:
echo    1. Review and edit .env file if needed
echo    2. Test the agent: python examples\quick_test.py
echo    3. Configure Claude Desktop (see README.md)
echo    4. Start using: "Tao bao cao ban hang thang 10"
echo.
echo For more information, see README.md
echo.
pause
