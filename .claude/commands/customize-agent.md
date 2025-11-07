# Customize Agent

Giúp user customize agent đã tạo cho business logic riêng.

## Your Task

1. **Xác định agent và customization cần thiết:**
   - Agent nào (sales, hr, finance, v.v.)
   - Cần customize gì:
     - Metrics mới
     - Charts khác
     - Business logic riêng
     - Column mappings
     - Report sections

2. **Guide customization:**
   - Quick config changes (config.yaml)
   - Code changes (agent.py, tools.py)
   - Advanced changes (ML, API, DB)

3. **Implement changes** theo yêu cầu

4. **Test lại** sau khi customize

## Customization Levels

### Level 1: Config Only (Dễ)

**File: config.yaml**

```yaml
# Thêm metrics
analysis:
  metrics:
    - "total_revenue"      # Existing
    - "profit_margin"      # NEW
    - "customer_lifetime_value"  # NEW

# Thêm charts
visualization:
  charts:
    - type: "scatter"      # NEW
      title: "Price vs Quantity"
      filename: "scatter.png"

# Thêm report sections
report:
  sections:
    - "executive_summary"
    - "predictive_analysis"  # NEW
```

### Level 2: Helper Functions (Trung bình)

**File: tools.py**

```python
def calculate_profit_margin(revenue: float, cost: float) -> float:
    """Calculate profit margin percentage"""
    if revenue == 0:
        return 0
    return ((revenue - cost) / revenue) * 100

def calculate_customer_ltv(
    avg_purchase: float,
    frequency: float,
    lifetime: float
) -> float:
    """Calculate Customer Lifetime Value"""
    return avg_purchase * frequency * lifetime

# Add to existing tools
```

### Level 3: Core Logic (Nâng cao)

**File: agent.py**

#### Customize analyze_data():

```python
def analyze_data(self, df, month, year):
    # ... existing code ...

    # ADD: Custom business logic
    # Example: Cohort analysis
    if 'customer_id' in column_map:
        cohorts = self._analyze_cohorts(df_clean, column_map)
        analysis['cohorts'] = cohorts

    # Example: Seasonality detection
    if 'date' in column_map:
        seasonality = self._detect_seasonality(df_clean, column_map)
        analysis['seasonality'] = seasonality

    return analysis

def _analyze_cohorts(self, df, column_map):
    """Custom cohort analysis"""
    # Your logic here
    pass

def _detect_seasonality(self, df, column_map):
    """Detect seasonal patterns"""
    # Your logic here
    pass
```

#### Customize create_visualizations():

```python
def create_visualizations(self, analysis, month, year):
    # ... existing charts ...

    # ADD: Custom chart
    if 'cohorts' in analysis:
        # Cohort heatmap
        fig, ax = plt.subplots(figsize=(12, 8))
        sns.heatmap(analysis['cohorts'], annot=True, fmt='.0f', ax=ax)
        ax.set_title('Cohort Analysis')
        plt.savefig(self.output_dir / f"cohort_heatmap_{year}_{month:02d}.png")
        plt.close()
```

### Level 4: Advanced (Expert)

#### Add Database Connection:

```python
import psycopg2
import pandas as pd

def find_data(self, month, year):
    """Override to fetch from database instead of file"""
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="company_db",
            user="user",
            password="password"
        )

        query = f"""
            SELECT * FROM sales
            WHERE EXTRACT(MONTH FROM date) = {month}
            AND EXTRACT(YEAR FROM date) = {year}
        """

        df = pd.read_sql(query, conn)
        conn.close()

        return df

    except Exception as e:
        print(f"[ERROR] Database error: {e}")
        return None
```

#### Add API Integration:

