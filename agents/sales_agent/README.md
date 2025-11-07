# Sales Agent

AI agent for automated sales report generation and analysis.

## Overview

The Sales Agent analyzes monthly sales data from Excel/CSV files and generates comprehensive reports with visualizations, insights, and recommendations.

## Features

### Data Analysis
- Automatic column detection (Vietnamese & English)
- Data cleaning and validation
- Missing value handling
- Revenue and order calculations

### Metrics
- Total revenue
- Number of orders
- Average order value
- Top 5 products by revenue
- Regional breakdown
- Daily revenue trends
- Month-over-month growth

### Visualizations
- Bar chart: Top products
- Line chart: Daily revenue trend
- Pie chart: Revenue by region

### Reports
- Markdown format with embedded charts
- Executive summary
- Detailed metrics tables
- Product analysis
- Regional insights
- Growth trends
- Actionable recommendations

## Files

```
agents/sales_agent/
├── README.md           # This file
├── __init__.py         # Package initialization
├── config.yaml         # Agent configuration
├── tools.py            # Helper functions (9 utilities)
└── agent.py            # Main agent class (7 methods)
```

## Configuration

Edit [config.yaml](config.yaml) to customize:

### Agent Metadata
```yaml
agent:
  name: "Sales Report Agent"
  version: "1.0.0"
  description: "Analyzes sales data and generates reports"
```

### Data Settings
```yaml
data:
  file_patterns:
    - "sales_{year}_{month:02d}.xlsx"
    - "sales_{year}_{month:02d}.csv"

  column_mapping:
    date: ["date", "ngày", "ngay"]
    product: ["product", "sản phẩm", "san_pham"]
    # ... more mappings
```

### Analysis Settings
```yaml
analysis:
  metrics:
    - "total_revenue"
    - "total_orders"
    - "average_order_value"
    - "top_products"
    - "revenue_by_region"
    - "daily_trends"
```

### Visualization Settings
```yaml
visualization:
  charts:
    - type: "bar"
      title: "Top 5 Products"
      filename: "top_products_{year}_{month:02d}.png"

    - type: "line"
      title: "Daily Revenue Trend"
      filename: "daily_trend_{year}_{month:02d}.png"

    - type: "pie"
      title: "Revenue by Region"
      filename: "revenue_by_region_{year}_{month:02d}.png"

  style:
    figure_size: [10, 6]
    dpi: 300
    color_palette: "Set2"
```

## Usage

### Via Claude Desktop (Recommended)

After configuring MCP server (see [MCP Integration Guide](../../docs/guides/mcp-integration.md)):

```
Tạo báo cáo bán hàng tháng 10 năm 2024
```

### Via Python Script

```python
from agents.sales_agent import SalesReportAgent

# Initialize agent
agent = SalesReportAgent(
    data_dir="./data/sales",
    output_dir="./reports"
)

# Generate report
result = agent.run(month=10, year=2024)

if result.get('success'):
    print(f"Report: {result['report_path']}")
    print(f"Charts: {result['chart_paths']}")
```

### Via Quick Test

```bash
python examples/quick_test.py
```

## Data Requirements

### File Location
Place sales data in: `data/sales/`

### File Naming
- `sales_YYYY_MM.xlsx` (Excel)
- `sales_YYYY_MM.csv` (CSV)

**Examples:**
- `sales_2024_10.xlsx`
- `sales_2024_11.csv`

### Required Columns

| Column | Type | Description | Alternatives |
|--------|------|-------------|--------------|
| date | date | Transaction date (YYYY-MM-DD) | ngày, ngay |
| product | string | Product name | sản phẩm, san_pham |
| quantity | int | Quantity sold | số lượng, so_luong |
| unit_price | float | Price per unit | đơn giá, don_gia |

### Optional Columns

| Column | Type | Description | Alternatives |
|--------|------|-------------|--------------|
| customer_id | string | Customer ID | khách hàng, khach_hang |
| region | string | Sales region | vùng, vung, khu vực, khu_vuc |

### Sample Data

See [data/sales/sales_2024_10.xlsx](../../data/sales/sales_2024_10.xlsx) for example format.

Generate new sample data:
```bash
cd data/sales
python create_sample_data.py
```

## Architecture

### Class: SalesReportAgent

Main class with 7 core methods:

#### 1. `__init__(data_dir, output_dir)`
Initialize agent with data and output directories.

