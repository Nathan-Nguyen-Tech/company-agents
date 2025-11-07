# 🚀 Quick Guide: Tạo Agent Mới

Hướng dẫn nhanh để tạo agent mới (HR, Finance, v.v.) theo mẫu Sales Agent đã có.

---

## 📋 Tổng Quan Quy Trình

```
1. Tạo cấu trúc thư mục
2. Viết config.yaml
3. Implement helper tools
4. Implement core agent
5. Tạo MCP server
6. Test agent
7. Cấu hình Claude Desktop
```

---

## 🎯 Ví dụ: Tạo HR Agent

### Bước 1: Tạo Cấu Trúc Thư Mục

```bash
cd company-agents

# Tạo thư mục cho HR Agent
mkdir agents\hr_agent

# Tạo các file cần thiết
type nul > agents\hr_agent\__init__.py
type nul > agents\hr_agent\config.yaml
type nul > agents\hr_agent\tools.py
type nul > agents\hr_agent\agent.py

# Tạo MCP server
type nul > mcp_servers\hr_agent_server.py

# Tạo thư mục data cho HR
mkdir data\hr
```

**Cấu trúc sau khi tạo:**
```
company-agents/
├── agents/
│   ├── sales_agent/     ✅ Đã có
│   └── hr_agent/        🆕 Mới tạo
│       ├── __init__.py
│       ├── config.yaml
│       ├── tools.py
│       └── agent.py
├── mcp_servers/
│   ├── sales_agent_server.py  ✅
│   └── hr_agent_server.py     🆕
└── data/
    ├── sales_2024_10.xlsx     ✅
    └── hr/                    🆕
```

---

### Bước 2: Viết config.yaml

**File: `agents/hr_agent/config.yaml`**

```yaml
# HR Agent Configuration

agent:
  name: "HR Agent"
  version: "1.0.0"
  description: "Automated HR data analysis and reporting"

data:
  # Supported file patterns
  file_patterns:
    - "employees_{year}_{month:02d}.xlsx"
    - "employees_{year}_{month:02d}.csv"
    - "hr_data_{year}_{month:02d}.xlsx"

  # Column mapping (auto-detect)
  column_mapping:
    employee_id: ["employee_id", "emp_id", "id", "ma_nv", "mã nhân viên"]
    name: ["name", "full_name", "ten", "tên", "ho_ten", "họ tên"]
    department: ["department", "dept", "phong_ban", "phòng ban", "bo_phan", "bộ phận"]
    position: ["position", "title", "chuc_vu", "chức vụ", "vi_tri", "vị trí"]
    salary: ["salary", "luong", "lương", "basic_salary"]
    hire_date: ["hire_date", "ngay_vao", "ngày vào", "join_date", "start_date"]
    status: ["status", "tinh_trang", "tình trạng", "trang_thai", "trạng thái"]

analysis:
  # Departments to track
  departments:
    - "IT"
    - "Sales"
    - "Marketing"
    - "HR"
    - "Finance"

  # Metrics to calculate
  metrics:
    - "total_employees"
    - "new_hires"
    - "total_payroll"
    - "average_salary"
    - "department_distribution"

visualization:
  style: "seaborn-v0_8-darkgrid"
  figure_size: [12, 6]
  dpi: 300
  color_palette: "Set2"

  charts:
    - type: "bar"
      title: "Nhân Sự Theo Phòng Ban"
      filename: "employees_by_department.png"

    - type: "pie"
      title: "Phân Bố Vị Trí"
      filename: "position_distribution.png"

report:
  format: "markdown"
  language: "vi"

  sections:
    - "executive_summary"
    - "headcount_analysis"
    - "department_analysis"
    - "salary_analysis"
    - "insights"

  currency_symbol: "₫"
  number_format: "{:,.0f}"
```

---

### Bước 3: Implement Helper Tools

**File: `agents/hr_agent/tools.py`**

