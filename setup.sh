#!/bin/bash
# ============================================================================
# BackOffice Kho Agent - Automated Linux/Mac Installer
# Version: 2.0.0
# ============================================================================

echo ""
echo "============================================================================"
echo "  BackOffice Kho Agent - Installation"
echo "============================================================================"
echo ""

# Check Python version
echo "[1/7] Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 not found! Please install Python 3.10 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "[OK] Python $PYTHON_VERSION found"

# Check Python version >= 3.10
python3 -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"
if [ $? -ne 0 ]; then
    echo "[ERROR] Python version must be 3.10 or higher!"
    echo "Current version: $PYTHON_VERSION"
    exit 1
fi

echo ""
echo "[2/7] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "[SKIP] Virtual environment already exists"
else
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to create virtual environment"
        exit 1
    fi
    echo "[OK] Virtual environment created"
fi

echo ""
echo "[3/7] Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to activate virtual environment"
    exit 1
fi
echo "[OK] Virtual environment activated"

echo ""
echo "[4/7] Upgrading pip..."
python -m pip install --upgrade pip --quiet
echo "[OK] Pip upgraded"

echo ""
echo "[5/7] Installing dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt --quiet
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies"
    echo "Try running: pip install -r requirements.txt"
    exit 1
fi
echo "[OK] Dependencies installed"

echo ""
echo "[6/7] Verifying installation..."
python -c "from agents.backoffice_kho_agent import BackOfficeKhoAgent; print('[OK] Agent module loaded successfully')"
if [ $? -ne 0 ]; then
    echo "[ERROR] Agent module failed to load"
    echo "Please check your installation"
    exit 1
fi

echo ""
echo "[7/7] Testing Google Sheets connection..."
python -c "import gspread; from google.oauth2.service_account import Credentials; print('[OK] Google Sheets packages installed')"
if [ $? -ne 0 ]; then
    echo "[WARNING] Google Sheets packages not properly installed"
    echo "You may need to configure service account credentials"
fi

echo ""
echo "============================================================================"
echo "  Installation Complete!"
echo "============================================================================"
echo ""
echo "Next steps:"
echo "  1. Place your service-account-key.json in Config/ folder"
echo "  2. Update agents/backoffice_kho_agent/config.yaml with your spreadsheet ID"
echo "  3. Run: ./setup_claude_desktop.sh to configure Claude Desktop"
echo ""
echo "To test the installation:"
echo "  source venv/bin/activate"
echo "  python test_backoffice_kho_manual.py"
echo ""
echo "For detailed setup guide, see: SETUP_GUIDE.md"
echo "============================================================================"
echo ""
