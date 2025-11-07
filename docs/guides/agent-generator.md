# 🤖 Agent Generator - Tự Động Tạo Agent Mới

Công cụ tự động tạo agent mới với cấu trúc nhất quán, chỉ cần trả lời một vài câu hỏi.

## 🚀 Quick Start

### Chạy Agent Generator:

```bash
cd company-agents
venv\Scripts\activate
python agent_generator.py
```

### Trả lời các câu hỏi:

Chương trình sẽ hỏi:

1. **Tên Agent** (VD: HR, Finance, Marketing, Inventory)
2. **Mô tả** (1 câu ngắn về chức năng)
3. **Tên file dữ liệu** (VD: employees, transactions)
4. **Các cột dữ liệu** (VD: id, name, department, salary)
5. **Metrics cần tính** (VD: total_employees, average_salary)
6. **Số lượng biểu đồ** (1-3)
7. **MCP tools bổ sung** (nếu có)

### Kết quả:

Agent Generator sẽ tự động tạo:

```
✅ agents/<agent_name>_agent/
   ├── config.yaml       # Cấu hình đầy đủ
   ├── tools.py          # Helper functions
   ├── agent.py          # Core logic
   └── __init__.py

✅ mcp_servers/<agent_name>_agent_server.py  # MCP Server

✅ data/<agent_name>/
   └── create_sample_data.py  # Sample data generator

✅ test_<agent_name>_agent.py  # Test script
```

---

## 📖 Ví Dụ: Tạo HR Agent

### Input:

```
1. Tên Agent: HR
2. Mô tả: Phân tích dữ liệu nhân sự và tạo báo cáo tự động
3. Tên file: employees
4. Cột: employee_id, name, department, position, salary, hire_date
5. Metrics: total_employees, average_salary, department_distribution, new_hires
6. Biểu đồ: 2
   - Biểu đồ 1: bar, "Nhân Sự Theo Phòng Ban"
   - Biểu đồ 2: pie, "Phân Bố Vị Trí"
7. Extra tools: (để trống)
```

### Output:

```
[1/7] Creating directory structure...
   Created: agents/hr_agent
   Created: data/hr

[2/7] Generating config.yaml...
   Created: config.yaml

[3/7] Generating tools.py...
   Created: tools.py

[4/7] Generating agent.py...
   Created: agent.py

[5/7] Generating __init__.py...
   Created: __init__.py

[6/7] Generating MCP server...
   Created: hr_agent_server.py

[7/7] Generating sample data script...
   Created: create_sample_data.py

[BONUS] Created test script: test_hr_agent.py
```

---

## 🎯 Sau Khi Tạo Agent

### 1. Generate Sample Data

```bash
cd data/hr
python create_sample_data.py
```

### 2. Test Agent Locally

```bash
python test_hr_agent.py
```

Nếu test pass → Agent hoạt động tốt!

### 3. Customize (Nếu Cần)

File được tạo là **template cơ bản**. Bạn có thể customize:

#### `agent.py` - Method `analyze_data()`:
```python
def analyze_data(self, df, month, year):
    # Thêm logic phân tích cụ thể cho domain của bạn
    # VD: Tính tenure, phân tích churn rate, v.v.
    pass
```

#### `agent.py` - Method `create_visualizations()`:
```python
def create_visualizations(self, analysis, month, year):
    # Customize charts theo nhu cầu
    # Thêm nhiều chart types, styles, v.v.
    pass
```

#### `tools.py`:
```python
# Thêm helper functions đặc thù cho domain
def calculate_custom_metric(df):
    pass
```

### 4. Add to Claude Desktop