```python
"""
Helper functions cho HR Agent
"""

from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime


def format_currency(amount: float, symbol: str = "₫") -> str:
    """Format salary/payroll amounts"""
    return f"{amount:,.0f} {symbol}"


def calculate_tenure(hire_date: pd.Timestamp, current_date: pd.Timestamp = None) -> float:
    """
    Tính thâm niên (số năm làm việc)

    Args:
        hire_date: Ngày vào làm
        current_date: Ngày hiện tại (mặc định là hôm nay)

    Returns:
        Số năm (float)
    """
    if current_date is None:
        current_date = pd.Timestamp.now()

    delta = current_date - hire_date
    return delta.days / 365.25


def detect_column_names(df: pd.DataFrame, column_mapping: Dict[str, List[str]]) -> Dict[str, str]:
    """
    Tự động phát hiện tên cột trong DataFrame

    Args:
        df: DataFrame cần phân tích
        column_mapping: Dictionary mapping từ config

    Returns:
        Dictionary mapping tên chuẩn -> tên cột thực tế
    """
    detected_columns = {}
    df_columns_lower = [col.lower() for col in df.columns]

    for standard_name, possible_names in column_mapping.items():
        for possible_name in possible_names:
            if possible_name.lower() in df_columns_lower:
                idx = df_columns_lower.index(possible_name.lower())
                detected_columns[standard_name] = df.columns[idx]
                break

    return detected_columns


def clean_data(df: pd.DataFrame, column_map: Dict[str, str]) -> pd.DataFrame:
    """
    Làm sạch dữ liệu HR

    Args:
        df: DataFrame gốc
        column_map: Mapping tên cột

    Returns:
        DataFrame đã làm sạch
    """
    df_clean = df.copy()

    # Remove rows with missing critical data
    required_cols = ['employee_id', 'name', 'department']
    existing_required = [column_map.get(col) for col in required_cols if col in column_map]
    df_clean = df_clean.dropna(subset=existing_required)

    # Convert hire_date to datetime
    if 'hire_date' in column_map:
        df_clean[column_map['hire_date']] = pd.to_datetime(
            df_clean[column_map['hire_date']],
            errors='coerce'
        )

    # Convert salary to numeric
    if 'salary' in column_map:
        df_clean[column_map['salary']] = pd.to_numeric(
            df_clean[column_map['salary']],
            errors='coerce'
        )

    # Remove invalid rows
    df_clean = df_clean.dropna()

    return df_clean


def generate_insights(analysis: Dict[str, Any]) -> List[str]:
    """
    Tạo insights tự động từ dữ liệu HR

    Args:
        analysis: Dictionary chứa kết quả phân tích

    Returns:
        List các insights
    """
    insights = []

    # Total employees
    total = analysis.get('total_employees', 0)
    if total > 0:
        insights.append(f"Tổng số nhân viên: {total:,} người")

    # Department with most employees
    dept_dist = analysis.get('department_distribution', {})
    if dept_dist:
        top_dept = max(dept_dist.items(), key=lambda x: x[1])
        insights.append(f"Phòng ban đông nhất: {top_dept[0]} ({top_dept[1]} người)")

    # Average salary
    avg_salary = analysis.get('average_salary', 0)
    if avg_salary > 0:
        insights.append(f"Lương trung bình: {format_currency(avg_salary)}")

    # New hires
    new_hires = analysis.get('new_hires', 0)
    if new_hires > 0:
        insights.append(f"Nhân viên mới trong kỳ: {new_hires} người")

    return insights


def create_summary_table(metrics: Dict[str, Any]) -> str:
    """
    Tạo bảng tóm tắt metrics dạng Markdown

    Args:
        metrics: Dictionary chứa các metrics

    Returns:
        String Markdown table
    """
    table = "| Chỉ Số | Giá Trị |\n"
    table += "|--------|--------|\n"

    metric_labels = {
        'total_employees': 'Tổng Số Nhân Viên',
        'new_hires': 'Nhân Viên Mới',
        'total_payroll': 'Tổng Quỹ Lương',
        'average_salary': 'Lương Trung Bình',
    }

    for key, label in metric_labels.items():
        if key in metrics:
            value = metrics[key]
            if key in ['total_payroll', 'average_salary']:
                formatted_value = format_currency(value)
            else:
                formatted_value = f"{int(value):,}"

            table += f"| {label} | {formatted_value} |\n"

    return table
```

---

### Bước 4: Implement Core Agent

**File: `agents/hr_agent/agent.py`**

