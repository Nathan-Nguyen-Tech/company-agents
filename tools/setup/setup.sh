#!/bin/bash

# Company Agents Setup Script
# Tự động cài đặt và cấu hình môi trường

echo "🚀 Company Agents Setup Script"
echo "================================"
echo ""

# Navigate to project root (2 levels up from tools/setup/)
cd ../..

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python --version 2>&1 | awk '{print $2}')
required_version="3.10"

if ! python -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"; then
    echo "❌ Python 3.10+ is required. Current version: $python_version"
    exit 1
fi

echo "✅ Python version: $python_version"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python -m venv venv
    echo "✅ Virtual environment created"
else
    echo "ℹ️  Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    # Windows
    source venv/Scripts/activate
else
    # Linux/Mac
    source venv/bin/activate
fi
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
python -m pip install --upgrade pip --quiet
echo "✅ pip upgraded"
echo ""

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt --quiet
echo "✅ Dependencies installed"
echo ""

# Create .env file if not exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo "✅ .env file created (you may need to edit it)"
else
    echo "ℹ️  .env file already exists"
fi
echo ""

# Create sample data
echo "📊 Generating sample data..."
cd data/sales
python create_sample_data.py
cd ../..
echo ""

# Test agent
echo "🧪 Testing Sales Agent..."
python -c "
from agents.sales_agent import SalesReportAgent
agent = SalesReportAgent()
print('✅ Sales Agent loaded successfully')
"
echo ""

# Summary
echo "================================"
echo "✅ Setup Complete!"
echo ""
echo "📁 Project structure:"
echo "   - data/         : Sample sales data files"
echo "   - reports/      : Generated reports will be saved here"
echo "   - agents/       : Agent implementations"
echo "   - mcp_servers/  : MCP servers for Claude Desktop"
echo ""
echo "🎯 Next steps:"
echo "   1. Review and edit .env file if needed"
echo "   2. Test the agent: python examples/quick_test.py"
echo "   3. Configure Claude Desktop (see README.md)"
echo "   4. Start using: 'Tạo báo cáo bán hàng tháng 10'"
echo ""
echo "📖 For more information, see README.md"
echo ""
