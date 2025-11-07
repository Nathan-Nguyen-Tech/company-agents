# 📁 Project Structure & Implementation Details

## Overview

Company Agents là một multi-agent system được thiết kế để tự động hóa công việc trong công ty. Phase 1 implement Sales Report Agent với đầy đủ chức năng.

## 🗂️ Directory Structure

```
company-agents/
│
├── agents/                                # Core agents
│   ├── __init__.py
│   │
│   └── sales_agent/                      # Sales Agent implementation
│       ├── __init__.py                   # Package init
│       ├── agent.py                      # Core Sales Agent class
│       ├── tools.py                      # Helper functions
│       └── config.yaml                   # Agent configuration
│
├── mcp_servers/                          # MCP Protocol servers
│   └── sales_agent_server.py           # Sales Agent MCP server
│
├── data/                                 # Data files
│   ├── create_sample_data.py           # Sample data generator
│   ├── sales_2024_10.xlsx              # Sample: October 2024
│   └── sales_2024_11.xlsx              # Sample: November 2024
│
├── reports/                              # Generated reports
│   ├── sales_report_10_2024.md         # Report: Oct 2024
│   ├── sales_report_11_2024.md         # Report: Nov 2024
│   ├── top_products_2024_10.png        # Chart: Top products
│   ├── revenue_trend_2024_10.png       # Chart: Revenue trend
│   └── revenue_by_region_2024_10.png   # Chart: By region
│
├── tests/                                # Unit tests
│   ├── __init__.py
│   └── test_sales_agent.py             # Sales Agent tests
│
├── requirements.txt                      # Python dependencies
├── setup.sh                             # Setup script (Unix)
├── setup.bat                            # Setup script (Windows)
├── test_agent.py                        # Manual testing script
│
├── .env.example                         # Environment template
├── .gitignore                           # Git ignore rules
│
├── README.md                            # Main documentation
├── QUICKSTART.md                        # Quick start guide
├── PROJECT_STRUCTURE.md                 # This file
└── claude_desktop_config.example.json  # Claude config template
```

## 🏗️ Architecture

### 1. Sales Agent (`agents/sales_agent/agent.py`)

**Class:** `SalesReportAgent`

**Methods:**
- `__init__(data_dir, output_dir)` - Initialize agent
- `find_sales_data(month, year)` - Locate data file
- `load_data(file_path)` - Load Excel/CSV
- `analyze_data(df, month, year)` - Analyze & calculate metrics
- `create_visualizations(analysis, month, year)` - Generate charts
- `generate_report(analysis, charts, month, year, prev)` - Create Markdown report
- `run(month, year)` - Main orchestration method

**Key Features:**
- 🔍 Auto-detect column names (Vietnamese & English)
- 🧹 Data cleaning & validation
- 📊 Comprehensive metrics calculation
- 📈 3 types of visualizations
- 📝 Markdown report generation
- 📅 Month-over-month comparison

### 2. Helper Tools (`agents/sales_agent/tools.py`)

**Functions:**
- `format_currency(amount, symbol)` - Format VND
- `format_percentage(value)` - Format %
- `calculate_growth_rate(current, previous)` - Growth %
- `detect_column_names(df, mapping)` - Auto-detect columns
- `validate_data(df, required)` - Validate required columns
- `clean_data(df, column_map)` - Clean & prepare data
- `add_calculated_columns(df, column_map)` - Add computed columns
- `generate_insights(analysis, previous)` - Auto-generate insights
- `create_summary_table(metrics)` - Markdown metrics table

**Design:**
- Pure functions (no side effects)
- Comprehensive error handling
- Type hints for all parameters
- Docstrings in Google style

### 3. MCP Server (`mcp_servers/sales_agent_server.py`)

**Class:** `SalesAgentMCPServer`

**Tools exposed:**
1. **create_sales_report** - Generate full report
2. **list_available_reports** - List generated reports
3. **analyze_product** - Analyze specific product
4. **compare_months** - Compare two months

**Implementation:**
- Async/await pattern
- MCP protocol compliance
- Error handling & user-friendly messages
- Vietnamese language support

### 4. Configuration (`agents/sales_agent/config.yaml`)

**Sections:**
- `agent`: Metadata (name, version, description)
- `data`: File patterns, column mappings
- `analysis`: Top products count, metrics to calculate
- `visualization`: Chart settings, styles, DPI
- `report`: Sections, formatting rules

**Benefits:**
- Easy customization without code changes
- Support multiple naming conventions
- Flexible report structure

## 🔄 Data Flow

```
1. User Request (Claude Desktop)
   ↓
2. MCP Server (sales_agent_server.py)
   ↓
3. Sales Agent (agent.py)
   ↓
4. Data Processing:
   - Find data file
   - Load & validate
   - Clean data
   - Calculate metrics
   - Generate charts
   - Create report
   ↓
5. Results:
   - Markdown report
   - PNG charts
   - Summary metrics
   ↓
6. Response to User
```

## 📊 Data Model

### Input Data Schema

```python
{
  'date': datetime,          # Required: Sale date
  'product': str,            # Required: Product name
  'quantity': int/float,     # Required: Quantity sold
  'unit_price': float,       # Required: Unit price
  'customer_id': str,        # Optional: Customer ID
  'region': str              # Optional: Region/area
}
```