```python
"""
HR Agent - Core Implementation
Xử lý phân tích dữ liệu nhân sự và tạo báo cáo tự động
"""

import os
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns

from .tools import (
    format_currency,
    calculate_tenure,
    detect_column_names,
    clean_data,
    generate_insights,
    create_summary_table
)

matplotlib.use('Agg')


class HRAgent:
    """
    Agent tự động tạo báo cáo phân tích nhân sự
    """

    def __init__(self, data_dir: str = "./data/hr", output_dir: str = "./reports"):
        """
        Khởi tạo HR Agent

        Args:
            data_dir: Thư mục chứa file dữ liệu
            output_dir: Thư mục lưu báo cáo
        """
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)

        # Tạo thư mục nếu chưa tồn tại
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Load configuration
        config_path = Path(__file__).parent / "config.yaml"
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        print(f"[OK] HR Agent initialized")
        print(f"   Data directory: {self.data_dir.absolute()}")
        print(f"   Output directory: {self.output_dir.absolute()}")

    def find_data(self, month: int, year: int) -> Optional[Path]:
        """Tìm file dữ liệu HR theo tháng/năm"""
        file_patterns = self.config['data']['file_patterns']

        for pattern in file_patterns:
            filename = pattern.format(year=year, month=month)
            filepath = self.data_dir / filename

            if filepath.exists():
                print(f"[OK] Found data file: {filepath.name}")
                return filepath

        print(f"[ERROR] No data file found for {month}/{year}")
        return None

    def load_data(self, file_path: Path) -> Optional[pd.DataFrame]:
        """Load dữ liệu từ Excel hoặc CSV"""
        try:
            if file_path.suffix.lower() == '.csv':
                df = pd.read_csv(file_path)
            elif file_path.suffix.lower() in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            else:
                print(f"[ERROR] Unsupported file format: {file_path.suffix}")
                return None

            print(f"[OK] Loaded file: {len(df)} rows")
            return df

        except Exception as e:
            print(f"[ERROR] Failed to load file: {str(e)}")
            return None

    def analyze_data(self, df: pd.DataFrame, month: int, year: int) -> Optional[Dict[str, Any]]:
        """Phân tích dữ liệu HR và tính toán metrics"""
        try:
            # Detect columns
            column_mapping = self.config['data']['column_mapping']
            column_map = detect_column_names(df, column_mapping)

            print(f"[INFO] Detected columns: {list(column_map.keys())}")

            # Clean data
            df_clean = clean_data(df, column_map)
            print(f"[OK] Data cleaned: {len(df_clean)} valid rows")

            # Initialize analysis
            analysis = {
                'month': month,
                'year': year,
                'column_map': column_map,
                'data': df_clean
            }

            # Basic metrics
            analysis['total_employees'] = len(df_clean)

            # Department distribution
            if 'department' in column_map:
                dept_col = column_map['department']
                dept_dist = df_clean[dept_col].value_counts().to_dict()
                analysis['department_distribution'] = dept_dist

            # Salary analysis
            if 'salary' in column_map:
                salary_col = column_map['salary']
                analysis['total_payroll'] = df_clean[salary_col].sum()
                analysis['average_salary'] = df_clean[salary_col].mean()
                analysis['min_salary'] = df_clean[salary_col].min()
                analysis['max_salary'] = df_clean[salary_col].max()

            # New hires (nếu có hire_date trong tháng này)
            if 'hire_date' in column_map:
                hire_col = column_map['hire_date']
                new_hires = df_clean[
                    (df_clean[hire_col].dt.month == month) &
                    (df_clean[hire_col].dt.year == year)
                ]
                analysis['new_hires'] = len(new_hires)

            # Position distribution
            if 'position' in column_map:
                pos_col = column_map['position']
                pos_dist = df_clean[pos_col].value_counts().to_dict()
                analysis['position_distribution'] = pos_dist

            print(f"[OK] Analysis complete")

            return analysis

        except Exception as e:
            print(f"[ERROR] Analysis failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

    def create_visualizations(self, analysis: Dict[str, Any], month: int, year: int) -> List[str]:
        """Tạo các biểu đồ visualization"""
        chart_paths = []

        try:
            plt.style.use('seaborn-v0_8-darkgrid')

            # 1. Employees by Department
            if 'department_distribution' in analysis:
                fig, ax = plt.subplots(figsize=(12, 6))

                dept_dist = analysis['department_distribution']
                departments = list(dept_dist.keys())
                counts = list(dept_dist.values())

                bars = ax.bar(departments, counts)
                colors = plt.cm.viridis(range(len(departments)))
                for bar, color in zip(bars, colors):
                    bar.set_color(color)

                ax.set_xlabel('Phòng Ban', fontsize=12)
                ax.set_ylabel('Số Nhân Viên', fontsize=12)
                ax.set_title(f'Nhân Sự Theo Phòng Ban - {month}/{year}', fontsize=14, fontweight='bold')

                plt.xticks(rotation=45, ha='right')
                plt.tight_layout()

                chart_path = self.output_dir / f"employees_by_department_{year}_{month:02d}.png"
                plt.savefig(chart_path, dpi=300, bbox_inches='tight')
                plt.close()

                chart_paths.append(str(chart_path))
                print(f"[OK] Created chart: {chart_path.name}")

            # 2. Position Distribution (Pie chart)
            if 'position_distribution' in analysis:
                fig, ax = plt.subplots(figsize=(10, 8))

                pos_dist = analysis['position_distribution']
                positions = list(pos_dist.keys())
                counts = list(pos_dist.values())

                wedges, texts, autotexts = ax.pie(
                    counts,
                    labels=positions,
                    autopct='%1.1f%%',
                    startangle=90,
                    textprops={'fontsize': 10}
                )

                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')

                ax.set_title(f'Phân Bố Vị Trí - {month}/{year}', fontsize=14, fontweight='bold')

                plt.tight_layout()

                chart_path = self.output_dir / f"position_distribution_{year}_{month:02d}.png"
                plt.savefig(chart_path, dpi=300, bbox_inches='tight')
                plt.close()

                chart_paths.append(str(chart_path))
                print(f"[OK] Created chart: {chart_path.name}")

            return chart_paths

        except Exception as e:
            print(f"[ERROR] Failed to create visualizations: {str(e)}")
            return chart_paths

    def generate_report(
        self,
        analysis: Dict[str, Any],
        chart_paths: List[str],
        month: int,
        year: int
    ) -> Optional[str]:
        """Tạo báo cáo Markdown"""
        try:
            report_lines = []

            # Header
            report_lines.append(f"# Báo Cáo Nhân Sự - Tháng {month:02d}/{year}\n")
            report_lines.append(f"**Ngày tạo:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
            report_lines.append(f"**Hệ thống:** HR Agent v{self.config['agent']['version']}\n")
            report_lines.append("---\n")

            # Executive Summary
            report_lines.append("## Tóm Tắt Điều Hành\n")
            insights = generate_insights(analysis)
            for insight in insights:
                report_lines.append(f"- {insight}\n")
            report_lines.append("\n")

            # Key Metrics
            report_lines.append("## Chỉ Số Chính\n")
            metrics_table = create_summary_table(analysis)
            report_lines.append(metrics_table)
            report_lines.append("\n")

            # Department Analysis
            if 'department_distribution' in analysis:
                report_lines.append("## Phân Tích Theo Phòng Ban\n")
                report_lines.append("| Phòng Ban | Số Nhân Viên | % Tổng |\n")
                report_lines.append("|-----------|--------------|--------|\n")

                total = analysis['total_employees']
                for dept, count in sorted(
                    analysis['department_distribution'].items(),
                    key=lambda x: x[1],
                    reverse=True
                ):
                    percentage = (count / total) * 100
                    report_lines.append(f"| {dept} | {count} | {percentage:.1f}% |\n")

                report_lines.append("\n")

                # Add chart
                dept_chart = next((p for p in chart_paths if 'department' in p), None)
                if dept_chart:
                    report_lines.append(f"![Employees by Department]({Path(dept_chart).name})\n\n")

            # Salary Analysis
            if 'average_salary' in analysis:
                report_lines.append("## Phân Tích Lương\n")
                report_lines.append(f"- **Quỹ lương tổng:** {format_currency(analysis['total_payroll'])}\n")
                report_lines.append(f"- **Lương trung bình:** {format_currency(analysis['average_salary'])}\n")
                report_lines.append(f"- **Lương thấp nhất:** {format_currency(analysis['min_salary'])}\n")
                report_lines.append(f"- **Lương cao nhất:** {format_currency(analysis['max_salary'])}\n")
                report_lines.append("\n")

            # Insights
            report_lines.append("## Nhận Xét & Khuyến Nghị\n")
            report_lines.append("### Điểm Tích Cực\n")

            if 'department_distribution' in analysis:
                balanced_depts = [d for d, c in analysis['department_distribution'].items() if 5 <= c <= 15]
                if balanced_depts:
                    report_lines.append(f"- Các phòng ban {', '.join(balanced_depts)} có quy mô cân đối\n")

            if 'new_hires' in analysis and analysis['new_hires'] > 0:
                report_lines.append(f"- Có {analysis['new_hires']} nhân viên mới gia nhập công ty\n")

            report_lines.append("\n### Cơ Hội Cải Thiện\n")
            report_lines.append("- Xem xét chính sách đào tạo và phát triển nhân viên\n")
            report_lines.append("- Cân nhắc điều chỉnh cơ cấu lương theo thị trường\n")
            report_lines.append("- Tăng cường hoạt động team building\n")

            report_lines.append("\n---\n")
            report_lines.append("*Báo cáo tự động bởi HR Agent*\n")

            # Write to file
            report_path = self.output_dir / f"hr_report_{month:02d}_{year}.md"
            with open(report_path, 'w', encoding='utf-8') as f:
                f.writelines(report_lines)

            print(f"[OK] Report generated: {report_path.name}")

            return str(report_path)

        except Exception as e:
            print(f"[ERROR] Failed to generate report: {str(e)}")
            return None

    def run(self, month: int, year: int) -> Dict[str, Any]:
        """Main method - chạy toàn bộ quy trình"""
        print(f"\n{'='*60}")
        print(f"[START] HR Report Generation")
        print(f"   Period: {month:02d}/{year}")
        print(f"{'='*60}\n")

        result = {
            'success': False,
            'month': month,
            'year': year,
            'message': ''
        }

        try:
            # 1. Find data
            data_file = self.find_data(month, year)
            if not data_file:
                result['message'] = f"Không tìm thấy file dữ liệu cho {month}/{year}"
                return result

            # 2. Load data
            df = self.load_data(data_file)
            if df is None:
                result['message'] = "Lỗi khi load dữ liệu"
                return result

            # 3. Analyze
            analysis = self.analyze_data(df, month, year)
            if not analysis:
                result['message'] = "Lỗi khi phân tích dữ liệu"
                return result

            # 4. Create visualizations
            chart_paths = self.create_visualizations(analysis, month, year)

            # 5. Generate report
            report_path = self.generate_report(analysis, chart_paths, month, year)
            if not report_path:
                result['message'] = "Lỗi khi tạo báo cáo"
                return result

            # Success
            result['success'] = True
            result['report_path'] = report_path
            result['chart_paths'] = chart_paths
            result['analysis'] = {
                'total_employees': analysis['total_employees'],
                'average_salary': analysis.get('average_salary', 0)
            }
            result['message'] = "Báo cáo đã được tạo thành công!"

            print(f"\n{'='*60}")
            print(f"[SUCCESS] Report Generation Complete!")
            print(f"   Report: {Path(report_path).name}")
            print(f"{'='*60}\n")

            return result

        except Exception as e:
            result['message'] = f"Lỗi: {str(e)}"
            print(f"\n[ERROR] {str(e)}")
            import traceback
            traceback.print_exc()
            return result
```