Thêm vào `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "hr-agent": {
      "command": "D:\\path\\to\\venv\\Scripts\\python.exe",
      "args": ["D:\\path\\to\\mcp_servers\\hr_agent_server.py"],
      "env": {
        "PYTHONPATH": "D:\\path\\to\\company-agents",
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

### 5. Restart Claude Desktop & Test

Chat:
```
Tạo báo cáo HR tháng 11 năm 2024
```

---

## 📊 Các Agent Có Thể Tạo

### 1. HR Agent
- **Data**: Employee records
- **Metrics**: Headcount, turnover, salary analysis
- **Charts**: Org chart, department distribution

### 2. Finance Agent
- **Data**: Transactions, invoices, expenses
- **Metrics**: Revenue, profit, cash flow
- **Charts**: P&L, budget vs actual, expense breakdown

### 3. Marketing Agent
- **Data**: Campaigns, conversions, engagement
- **Metrics**: ROI, conversion rate, CAC
- **Charts**: Campaign performance, channel attribution

### 4. Inventory Agent
- **Data**: Stock levels, orders, suppliers
- **Metrics**: Stock value, turnover rate, reorder points
- **Charts**: Stock by category, low stock alerts

### 5. Customer Service Agent
- **Data**: Tickets, response time, satisfaction
- **Metrics**: Resolution rate, avg response time, CSAT
- **Charts**: Ticket volume, category breakdown

### 6. Production Agent
- **Data**: Output, defects, downtime
- **Metrics**: Yield rate, OEE, quality metrics
- **Charts**: Daily production, defect trends

---

## 🔧 Customization Guide

### Level 1: Basic (Không cần code)
- Chỉnh sửa `config.yaml`
- Thay đổi metrics, chart titles, sections

### Level 2: Intermediate (Code nhẹ)
- Customize `tools.py` - thêm helper functions
- Adjust `generate_insights()` logic
- Modify chart colors/styles

### Level 3: Advanced (Full custom)
- Rewrite `analyze_data()` - complex analysis
- Add machine learning models
- Create advanced visualizations
- Add database connections

---

## 🎨 Code Structure

### Generated Agent Class:

```python
class CustomAgent:
    def __init__(data_dir, output_dir)
        # Load config, setup directories

    def find_data(month, year)
        # Auto-detect data files

    def load_data(file_path)
        # Load Excel/CSV

    def analyze_data(df, month, year)
        # ⚠️ CUSTOMIZE HERE
        # Your business logic

    def create_visualizations(analysis, ...)
        # ⚠️ CUSTOMIZE HERE
        # Your charts

    def generate_report(analysis, charts, ...)
        # Generate Markdown report

    def run(month, year)
        # Main orchestration
```

### Generated MCP Server:

```python
class CustomAgentMCPServer:
    def __init__()
        # Initialize agent

    def _register_handlers()
        # Register MCP tools

    async def _create_report(args)
        # Tool: Create report

    async def _list_reports()
        # Tool: List reports

    async def run()
        # Start MCP server
```

---

## 💡 Best Practices

### 1. Naming Convention
- **Agent name**: Singular, capitalized (HR, Finance)
- **Data prefix**: Lowercase, plural (employees, transactions)

### 2. Column Names
- Use descriptive names
- Include common variations (English + Vietnamese)

### 3. Metrics
- Start with "total_", "average_", "count_"
- Be specific (total_employees, not total)

### 4. Charts
- Max 3 charts for clarity
- Choose appropriate types (bar for comparison, line for trends, pie for distribution)

### 5. Testing
- Always test with sample data first
- Verify all charts render correctly
- Check report formatting

---

## 🐛 Troubleshooting

### Error: "Module not found"
**Solution**: Ensure PYTHONPATH is set correctly in MCP config

### Error: "No data file found"
**Solution**: Run `create_sample_data.py` to generate test data

### Charts not showing in report
**Solution**: Check chart file paths are relative (just filename, not full path)

### MCP server won't start
**Solution**: Test agent locally first with `test_xxx_agent.py`

---

## 🚀 Advanced: Extending Generated Agent

### Add Database Connection

```python
# In agent.py, modify find_data():
def find_data(self, month, year):
    # Instead of file, query database
    import psycopg2
    conn = psycopg2.connect(...)
    df = pd.read_sql(f"SELECT * FROM data WHERE month={month}", conn)
    return df
```

### Add API Integration

```python
# In agent.py:
def fetch_from_api(self, month, year):
    import requests
    response = requests.get(f"https://api.example.com/data?month={month}")
    df = pd.DataFrame(response.json())
    return df
```

### Add ML Predictions

```python
# In analyze_data():
from sklearn.linear_model import LinearRegression

def analyze_data(self, df, month, year):
    # ... existing analysis ...

    # Forecast next month
    model = LinearRegression()
    X = df[['day']].values
    y = df['revenue'].values
    model.fit(X, y)
    forecast = model.predict([[32], [33], [34]])  # Next 3 days

    analysis['forecast'] = forecast
    return analysis
```

---

## 📚 Examples

See existing agents for reference:
- **Sales Agent**: `agents/sales_agent/`
- Full implementation with all best practices

---

## 🤝 Contributing

Generated agents are starting points. Feel free to:
- Enhance the templates
- Add more chart types
- Improve error handling
- Add more MCP tools

---

## ✅ Checklist

Sau khi generate agent:

- [ ] Sample data đã tạo
- [ ] Test local đã pass
- [ ] Charts hiển thị đúng
- [ ] Report format đẹp
- [ ] Customized logic (nếu cần)
- [ ] Added to Claude config
- [ ] Tested via Claude chat
- [ ] Documentation cập nhật

---

**Happy Agent Building! 🎉**

Bất kỳ câu hỏi nào, tham khảo Sales Agent hoặc hỏi trong documentation.