```python
agent = SalesReportAgent(
    data_dir="./data/sales",
    output_dir="./reports"
)
```

#### 2. `find_sales_data(month, year)`
Find sales data file for specific month/year.

```python
file_path = agent.find_sales_data(month=10, year=2024)
# Returns: Path('./data/sales/sales_2024_10.xlsx')
```

#### 3. `load_data(file_path)`
Load and parse Excel/CSV file.

```python
df = agent.load_data(file_path)
# Returns: pandas DataFrame
```

#### 4. `analyze_data(df, month, year)`
Perform analysis and calculate metrics.

```python
analysis = agent.analyze_data(df, month=10, year=2024)
# Returns: Dict with metrics, top products, regional data, etc.
```

#### 5. `create_visualizations(analysis, month, year)`
Generate charts from analysis results.

```python
chart_paths = agent.create_visualizations(analysis, month=10, year=2024)
# Returns: List of chart file paths
```

#### 6. `generate_report(analysis, charts, month, year, previous_analysis=None)`
Create Markdown report.

```python
report_path = agent.generate_report(
    analysis=analysis,
    chart_paths=charts,
    month=10,
    year=2024,
    previous_analysis=prev_month_analysis
)
# Returns: Path to report file
```

#### 7. `run(month, year)`
Main orchestration method (calls all others).

```python
result = agent.run(month=10, year=2024)
# Returns: Dict with success, report_path, chart_paths
```

### Helper Functions (tools.py)

9 utility functions used by the agent:

1. **`format_currency(amount)`** - Format numbers as VND currency
2. **`format_percentage(value)`** - Format as percentage with decimals
3. **`calculate_growth_rate(current, previous)`** - Calculate growth percentage
4. **`detect_column_names(df, standard_name, alternatives)`** - Find column by aliases
5. **`validate_data(df, required_columns)`** - Check for required columns
6. **`clean_data(df, column_map)`** - Remove invalid rows
7. **`add_calculated_columns(df, column_map)`** - Add revenue, date columns
8. **`generate_insights(analysis, previous_analysis)`** - Create insights text
9. **`create_summary_table(analysis)`** - Format metrics as table

## Output

### Report File

Saved to: `reports/sales_report_MM_YYYY.md`

**Contains:**
1. Executive Summary
2. Key Metrics Table
3. Top Products (with chart)
4. Regional Analysis (with chart)
5. Daily Trends (with chart)
6. Growth Analysis
7. Insights & Recommendations

### Chart Files

Saved to: `reports/`

**Files:**
- `top_products_YYYY_MM.png` - Bar chart
- `daily_trend_YYYY_MM.png` - Line chart
- `revenue_by_region_YYYY_MM.png` - Pie chart

**Format:**
- PNG format
- 300 DPI
- 10x6 inch size
- Optimized for embedding in reports

## Customization

### Add New Metrics

Edit `config.yaml`:
```yaml
analysis:
  metrics:
    - "total_revenue"
    - "profit_margin"  # NEW
```

Then implement in `agent.py`:
```python
def analyze_data(self, df, month, year):
    # ... existing code ...

    # Add new metric
    analysis['profit_margin'] = (
        (analysis['total_revenue'] - total_cost) /
        analysis['total_revenue'] * 100
    )
```

### Add New Chart

Edit `config.yaml`:
```yaml
visualization:
  charts:
    - type: "scatter"
      title: "Price vs Quantity"
      filename: "price_vs_qty_{year}_{month:02d}.png"
```

Implement in `agent.py`:
```python
def create_visualizations(self, analysis, month, year):
    # ... existing charts ...

    # Add scatter plot
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(df['unit_price'], df['quantity'])
    ax.set_xlabel('Price')
    ax.set_ylabel('Quantity')
    ax.set_title('Price vs Quantity')
    plt.savefig(self.output_dir / f"price_vs_qty_{year}_{month:02d}.png")
    plt.close()
```

### Add Custom Business Logic

Edit `agent.py` to add domain-specific calculations:

```python
def analyze_data(self, df, month, year):
    # ... existing analysis ...

    # Custom: Calculate customer retention
    if 'customer_id' in df.columns:
        analysis['new_customers'] = self._count_new_customers(df)
        analysis['returning_customers'] = self._count_returning(df)
        analysis['retention_rate'] = (
            analysis['returning_customers'] /
            (analysis['new_customers'] + analysis['returning_customers'])
        )

    return analysis

def _count_new_customers(self, df):
    # Your implementation
    pass
```