---

### Bước 5: Tạo __init__.py

**File: `agents/hr_agent/__init__.py`**

```python
"""
HR Agent Package
"""

from .agent import HRAgent

__all__ = ['HRAgent']
```

---

### Bước 6: Tạo MCP Server

**File: `mcp_servers/hr_agent_server.py`**

```python
"""
MCP Server cho HR Agent
"""

import sys
import os
from pathlib import Path
import asyncio

sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.hr_agent import HRAgent
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
import mcp.server.stdio
import mcp.types as types


class HRAgentMCPServer:
    """MCP Server wrapper cho HR Agent"""

    def __init__(self):
        project_root = Path(__file__).parent.parent
        self.data_dir = project_root / "data" / "hr"
        self.reports_dir = project_root / "reports"

        self.agent = HRAgent(
            data_dir=str(self.data_dir),
            output_dir=str(self.reports_dir)
        )

        self.server = Server("hr-agent")
        self._register_handlers()

        print("[OK] HR Agent MCP Server initialized")

    def _register_handlers(self):
        @self.server.list_tools()
        async def handle_list_tools() -> list[types.Tool]:
            return [
                types.Tool(
                    name="create_hr_report",
                    description="Tạo báo cáo nhân sự đầy đủ cho một tháng cụ thể",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "month": {
                                "type": "number",
                                "description": "Tháng (1-12)",
                                "minimum": 1,
                                "maximum": 12
                            },
                            "year": {
                                "type": "number",
                                "description": "Năm (YYYY)",
                                "minimum": 2000,
                                "maximum": 2100
                            }
                        },
                        "required": ["month", "year"]
                    }
                ),
                types.Tool(
                    name="list_hr_reports",
                    description="Liệt kê các báo cáo HR đã tạo",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                )
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: dict | None) -> list[types.TextContent]:
            try:
                if name == "create_hr_report":
                    return await self._create_hr_report(arguments or {})
                elif name == "list_hr_reports":
                    return await self._list_hr_reports()
                else:
                    raise ValueError(f"Unknown tool: {name}")
            except Exception as e:
                return [types.TextContent(type="text", text=f"[ERROR] {str(e)}")]

    async def _create_hr_report(self, args: dict) -> list[types.TextContent]:
        month = int(args.get("month", 0))
        year = int(args.get("year", 0))

        result = self.agent.run(month, year)

        if result['success']:
            response = f"""[SUCCESS] Báo cáo HR đã được tạo!

Kỳ: Tháng {month:02d}/{year}
File: {Path(result['report_path']).name}
Charts: {len(result['chart_paths'])} files

Metrics:
- Tổng nhân viên: {result['analysis']['total_employees']:,}
- Lương TB: {result['analysis']['average_salary']:,.0f} VND

Location: {result['report_path']}
"""
        else:
            response = f"[ERROR] {result['message']}"

        return [types.TextContent(type="text", text=response)]

    async def _list_hr_reports(self) -> list[types.TextContent]:
        try:
            reports = list(self.reports_dir.glob("hr_report_*.md"))

            if not reports:
                return [types.TextContent(type="text", text="Chưa có báo cáo HR nào.")]

            reports.sort(key=lambda p: p.stat().st_mtime, reverse=True)

            response_lines = ["Danh Sách Báo Cáo HR:\n"]
            for idx, report in enumerate(reports, 1):
                response_lines.append(f"{idx}. {report.name}\n")

            return [types.TextContent(type="text", text="".join(response_lines))]

        except Exception as e:
            return [types.TextContent(type="text", text=f"[ERROR] {str(e)}")]

    async def run(self):
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="hr-agent",
                    server_version="1.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={}
                    )
                )
            )


def main():
    print("[START] HR Agent MCP Server...")
    server = HRAgentMCPServer()
    asyncio.run(server.run())


if __name__ == "__main__":
    main()
```

