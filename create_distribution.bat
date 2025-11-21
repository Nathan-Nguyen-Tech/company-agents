@echo off
REM ============================================================================
REM Create Distribution Package
REM Creates a clean ZIP package for distribution
REM ============================================================================

echo.
echo ============================================================================
echo   Creating Distribution Package
echo ============================================================================
echo.

REM Set distribution name
set "DIST_NAME=BackOffice-Kho-Agent-v2.0.0"
set "DIST_DIR=dist"

REM Create dist directory
if not exist "%DIST_DIR%" mkdir "%DIST_DIR%"

echo [1/5] Cleaning up temporary files...
REM Remove Python cache
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /s /q *.pyc 2>nul

REM Remove test artifacts
if exist .pytest_cache rd /s /q .pytest_cache
if exist htmlcov rd /s /q htmlcov
if exist .coverage del /q .coverage

echo [OK] Cleanup complete

echo.
echo [2/5] Creating package structure...

REM Create temp directory for packaging
set "TEMP_DIR=%DIST_DIR%\%DIST_NAME%"
if exist "%TEMP_DIR%" rd /s /q "%TEMP_DIR%"
mkdir "%TEMP_DIR%"

echo [OK] Package directory created

echo.
echo [3/5] Copying essential files...

REM Copy essential directories
xcopy /E /I /Q agents "%TEMP_DIR%\agents"
xcopy /E /I /Q mcp_servers "%TEMP_DIR%\mcp_servers"
xcopy /E /I /Q tests "%TEMP_DIR%\tests"

REM Create Config directory with README
mkdir "%TEMP_DIR%\Config"
(
echo # Service Account Key
echo.
echo Place your `service-account-key.json` file in this directory.
echo.
echo Steps:
echo 1. Download JSON key from Google Cloud Console
echo 2. Rename to: service-account-key.json
echo 3. Place in this Config/ folder
echo.
echo Do NOT commit this file to version control!
) > "%TEMP_DIR%\Config\README.md"

REM Copy root files
copy requirements.txt "%TEMP_DIR%\"
copy setup.bat "%TEMP_DIR%\"
copy setup.sh "%TEMP_DIR%\"
copy setup_claude_desktop.bat "%TEMP_DIR%\"
copy setup_claude_desktop.sh "%TEMP_DIR%\"
copy setup_inventory_sheet.py "%TEMP_DIR%\"
copy .env.example "%TEMP_DIR%\"
copy .gitignore "%TEMP_DIR%\"

REM Copy documentation
copy README.md "%TEMP_DIR%\"
copy QUICK_INSTALL.md "%TEMP_DIR%\"
copy SETUP_GUIDE.md "%TEMP_DIR%\"
copy BACKOFFICE_KHO_QUICKSTART.md "%TEMP_DIR%\" 2>nul
copy CLAUDE_DESKTOP_USAGE_GUIDE.md "%TEMP_DIR%\" 2>nul

REM Copy test scripts (optional)
copy test_backoffice_kho_manual.py "%TEMP_DIR%\" 2>nul
copy test_inventory_comparison.py "%TEMP_DIR%\" 2>nul

echo [OK] Files copied

echo.
echo [4/5] Creating README for distribution...

(
echo # BackOffice Kho Agent - Distribution Package
echo.
echo Version: 2.0.0
echo Date: %DATE%
echo.
echo ## Quick Start
echo.
echo 1. Run installer:
echo    - Windows: `setup.bat`
echo    - Mac/Linux: `./setup.sh`
echo.
echo 2. Place service-account-key.json in Config/ folder
echo.
echo 3. Configure Claude Desktop:
echo    - Windows: `setup_claude_desktop.bat`
echo    - Mac/Linux: `./setup_claude_desktop.sh`
echo.
echo 4. Restart Claude Desktop
echo.
echo 5. Test: "Tao phieu mua hang cho 100 khach goi dong"
echo.
echo ## Documentation
echo.
echo - **QUICK_INSTALL.md** - 5-minute quick start guide
echo - **SETUP_GUIDE.md** - Complete setup documentation
echo - **README.md** - System overview
echo.
echo ## Support
echo.
echo For issues, check:
echo - SETUP_GUIDE.md Troubleshooting section
echo - Config/README.md for service account setup
echo.
echo Happy coding!
) > "%TEMP_DIR%\README_DIST.md"

echo [OK] README created

echo.
echo [5/5] Creating ZIP package...

REM Use PowerShell to create ZIP (Windows 10+)
powershell -Command "Compress-Archive -Path '%TEMP_DIR%' -DestinationPath '%DIST_DIR%\%DIST_NAME%.zip' -Force"

if errorlevel 1 (
    echo [ERROR] Failed to create ZIP
    echo Try manually: Right-click folder and "Send to > Compressed folder"
    pause
    exit /b 1
)

echo [OK] ZIP package created

REM Cleanup temp directory
rd /s /q "%TEMP_DIR%"

echo.
echo ============================================================================
echo   Distribution Package Created!
echo ============================================================================
echo.
echo Package: %DIST_DIR%\%DIST_NAME%.zip
echo Size:
dir "%DIST_DIR%\%DIST_NAME%.zip" | findstr ".zip"
echo.
echo This package can be distributed to users for easy installation.
echo.
echo Users only need to:
echo   1. Extract ZIP
echo   2. Run setup.bat (or setup.sh)
echo   3. Configure service account
echo   4. Run setup_claude_desktop.bat
echo   5. Restart Claude Desktop
echo.
echo ============================================================================
echo.
pause