## MCP Tools

The Sales Agent exposes 4 tools via MCP server:

### 1. create_sales_report
Generate sales report for specific month/year.

**Arguments:**
- `month` (int, required): Month (1-12)
- `year` (int, required): Year (e.g., 2024)

**Example:**
```
Tạo báo cáo bán hàng tháng 10 năm 2024
```

### 2. list_available_reports
List all generated reports.

**Arguments:** None

**Example:**
```
Cho tôi xem các báo cáo đã tạo
```

### 3. analyze_product
Analyze specific product performance.

**Arguments:**
- `product_name` (string, required): Product name
- `month` (int, required): Month
- `year` (int, required): Year

**Example:**
```
Phân tích sản phẩm Laptop tháng 10/2024
```

### 4. compare_months
Compare two months' performance.

**Arguments:**
- `month1` (int, required): First month
- `year1` (int, required): First year
- `month2` (int, required): Second month
- `year2` (int, required): Second year

**Example:**
```
So sánh doanh thu tháng 10 và 11 năm 2024
```

## Testing

### Unit Tests

```bash
# Run all tests
pytest tests/unit/test_sales_agent.py

# Run specific test
pytest tests/unit/test_sales_agent.py::test_format_currency

# With coverage
pytest --cov=agents.sales_agent tests/unit/test_sales_agent.py
```

### Integration Test

```bash
# Quick test with sample data
python examples/quick_test.py

# Expected output:
# [START] Testing Sales Agent
# [OK] Agent initialized
# [OK] Found data file: sales_2024_11.xlsx
# [OK] Loaded file: 288 rows
# [OK] Analysis complete: 6 metrics
# [OK] Created chart: top_products_2024_11.png
# [OK] Created chart: daily_trend_2024_11.png
# [OK] Created chart: revenue_by_region_2024_11.png
# [OK] Report generated: sales_report_11_2024.md
# [SUCCESS] Report Generation Complete!
```

## Troubleshooting

### "No data file found"

**Cause:** Missing data file for requested month/year

**Fix:**
```bash
cd data/sales
python create_sample_data.py
```

### "Missing required columns: ['date', 'product']"

**Cause:** Data file missing required columns

**Fix:**
1. Check column names in Excel/CSV
2. Verify spelling matches config.yaml alternatives
3. Add alternative names to config.yaml

### "Column detection failed"

**Cause:** Column names don't match any alternatives

**Fix:** Add Vietnamese/custom names to config.yaml:
```yaml
column_mapping:
  date: ["date", "ngày", "ngay", "your_custom_name"]
```

### Charts not generating

**Cause:** Missing matplotlib or permissions issue

**Fix:**
```bash
# Reinstall matplotlib
pip install matplotlib seaborn

# Check output directory is writable
ls -la reports/
```

## Performance

### Benchmarks

Tested with sample data (307 rows):
- Data loading: ~0.2s
- Analysis: ~0.5s
- Visualizations: ~1.5s
- Report generation: ~0.3s
- **Total: ~2.5s**

### Optimization Tips

For large datasets (10,000+ rows):
1. Use CSV instead of Excel for faster loading
2. Filter data before analysis
3. Reduce chart complexity
4. Consider database integration

## Dependencies

Required packages (from `requirements.txt`):
- `pandas>=2.0.0` - Data manipulation
- `openpyxl>=3.1.0` - Excel reading
- `pyyaml>=6.0` - Config parsing
- `matplotlib>=3.7.0` - Plotting
- `seaborn>=0.12.0` - Advanced visualizations
- `mcp>=0.1.0` - MCP server

## Version History

**v1.0.0** (2024-11-07)
- Initial release
- 7 core methods
- 9 helper functions
- 3 visualization types
- 4 MCP tools
- Full documentation

## Contributing

To enhance the Sales Agent:

1. Follow existing code patterns
2. Add tests for new features
3. Update config.yaml if needed
4. Document changes in this README
5. Test with sample data before committing

## Related Documentation

- [Main README](../../README.md) - Project overview
- [Quick Start](../../QUICKSTART.md) - Setup guide
- [MCP Integration](../../docs/guides/mcp-integration.md) - Claude Desktop setup
- [Project Structure](../../docs/reference/project-structure.md) - Architecture details
- [Agent Creation Guide](../../docs/guides/agent-creation.md) - Create similar agents

---

**Sales Agent - Automated reporting made simple!**