---

### Bước 7: Tạo Sample Data

**File: `data/hr/create_sample_hr_data.py`**

```python
"""
Tạo sample HR data cho testing
"""

import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)


def generate_hr_data(year: int, month: int) -> pd.DataFrame:
    """Generate sample HR data"""

    departments = ["IT", "Sales", "Marketing", "HR", "Finance"]
    positions = ["Junior", "Senior", "Lead", "Manager", "Director"]

    # 50 employees
    data = []

    for i in range(1, 51):
        # Random hire date (trong 3 năm qua)
        days_ago = random.randint(0, 3*365)
        hire_date = datetime(year, month, 1) - timedelta(days=days_ago)

        # Random department & position
        dept = random.choice(departments)
        pos = random.choice(positions)

        # Salary based on position
        base_salaries = {
            "Junior": (10000000, 15000000),
            "Senior": (15000000, 25000000),
            "Lead": (25000000, 35000000),
            "Manager": (35000000, 50000000),
            "Director": (50000000, 80000000)
        }

        min_sal, max_sal = base_salaries[pos]
        salary = random.randint(min_sal, max_sal)

        data.append({
            'employee_id': f"EMP{i:04d}",
            'name': f"Nguyen Van {chr(65+i%26)}",
            'department': dept,
            'position': pos,
            'salary': salary,
            'hire_date': hire_date.strftime('%Y-%m-%d'),
            'status': 'Active'
        })

    df = pd.DataFrame(data)

    print(f"[OK] Generated {len(df)} employee records")
    print(f"   Total payroll: {df['salary'].sum():,.0f} VND")

    return df


def main():
    print("[START] Creating sample HR data...\n")

    # Current period
    df = generate_hr_data(2024, 11)
    df.to_excel('employees_2024_11.xlsx', index=False)
    print(f"   Saved: employees_2024_11.xlsx\n")

    print("[OK] Sample HR data created!")


if __name__ == "__main__":
    main()
```

