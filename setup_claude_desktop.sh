#!/bin/bash
# ============================================================================
# Claude Desktop Configuration Script for Linux/Mac
# Automatically adds BackOffice Kho Agent to Claude Desktop
# ============================================================================

echo ""
echo "============================================================================"
echo "  Claude Desktop Configuration"
echo "============================================================================"
echo ""

# Get current directory (project root)
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
echo "[INFO] Project root: $PROJECT_ROOT"

# Detect Python path in venv
PYTHON_PATH="$PROJECT_ROOT/venv/bin/python"
if [ ! -f "$PYTHON_PATH" ]; then
    echo "[ERROR] Python not found in venv!"
    echo "Please run setup.sh first"
    exit 1
fi
echo "[OK] Python found: $PYTHON_PATH"

# MCP server path
MCP_SERVER="$PROJECT_ROOT/mcp_servers/backoffice_kho_agent_server.py"
if [ ! -f "$MCP_SERVER" ]; then
    echo "[ERROR] MCP server not found!"
    echo "Expected: $MCP_SERVER"
    exit 1
fi
echo "[OK] MCP server found: $MCP_SERVER"

# Detect OS and set Claude config path
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    CLAUDE_CONFIG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    CLAUDE_CONFIG="$HOME/.config/Claude/claude_desktop_config.json"
else
    echo "[ERROR] Unsupported OS: $OSTYPE"
    exit 1
fi

echo "[INFO] Claude config: $CLAUDE_CONFIG"

# Check if config directory exists
CLAUDE_DIR=$(dirname "$CLAUDE_CONFIG")
if [ ! -d "$CLAUDE_DIR" ]; then
    echo "[ERROR] Claude Desktop not installed or never run before"
    echo "Please install and run Claude Desktop at least once"
    exit 1
fi

# Backup existing config
if [ -f "$CLAUDE_CONFIG" ]; then
    echo "[INFO] Backing up existing config..."
    cp "$CLAUDE_CONFIG" "$CLAUDE_CONFIG.backup"
    echo "[OK] Backup created: $CLAUDE_CONFIG.backup"
fi

# Check if file has existing mcpServers
if [ -f "$CLAUDE_CONFIG" ] && grep -q "mcpServers" "$CLAUDE_CONFIG"; then
    echo "[INFO] Existing mcpServers found - manual merge required"
    echo ""
    echo "Please add the following to your claude_desktop_config.json:"
    echo ""
    cat <<EOF
{
  "mcpServers": {
    "backoffice-kho": {
      "command": "$PYTHON_PATH",
      "args": ["$MCP_SERVER"],
      "env": {
        "PYTHONPATH": "$PROJECT_ROOT",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
EOF
    echo ""
    echo "Opening config file for manual editing..."
    sleep 2

    # Open with default editor
    if command -v code &> /dev/null; then
        code "$CLAUDE_CONFIG"
    elif command -v nano &> /dev/null; then
        nano "$CLAUDE_CONFIG"
    elif command -v vi &> /dev/null; then
        vi "$CLAUDE_CONFIG"
    else
        echo "[WARNING] No text editor found. Please edit manually:"
        echo "  $CLAUDE_CONFIG"
    fi
else
    # Create new config
    echo "[INFO] Creating new Claude Desktop config..."
    cat > "$CLAUDE_CONFIG" <<EOF
{
  "mcpServers": {
    "backoffice-kho": {
      "command": "$PYTHON_PATH",
      "args": [
        "$MCP_SERVER"
      ],
      "env": {
        "PYTHONPATH": "$PROJECT_ROOT",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
EOF
    echo "[OK] Claude Desktop config created"
fi

echo ""
echo "============================================================================"
echo "  Configuration Complete!"
echo "============================================================================"
echo ""
echo "IMPORTANT: You must restart Claude Desktop for changes to take effect!"
echo ""
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Steps to restart (macOS):"
    echo "  1. Press Cmd+Q to quit Claude Desktop"
    echo "  2. Re-open Claude Desktop from Applications"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "Steps to restart (Linux):"
    echo "  1. Close Claude Desktop"
    echo "  2. Re-open from your application launcher"
fi
echo ""
echo "After restart, test with:"
echo '  "Tao phieu mua hang cho 100 khach goi dong"'
echo ""
echo "Config file location:"
echo "  $CLAUDE_CONFIG"
echo ""
echo "============================================================================"
echo ""
