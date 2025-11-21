@echo off
REM ============================================================================
REM Claude Desktop Configuration Script for Windows
REM Automatically adds BackOffice Kho Agent to Claude Desktop
REM ============================================================================

setlocal enabledelayedexpansion

echo.
echo ============================================================================
echo   Claude Desktop Configuration
echo ============================================================================
echo.

REM Get current directory (project root)
set "PROJECT_ROOT=%CD%"
echo [INFO] Project root: %PROJECT_ROOT%

REM Detect Python path in venv
set "PYTHON_PATH=%PROJECT_ROOT%\venv\Scripts\python.exe"
if not exist "%PYTHON_PATH%" (
    echo [ERROR] Python not found in venv!
    echo Please run setup.bat first
    pause
    exit /b 1
)
echo [OK] Python found: %PYTHON_PATH%

REM MCP server path
set "MCP_SERVER=%PROJECT_ROOT%\mcp_servers\backoffice_kho_agent_server.py"
if not exist "%MCP_SERVER%" (
    echo [ERROR] MCP server not found!
    echo Expected: %MCP_SERVER%
    pause
    exit /b 1
)
echo [OK] MCP server found: %MCP_SERVER%

REM Claude Desktop config path
set "CLAUDE_CONFIG=%APPDATA%\Claude\claude_desktop_config.json"
echo [INFO] Claude config: %CLAUDE_CONFIG%

REM Check if config directory exists
if not exist "%APPDATA%\Claude" (
    echo [ERROR] Claude Desktop not installed or never run before
    echo Please install and run Claude Desktop at least once
    pause
    exit /b 1
)

REM Backup existing config
if exist "%CLAUDE_CONFIG%" (
    echo [INFO] Backing up existing config...
    copy "%CLAUDE_CONFIG%" "%CLAUDE_CONFIG%.backup" >nul
    echo [OK] Backup created: %CLAUDE_CONFIG%.backup
)

REM Escape backslashes for JSON (double backslash)
set "JSON_PYTHON_PATH=%PYTHON_PATH:\=\\%"
set "JSON_MCP_SERVER=%MCP_SERVER:\=\\%"
set "JSON_PROJECT_ROOT=%PROJECT_ROOT:\=\\%"

REM Create or update config
echo [INFO] Updating Claude Desktop config...

REM Check if file exists and has content
if exist "%CLAUDE_CONFIG%" (
    findstr /C:"mcpServers" "%CLAUDE_CONFIG%" >nul 2>&1
    if !errorlevel! equ 0 (
        REM File has mcpServers - need to merge
        echo [INFO] Existing mcpServers found - manual merge required
        echo.
        echo Please add the following to your claude_desktop_config.json:
        echo.
        echo {
        echo   "mcpServers": {
        echo     "backoffice-kho": {
        echo       "command": "%JSON_PYTHON_PATH%",
        echo       "args": ["%JSON_MCP_SERVER%"],
        echo       "env": {
        echo         "PYTHONPATH": "%JSON_PROJECT_ROOT%",
        echo         "PYTHONIOENCODING": "utf-8",
        echo         "PYTHONUTF8": "1"
        echo       }
        echo     }
        echo   }
        echo }
        echo.
        echo Opening config file for manual editing...
        timeout /t 3 >nul
        notepad "%CLAUDE_CONFIG%"
        goto :restart_prompt
    )
)

REM Create new config or overwrite empty one
(
echo {
echo   "mcpServers": {
echo     "backoffice-kho": {
echo       "command": "%JSON_PYTHON_PATH%",
echo       "args": [
echo         "%JSON_MCP_SERVER%"
echo       ],
echo       "env": {
echo         "PYTHONPATH": "%JSON_PROJECT_ROOT%",
echo         "PYTHONIOENCODING": "utf-8",
echo         "PYTHONUTF8": "1"
echo       }
echo     }
echo   }
echo }
) > "%CLAUDE_CONFIG%"

echo [OK] Claude Desktop config updated

:restart_prompt
echo.
echo ============================================================================
echo   Configuration Complete!
echo ============================================================================
echo.
echo IMPORTANT: You must restart Claude Desktop for changes to take effect!
echo.
echo Steps to restart:
echo   1. Right-click Claude Desktop icon in system tray
echo   2. Choose "Quit"
echo   3. Re-open Claude Desktop
echo.
echo After restart, test with:
echo   "Tao phieu mua hang cho 100 khach goi dong"
echo.
echo Config file location:
echo   %CLAUDE_CONFIG%
echo.
echo ============================================================================
echo.
pause