Chạy để tạo data:
```bash
cd data\hr
python create_sample_hr_data.py
```

---

### Bước 8: Test HR Agent

**Tạo file test: `test_hr_agent.py`**

```python
# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# Force UTF-8 for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

from agents.hr_agent import HRAgent

print("Testing HR Agent...\n")

agent = HRAgent(data_dir="./data/hr", output_dir="./reports")

result = agent.run(11, 2024)

if result['success']:
    print(f"\n[SUCCESS] Report: {result['report_path']}")
    print(f"Total Employees: {result['analysis']['total_employees']}")
else:
    print(f"\n[FAILED] {result['message']}")
```

Chạy test:
```bash
venv\Scripts\python test_hr_agent.py
```

---

### Bước 9: Cấu Hình Claude Desktop

Thêm vào `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "sales-agent": {
      "command": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\venv\\Scripts\\python.exe",
      "args": ["D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\mcp_servers\\sales_agent_server.py"],
      "env": {
        "PYTHONPATH": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents",
        "PYTHONIOENCODING": "utf-8"
      }
    },
    "hr-agent": {
      "command": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\venv\\Scripts\\python.exe",
      "args": ["D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\mcp_servers\\hr_agent_server.py"],
      "env": {
        "PYTHONPATH": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents",
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

Restart Claude Desktop!

---

## ✅ Checklist Tạo Agent Mới

- [ ] Tạo thư mục `agents/<agent_name>/`
- [ ] Viết `config.yaml` - định nghĩa columns, metrics, charts
- [ ] Implement `tools.py` - các helper functions
- [ ] Implement `agent.py` - core logic (6 methods chính)
- [ ] Tạo `__init__.py`
- [ ] Tạo MCP server `mcp_servers/<agent_name>_server.py`
- [ ] Tạo sample data generator
- [ ] Generate sample data
- [ ] Viết test script
- [ ] Test agent locally
- [ ] Cấu hình Claude Desktop
- [ ] Test qua Claude chat

---

## 📌 Pattern Chung Cho Mọi Agent

### Core Methods (luôn có trong agent.py):

1. `__init__(data_dir, output_dir)` - Khởi tạo
2. `find_data(month, year)` - Tìm file
3. `load_data(file_path)` - Load Excel/CSV
4. `analyze_data(df, month, year)` - Phân tích & metrics
5. `create_visualizations(analysis, ...)` - Tạo charts
6. `generate_report(analysis, charts, ...)` - Markdown report
7. `run(month, year)` - Main orchestration

### MCP Server Methods:

1. `__init__()` - Setup agent
2. `_register_handlers()` - Register tools
3. `_create_xxx_report(args)` - Tool: tạo báo cáo
4. `_list_xxx_reports()` - Tool: list reports
5. `run()` - Start MCP server

---

## 🎯 Next: Finance Agent

Tương tự, tạo Finance Agent với:
- **Data**: Dữ liệu giao dịch, doanh thu, chi phí
- **Metrics**: Cash flow, profit/loss, expenses
- **Charts**: Revenue vs Expenses, Category breakdown
- **Reports**: Financial statements, budget analysis

---

**Có câu hỏi hoặc cần giúp đỡ với agent cụ thể nào không?**