### Analysis Output Schema

```python
{
  'month': int,
  'year': int,
  'column_map': dict,
  'data': DataFrame,
  'total_revenue': float,
  'total_orders': int,
  'average_order_value': float,
  'total_quantity': float,
  'unique_customers': int,
  'top_products': [
    {
      'product': str,
      'revenue': float,
      'quantity': float,
      'percentage': float
    }
  ],
  'revenue_by_region': {
    'North': float,
    'South': float,
    'Central': float
  },
  'daily_revenue': Series
}
```

## 🎨 Code Design Principles

### 1. Single Responsibility
Each function/class has ONE clear purpose.

### 2. Configuration-Driven
Minimize hardcoded values, use `config.yaml`.

### 3. Error Handling
```python
try:
    # Main logic
except Exception as e:
    print(f"❌ Error: {str(e)}")
    # Graceful degradation
```

### 4. Type Hints
```python
def function(param: Type) -> ReturnType:
    """Docstring"""
    pass
```

### 5. Logging
Clear, informative print statements with emojis:
- ✅ Success
- ❌ Error
- 📊 Data processing
- 🔍 Searching
- ⚙️ Configuration

### 6. Modularity
Easy to add new agents (HR, Finance) by following the same pattern.

## 🧪 Testing Strategy

### Unit Tests (`tests/test_sales_agent.py`)
- Test individual functions
- Test data processing
- Test calculations
- Test file I/O
- Mock external dependencies

### Integration Test (`test_agent.py`)
- End-to-end workflow
- Real data files
- Full report generation
- Chart creation

### Manual Testing
```bash
python test_agent.py
```

## 📦 Dependencies

### Core
- `pandas` - Data manipulation
- `numpy` - Numerical operations
- `openpyxl` - Excel file handling

### Visualization
- `matplotlib` - Plotting
- `seaborn` - Enhanced styling

### MCP
- `mcp` - Model Context Protocol

### Configuration
- `pyyaml` - YAML parsing
- `python-dotenv` - Environment variables

### Testing
- `pytest` - Test framework
- `pytest-cov` - Coverage reporting

## 🚀 Extension Points

### Adding New Agent

1. **Create agent directory:**
```
agents/
└── new_agent/
    ├── __init__.py
    ├── agent.py
    ├── tools.py
    └── config.yaml
```

2. **Implement agent class:**
```python
class NewAgent:
    def __init__(self, ...):
        pass

    def run(self, ...):
        pass
```

3. **Create MCP server:**
```python
# mcp_servers/new_agent_server.py
class NewAgentMCPServer:
    # Follow SalesAgentMCPServer pattern
    pass
```

4. **Add to Claude config:**
```json
{
  "mcpServers": {
    "new-agent": {
      "command": "python",
      "args": ["path/to/new_agent_server.py"]
    }
  }
}
```

### Adding New Visualization

In `agent.py`:
```python
def create_new_chart(self, analysis: Dict):
    fig, ax = plt.subplots(figsize=(12, 6))
    # Your chart logic
    chart_path = self.output_dir / "new_chart.png"
    plt.savefig(chart_path, dpi=300)
    return chart_path
```

### Adding New Tool to MCP

In `sales_agent_server.py`:
```python
types.Tool(
    name="new_tool",
    description="Tool description",
    inputSchema={...}
)

async def _new_tool(self, args: Dict):
    # Tool implementation
    pass
```

## 🔐 Security Considerations

### Data Privacy
- All processing is LOCAL (no cloud upload)
- Data files stay on user's machine
- Reports generated locally

### Input Validation
- Validate file paths
- Check data schema
- Sanitize user inputs
- Handle malformed data gracefully

### Error Messages
- Don't expose internal paths in production
- Provide helpful but not sensitive information

## ⚡ Performance Optimization

### Data Processing
- Use pandas vectorized operations
- Avoid loops where possible
- Filter data early to reduce size

### Visualization
- Set DPI appropriately (300 for print, 150 for screen)
- Close figures after saving to free memory
- Use `Agg` backend to avoid GUI overhead

### File I/O
- Read only necessary columns
- Use chunking for very large files
- Cache results when appropriate

## 📈 Metrics & KPIs

### Agent Performance
- Execution time per report
- Success rate
- Error types & frequency

### Report Quality
- Completeness (all sections present)
- Accuracy (correct calculations)
- Readability (clear formatting)

## 🎯 Future Enhancements

### Phase 2: HR Agent
- Employee database management
- Recruitment tracking
- Performance reviews
- Attendance analysis

### Phase 3: Finance Agent
- P&L statements
- Budget vs. Actual
- Cash flow forecasting
- Expense categorization

### Phase 4: Advanced Features
- Real-time data connections
- Web dashboard
- Email notifications
- Scheduled reports
- Multi-agent collaboration
- Natural language queries

## 📚 Resources

### Documentation
- MCP Protocol: https://docs.anthropic.com/mcp
- pandas: https://pandas.pydata.org/docs/
- matplotlib: https://matplotlib.org/stable/contents.html

### Learning
- Python Type Hints: PEP 484
- Async/Await: PEP 492
- YAML: https://yaml.org/

---

**Last Updated:** 2024-11-06
**Version:** 1.0.0
**Maintainer:** Development Team