```python
import requests

def fetch_from_api(self, month, year):
    """Fetch data from REST API"""
    try:
        response = requests.get(
            f"https://api.company.com/sales",
            params={'month': month, 'year': year},
            headers={'Authorization': f'Bearer {API_KEY}'}
        )

        data = response.json()
        df = pd.DataFrame(data['records'])

        return df

    except Exception as e:
        print(f"[ERROR] API error: {e}")
        return None
```

#### Add Machine Learning:

```python
from sklearn.linear_model import LinearRegression
import numpy as np

def analyze_data(self, df, month, year):
    # ... existing analysis ...

    # ADD: Forecasting
    if 'date' in column_map and 'revenue' in df.columns:
        forecast = self._forecast_next_month(df)
        analysis['forecast'] = forecast

    return analysis

def _forecast_next_month(self, df):
    """Predict next month revenue using ML"""
    # Prepare data
    df['day_num'] = (df['date'] - df['date'].min()).dt.days
    X = df[['day_num']].values
    y = df['revenue'].values

    # Train model
    model = LinearRegression()
    model.fit(X, y)

    # Predict next 30 days
    future_days = np.array([[X[-1][0] + i] for i in range(1, 31)])
    forecast = model.predict(future_days)

    return {
        'predicted_revenue': forecast.sum(),
        'daily_forecast': forecast.tolist()
    }
```

## Common Customizations

### 1. Add New Metric

**What:** Thêm metric mới vào analysis

**Where:** `agent.py` - `analyze_data()` method

**How:**
```python
# In analyze_data()
analysis['new_metric'] = df_clean['column'].some_calculation()
```

### 2. Change Chart Style

**What:** Đổi màu sắc, font, style của charts

**Where:** `config.yaml` hoặc `agent.py` - `create_visualizations()`

**How:**
```python
# In create_visualizations()
plt.style.use('ggplot')  # Change style
sns.set_palette("husl")  # Change colors
plt.rcParams['font.size'] = 14  # Change font size
```

### 3. Add Custom Report Section

**What:** Thêm section mới vào report

**Where:** `agent.py` - `generate_report()` method

**How:**
```python
# In generate_report()
report_lines.append("## Custom Section\n")
report_lines.append("Your custom content here\n")
```

### 4. Filter Data

**What:** Chỉ analyze một phần data (VD: region, product category)

**Where:** `agent.py` - `analyze_data()` method

**How:**
```python
# In analyze_data()
# Filter by region
df_filtered = df_clean[df_clean['region'] == 'North']

# Filter by product category
df_filtered = df_clean[df_clean['category'].isin(['Electronics', 'Computers'])]
```

## Example Session

```
User: /customize-agent

You: Agent nào cần customize?
User: HR Agent

You: Bạn muốn customize gì?
1. Config (metrics, charts, sections)
2. Business logic (calculations, analysis)
3. Advanced (DB, API, ML)

User: Tôi muốn thêm metric "turnover_rate" và chart "salary_distribution"

You: Tôi sẽ giúp bạn:

1. Thêm metric vào config.yaml:
[show code]

2. Implement calculation trong agent.py:
[show code]

3. Tạo chart trong create_visualizations():
[show code]

Done! Test lại với: python examples/quick_test.py
```

## Best Practices

1. **Backup trước khi customize:**
   ```bash
   cp agents/<name>_agent/agent.py agents/<name>_agent/agent.py.backup
   ```

2. **Test sau mỗi change:**
   ```bash
   python examples/quick_test.py
   # hoặc: pytest tests/unit/test_<name>_agent.py
   ```

3. **Incremental changes:**
   - Thêm từng feature một
   - Test xong mới thêm tiếp
   - Không thay đổi quá nhiều cùng lúc

4. **Keep it simple:**
   - Ưu tiên config changes trước
   - Chỉ code khi cần thiết
   - Document changes

## Troubleshooting

**Lỗi sau khi customize:**
1. Check syntax errors
2. Verify imports
3. Test với sample data nhỏ
4. Review error messages
5. Revert to backup if needed

---

Hỏi user agent nào và cần customize gì!
