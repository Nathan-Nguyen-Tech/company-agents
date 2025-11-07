# -*- coding: utf-8 -*-
"""
Agent Generator - Tự động tạo agent mới
Công cụ này tạo ra toàn bộ cấu trúc agent theo template

Usage:
    python agent_generator.py

Chương trình sẽ hỏi các thông tin cần thiết và tự động tạo:
- Agent structure (config.yaml, tools.py, agent.py, __init__.py)
- MCP Server
- Sample data generator
- Test script
"""

import os
import sys
from pathlib import Path
from typing import Dict, List
import json

# Force UTF-8 for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')


class AgentGenerator:
    """Generate new agent from template"""

    def __init__(self):
        self.project_root = Path(__file__).parent
        self.templates = {}

    def collect_info(self) -> Dict:
        """Thu thập thông tin về agent cần tạo"""
        print("="*70)
        print("AGENT GENERATOR - Tự động tạo Agent mới")
        print("="*70)
        print()

        info = {}

        # Agent name
        print("1. Tên Agent (VD: HR, Finance, Marketing):")
        info['name'] = input("   > ").strip()
        info['name_lower'] = info['name'].lower().replace(' ', '_')
        info['name_title'] = info['name'].title()

        # Description
        print("\n2. Mô tả Agent (1 câu ngắn):")
        print("   VD: Phân tích dữ liệu nhân sự và tạo báo cáo tự động")
        info['description'] = input("   > ").strip()

        # Data file patterns
        print("\n3. Tên file dữ liệu (VD: employees, transactions, inventory):")
        print("   File sẽ có format: <tên>_YYYY_MM.xlsx")
        info['data_prefix'] = input("   > ").strip()

        # Columns
        print("\n4. Các cột dữ liệu chính (phân cách bằng dấu phẩy):")
        print("   VD: employee_id, name, department, salary, hire_date")
        columns_input = input("   > ").strip()
        info['columns'] = [col.strip() for col in columns_input.split(',')]

        # Metrics
        print("\n5. Các metrics cần tính toán (phân cách bằng dấu phẩy):")
        print("   VD: total_employees, average_salary, department_distribution")
        metrics_input = input("   > ").strip()
        info['metrics'] = [m.strip() for m in metrics_input.split(',')]

        # Charts
        print("\n6. Số lượng biểu đồ cần tạo (1-3):")
        num_charts = int(input("   > ").strip())

        info['charts'] = []
        for i in range(num_charts):
            print(f"\n   Biểu đồ {i+1}:")
            print("   - Loại (bar/line/pie):", end=" ")
            chart_type = input().strip()
            print("   - Tiêu đề:", end=" ")
            chart_title = input().strip()

            info['charts'].append({
                'type': chart_type,
                'title': chart_title,
                'filename': f"chart_{i+1}.png"
            })

        # MCP Tools
        print("\n7. Các MCP tools cần có (ngoài create_report và list_reports):")
        print("   VD: analyze_employee, compare_departments (để trống nếu không cần):")
        tools_input = input("   > ").strip()
        info['extra_tools'] = [t.strip() for t in tools_input.split(',')] if tools_input else []

        print("\n" + "="*70)
        print("Xác nhận thông tin:")
        print("="*70)
        print(f"Agent Name: {info['name_title']}")
        print(f"Description: {info['description']}")
        print(f"Data Files: {info['data_prefix']}_YYYY_MM.xlsx")
        print(f"Columns: {', '.join(info['columns'])}")
        print(f"Metrics: {', '.join(info['metrics'])}")
        print(f"Charts: {len(info['charts'])} charts")
        print(f"Extra Tools: {len(info['extra_tools'])} tools")
        print()

        confirm = input("Tiếp tục tạo agent? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Đã hủy.")
            sys.exit(0)

        return info

    def create_directory_structure(self, info: Dict):
        """Tạo cấu trúc thư mục"""
        print("\n[1/7] Creating directory structure...")

        agent_dir = self.project_root / "agents" / f"{info['name_lower']}_agent"
        agent_dir.mkdir(parents=True, exist_ok=True)

        data_dir = self.project_root / "data" / info['name_lower']
        data_dir.mkdir(parents=True, exist_ok=True)

        print(f"   Created: {agent_dir}")
        print(f"   Created: {data_dir}")

        return agent_dir, data_dir

    def generate_config_yaml(self, info: Dict, agent_dir: Path):
        """Tạo config.yaml"""
        print("\n[2/7] Generating config.yaml...")

        # Build column mappings
        column_mappings = {}
        for col in info['columns']:
            # Generate common Vietnamese/English variations
            col_clean = col.lower().replace('_', ' ')
            variations = [
                col,
                col.lower(),
                col.replace('_', ' '),
                col_clean
            ]
            column_mappings[col] = variations

        config_content = f"""# {info['name_title']} Agent Configuration

agent:
  name: "{info['name_title']} Agent"
  version: "1.0.0"
  description: "{info['description']}"

data:
  # Supported file patterns
  file_patterns:
    - "{info['data_prefix']}_{{year}}_{{month:02d}}.xlsx"
    - "{info['data_prefix']}_{{year}}_{{month:02d}}.csv"
    - "{info['data_prefix']}_data_{{year}}_{{month:02d}}.xlsx"

  # Column mapping (auto-detect)
  column_mapping:
"""

        for col, variations in column_mappings.items():
            config_content += f"    {col}: {variations}\n"

        config_content += f"""
analysis:
  # Metrics to calculate
  metrics:
"""
        for metric in info['metrics']:
            config_content += f"    - \"{metric}\"\n"

        config_content += f"""
visualization:
  style: "seaborn-v0_8-darkgrid"
  figure_size: [12, 6]
  dpi: 300
  color_palette: "Set2"

  charts:
"""
        for i, chart in enumerate(info['charts'], 1):
            config_content += f"""    - type: "{chart['type']}"
      title: "{chart['title']}"
      filename: "{info['name_lower']}_chart_{i}.png"
"""

        config_content += f"""
report:
  format: "markdown"
  language: "vi"

  sections:
    - "executive_summary"
    - "key_metrics"
    - "detailed_analysis"
    - "insights"

  currency_symbol: "₫"
  number_format: "{{:,.0f}}"
"""

        config_file = agent_dir / "config.yaml"
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)

        print(f"   Created: {config_file.name}")

    def generate_tools_py(self, info: Dict, agent_dir: Path):
        """Tạo tools.py"""
        print("\n[3/7] Generating tools.py...")

        tools_content = f'''"""
Helper functions cho {info['name_title']} Agent
"""

from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime


def format_currency(amount: float, symbol: str = "₫") -> str:
    """Format tiền tệ VND"""
    return f"{{amount:,.0f}} {{symbol}}"


def format_percentage(value: float) -> str:
    """Format phần trăm"""
    return f"{{value:.2f}}%"


def detect_column_names(df: pd.DataFrame, column_mapping: Dict[str, List[str]]) -> Dict[str, str]:
    """
    Tự động phát hiện tên cột trong DataFrame

    Args:
        df: DataFrame cần phân tích
        column_mapping: Dictionary mapping từ config

    Returns:
        Dictionary mapping tên chuẩn -> tên cột thực tế
    """
    detected_columns = {{}}
    df_columns_lower = [col.lower() for col in df.columns]

    for standard_name, possible_names in column_mapping.items():
        for possible_name in possible_names:
            if possible_name.lower() in df_columns_lower:
                idx = df_columns_lower.index(possible_name.lower())
                detected_columns[standard_name] = df.columns[idx]
                break

    return detected_columns


def validate_data(df: pd.DataFrame, required_columns: List[str]) -> tuple:
    """
    Kiểm tra DataFrame có đủ các cột bắt buộc không

    Args:
        df: DataFrame cần kiểm tra
        required_columns: List các cột bắt buộc

    Returns:
        Tuple (is_valid, missing_columns)
    """
    missing_columns = [col for col in required_columns if col not in df.columns]
    is_valid = len(missing_columns) == 0
    return is_valid, missing_columns


def clean_data(df: pd.DataFrame, column_map: Dict[str, str]) -> pd.DataFrame:
    """
    Làm sạch dữ liệu: xử lý missing values, chuyển đổi kiểu

    Args:
        df: DataFrame cần làm sạch
        column_map: Dictionary mapping tên cột

    Returns:
        DataFrame đã được làm sạch
    """
    df_clean = df.copy()

    # Remove rows with critical missing data
    critical_cols = [column_map.get(col) for col in column_map.keys() if column_map.get(col)]
    df_clean = df_clean.dropna(subset=critical_cols[:3])  # First 3 columns usually critical

    # Convert numeric columns
    for col_name, actual_col in column_map.items():
        if actual_col and ('amount' in col_name or 'price' in col_name or 'salary' in col_name):
            df_clean[actual_col] = pd.to_numeric(df_clean[actual_col], errors='coerce')

    # Convert date columns
    for col_name, actual_col in column_map.items():
        if actual_col and 'date' in col_name:
            df_clean[actual_col] = pd.to_datetime(df_clean[actual_col], errors='coerce')

    df_clean = df_clean.dropna()

    return df_clean


def generate_insights(analysis: Dict[str, Any]) -> List[str]:
    """
    Tạo insights tự động từ dữ liệu phân tích

    Args:
        analysis: Dictionary chứa kết quả phân tích

    Returns:
        List các insights
    """
    insights = []

    # Auto-generate insights based on available metrics
    for metric_name, metric_value in analysis.items():
        if metric_name.startswith('total_'):
            label = metric_name.replace('total_', '').replace('_', ' ').title()
            if isinstance(metric_value, (int, float)):
                if metric_value > 1000000:  # Currency
                    insights.append(f"{{label}}: {{format_currency(metric_value)}}")
                else:
                    insights.append(f"{{label}}: {{metric_value:,.0f}}")

    return insights


def create_summary_table(metrics: Dict[str, Any]) -> str:
    """
    Tạo bảng tóm tắt metrics dạng Markdown

    Args:
        metrics: Dictionary chứa các metrics

    Returns:
        String Markdown table
    """
    table = "| Chỉ Số | Giá Trị |\\n"
    table += "|--------|--------|\\n"

    for key, value in metrics.items():
        if key not in ['month', 'year', 'data', 'column_map']:
            label = key.replace('_', ' ').title()

            if isinstance(value, float):
                if value > 1000000:
                    formatted_value = format_currency(value)
                elif value < 1:
                    formatted_value = format_percentage(value * 100)
                else:
                    formatted_value = f"{{value:,.2f}}"
            elif isinstance(value, int):
                formatted_value = f"{{value:,}}"
            else:
                continue

            table += f"| {{label}} | {{formatted_value}} |\\n"

    return table
'''

        tools_file = agent_dir / "tools.py"
        with open(tools_file, 'w', encoding='utf-8') as f:
            f.write(tools_content)

        print(f"   Created: {tools_file.name}")

    def generate_agent_py(self, info: Dict, agent_dir: Path):
        """Tạo agent.py"""
        print("\n[4/7] Generating agent.py...")

        class_name = f"{info['name_title'].replace(' ', '')}Agent"

        agent_content = f'''"""
{info['name_title']} Agent - Core Implementation
{info['description']}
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
    format_percentage,
    detect_column_names,
    validate_data,
    clean_data,
    generate_insights,
    create_summary_table
)

matplotlib.use('Agg')


class {class_name}:
    """
    Agent tự động phân tích dữ liệu {info['name_lower']} và tạo báo cáo
    """

    def __init__(self, data_dir: str = "./data/{info['name_lower']}", output_dir: str = "./reports"):
        """
        Khởi tạo {info['name_title']} Agent

        Args:
            data_dir: Thư mục chứa file dữ liệu
            output_dir: Thư mục lưu báo cáo
        """
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Load configuration
        config_path = Path(__file__).parent / "config.yaml"
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        print(f"[OK] {info['name_title']} Agent initialized")
        print(f"   Data directory: {{self.data_dir.absolute()}}")
        print(f"   Output directory: {{self.output_dir.absolute()}}")

    def find_data(self, month: int, year: int) -> Optional[Path]:
        """Tìm file dữ liệu theo tháng/năm"""
        file_patterns = self.config['data']['file_patterns']

        for pattern in file_patterns:
            filename = pattern.format(year=year, month=month)
            filepath = self.data_dir / filename

            if filepath.exists():
                print(f"[OK] Found data file: {{filepath.name}}")
                return filepath

        print(f"[ERROR] No data file found for {{month}}/{{year}}")
        return None

    def load_data(self, file_path: Path) -> Optional[pd.DataFrame]:
        """Load dữ liệu từ Excel hoặc CSV"""
        try:
            if file_path.suffix.lower() == '.csv':
                df = pd.read_csv(file_path)
            elif file_path.suffix.lower() in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            else:
                print(f"[ERROR] Unsupported file format: {{file_path.suffix}}")
                return None

            print(f"[OK] Loaded file: {{len(df)}} rows")
            return df

        except Exception as e:
            print(f"[ERROR] Failed to load file: {{str(e)}}")
            return None

    def analyze_data(self, df: pd.DataFrame, month: int, year: int) -> Optional[Dict[str, Any]]:
        """Phân tích dữ liệu và tính toán metrics"""
        try:
            column_mapping = self.config['data']['column_mapping']
            column_map = detect_column_names(df, column_mapping)

            print(f"[INFO] Detected columns: {{list(column_map.keys())}}")

            df_clean = clean_data(df, column_map)
            print(f"[OK] Data cleaned: {{len(df_clean)}} valid rows")

            analysis = {{
                'month': month,
                'year': year,
                'column_map': column_map,
                'data': df_clean
            }}

            # Calculate metrics based on config
            metrics_to_calc = self.config['analysis']['metrics']

            # Basic metrics - customize based on your data
            for metric in metrics_to_calc:
                if 'total' in metric.lower():
                    # Count or sum
                    analysis[metric] = len(df_clean)
                elif 'average' in metric.lower():
                    # Find numeric column and average it
                    numeric_cols = df_clean.select_dtypes(include=['number']).columns
                    if len(numeric_cols) > 0:
                        analysis[metric] = df_clean[numeric_cols[0]].mean()

            # Distribution analysis
            if len(column_map) > 1:
                first_cat_col = list(column_map.values())[1]  # Second column usually categorical
                distribution = df_clean[first_cat_col].value_counts().to_dict()
                analysis['distribution'] = distribution

            print(f"[OK] Analysis complete: {{len(analysis)}} metrics")

            return analysis

        except Exception as e:
            print(f"[ERROR] Analysis failed: {{str(e)}}")
            import traceback
            traceback.print_exc()
            return None

    def create_visualizations(self, analysis: Dict[str, Any], month: int, year: int) -> List[str]:
        """Tạo các biểu đồ visualization"""
        chart_paths = []

        try:
            plt.style.use('seaborn-v0_8-darkgrid')
            sns.set_palette("Set2")

            chart_configs = self.config['visualization']['charts']

            for i, chart_config in enumerate(chart_configs, 1):
                chart_type = chart_config['type']

                fig, ax = plt.subplots(figsize=(12, 6))

                # Simple example - customize based on your data
                if chart_type == 'bar' and 'distribution' in analysis:
                    dist = analysis['distribution']
                    ax.bar(dist.keys(), dist.values())
                    ax.set_ylabel('Count')
                elif chart_type == 'pie' and 'distribution' in analysis:
                    dist = analysis['distribution']
                    ax.pie(dist.values(), labels=dist.keys(), autopct='%1.1f%%')
                elif chart_type == 'line':
                    # Sample line chart
                    ax.plot(range(10), range(10))

                ax.set_title(chart_config['title'], fontsize=14, fontweight='bold')
                plt.tight_layout()

                chart_path = self.output_dir / f"{{info['name_lower']}}_{{year}}_{{month:02d}}_chart_{{i}}.png"
                plt.savefig(chart_path, dpi=300, bbox_inches='tight')
                plt.close()

                chart_paths.append(str(chart_path))
                print(f"[OK] Created chart: {{chart_path.name}}")

            return chart_paths

        except Exception as e:
            print(f"[ERROR] Failed to create visualizations: {{str(e)}}")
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
            report_lines.append(f"# Báo Cáo {info['name_title']} - Tháng {{month:02d}}/{{year}}\\n")
            report_lines.append(f"**Ngày tạo:** {{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}}\\n")
            report_lines.append(f"**Hệ thống:** {info['name_title']} Agent v{{self.config['agent']['version']}}\\n")
            report_lines.append("---\\n")

            # Executive Summary
            report_lines.append("## Tóm Tắt Điều Hành\\n")
            insights = generate_insights(analysis)
            for insight in insights:
                report_lines.append(f"- {{insight}}\\n")
            report_lines.append("\\n")

            # Key Metrics
            report_lines.append("## Chỉ Số Chính\\n")
            metrics_table = create_summary_table(analysis)
            report_lines.append(metrics_table)
            report_lines.append("\\n")

            # Charts
            for chart_path in chart_paths:
                chart_name = Path(chart_path).name
                report_lines.append(f"![Chart]({{chart_name}})\\n\\n")

            # Insights
            report_lines.append("## Nhận Xét & Khuyến Nghị\\n")
            report_lines.append("### Điểm Tích Cực\\n")
            report_lines.append("- Dữ liệu được thu thập đầy đủ và chính xác\\n")
            report_lines.append("\\n### Cơ Hội Cải Thiện\\n")
            report_lines.append("- Tiếp tục theo dõi và phân tích xu hướng\\n")

            report_lines.append("\\n---\\n")
            report_lines.append(f"*Báo cáo tự động bởi {info['name_title']} Agent*\\n")

            # Write to file
            report_path = self.output_dir / f"{{info['name_lower']}}_report_{{month:02d}}_{{year}}.md"
            with open(report_path, 'w', encoding='utf-8') as f:
                f.writelines(report_lines)

            print(f"[OK] Report generated: {{report_path.name}}")

            return str(report_path)

        except Exception as e:
            print(f"[ERROR] Failed to generate report: {{str(e)}}")
            return None

    def run(self, month: int, year: int) -> Dict[str, Any]:
        """Main method - chạy toàn bộ quy trình"""
        print(f"\\n{{'='*60}}")
        print(f"[START] {info['name_title']} Report Generation")
        print(f"   Period: {{month:02d}}/{{year}}")
        print(f"{{'='*60}}\\n")

        result = {{
            'success': False,
            'month': month,
            'year': year,
            'message': ''
        }}

        try:
            # 1. Find data
            data_file = self.find_data(month, year)
            if not data_file:
                result['message'] = f"Không tìm thấy file dữ liệu cho {{month}}/{{year}}"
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
            result['analysis'] = analysis
            result['message'] = "Báo cáo đã được tạo thành công!"

            print(f"\\n{{'='*60}}")
            print(f"[SUCCESS] Report Generation Complete!")
            print(f"   Report: {{Path(report_path).name}}")
            print(f"{{'='*60}}\\n")

            return result

        except Exception as e:
            result['message'] = f"Lỗi: {{str(e)}}"
            print(f"\\n[ERROR] {{str(e)}}")
            import traceback
            traceback.print_exc()
            return result
'''

        agent_file = agent_dir / "agent.py"
        with open(agent_file, 'w', encoding='utf-8') as f:
            f.write(agent_content)

        print(f"   Created: {agent_file.name}")

    def generate_init_py(self, info: Dict, agent_dir: Path):
        """Tạo __init__.py"""
        print("\n[5/7] Generating __init__.py...")

        class_name = f"{info['name_title'].replace(' ', '')}Agent"

        init_content = f'''"""
{info['name_title']} Agent Package
"""

from .agent import {class_name}

__all__ = ['{class_name}']
'''

        init_file = agent_dir / "__init__.py"
        with open(init_file, 'w', encoding='utf-8') as f:
            f.write(init_content)

        print(f"   Created: {init_file.name}")

    def generate_mcp_server(self, info: Dict):
        """Tạo MCP server"""
        print("\n[6/7] Generating MCP server...")

        class_name = f"{info['name_title'].replace(' ', '')}Agent"
        server_class = f"{info['name_title'].replace(' ', '')}MCPServer"

        mcp_content = f'''"""
MCP Server cho {info['name_title']} Agent
"""

import sys
import os
from pathlib import Path
import asyncio

sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.{info['name_lower']}_agent import {class_name}
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
import mcp.server.stdio
import mcp.types as types


class {server_class}:
    """MCP Server wrapper cho {info['name_title']} Agent"""

    def __init__(self):
        project_root = Path(__file__).parent.parent
        self.data_dir = project_root / "data" / "{info['name_lower']}"
        self.reports_dir = project_root / "reports"

        self.agent = {class_name}(
            data_dir=str(self.data_dir),
            output_dir=str(self.reports_dir)
        )

        self.server = Server("{info['name_lower']}-agent")
        self._register_handlers()

        print("[OK] {info['name_title']} Agent MCP Server initialized")

    def _register_handlers(self):
        @self.server.list_tools()
        async def handle_list_tools() -> list[types.Tool]:
            return [
                types.Tool(
                    name="create_{info['name_lower']}_report",
                    description="Tạo báo cáo {info['name_lower']} đầy đủ cho một tháng cụ thể",
                    inputSchema={{
                        "type": "object",
                        "properties": {{
                            "month": {{
                                "type": "number",
                                "description": "Tháng (1-12)",
                                "minimum": 1,
                                "maximum": 12
                            }},
                            "year": {{
                                "type": "number",
                                "description": "Năm (YYYY)",
                                "minimum": 2000,
                                "maximum": 2100
                            }}
                        }},
                        "required": ["month", "year"]
                    }}
                ),
                types.Tool(
                    name="list_{info['name_lower']}_reports",
                    description="Liệt kê các báo cáo {info['name_lower']} đã tạo",
                    inputSchema={{
                        "type": "object",
                        "properties": {{}}
                    }}
                )
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: dict | None) -> list[types.TextContent]:
            try:
                if name == "create_{info['name_lower']}_report":
                    return await self._create_report(arguments or {{}})
                elif name == "list_{info['name_lower']}_reports":
                    return await self._list_reports()
                else:
                    raise ValueError(f"Unknown tool: {{name}}")
            except Exception as e:
                return [types.TextContent(type="text", text=f"[ERROR] {{str(e)}}")]

    async def _create_report(self, args: dict) -> list[types.TextContent]:
        month = int(args.get("month", 0))
        year = int(args.get("year", 0))

        result = self.agent.run(month, year)

        if result['success']:
            response = f"""[SUCCESS] Báo cáo {info['name_title']} đã được tạo!

Kỳ: Tháng {{month:02d}}/{{year}}
File: {{Path(result['report_path']).name}}
Charts: {{len(result['chart_paths'])}} files

Location: {{result['report_path']}}
"""
        else:
            response = f"[ERROR] {{result['message']}}"

        return [types.TextContent(type="text", text=response)]

    async def _list_reports(self) -> list[types.TextContent]:
        try:
            reports = list(self.reports_dir.glob("{info['name_lower']}_report_*.md"))

            if not reports:
                return [types.TextContent(type="text", text="Chưa có báo cáo {info['name_title']} nào.")]

            reports.sort(key=lambda p: p.stat().st_mtime, reverse=True)

            response_lines = ["Danh Sách Báo Cáo {info['name_title']}:\\n"]
            for idx, report in enumerate(reports, 1):
                response_lines.append(f"{{idx}}. {{report.name}}\\n")

            return [types.TextContent(type="text", text="".join(response_lines))]

        except Exception as e:
            return [types.TextContent(type="text", text=f"[ERROR] {{str(e)}}")]

    async def run(self):
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="{info['name_lower']}-agent",
                    server_version="1.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={{}}
                    )
                )
            )


def main():
    print("[START] {info['name_title']} Agent MCP Server...")
    server = {server_class}()
    asyncio.run(server.run())


if __name__ == "__main__":
    main()
'''

        mcp_file = self.project_root / "mcp_servers" / f"{info['name_lower']}_agent_server.py"
        with open(mcp_file, 'w', encoding='utf-8') as f:
            f.write(mcp_content)

        print(f"   Created: {mcp_file.name}")

    def generate_sample_data_script(self, info: Dict, data_dir: Path):
        """Tạo script để generate sample data"""
        print("\n[7/7] Generating sample data script...")

        script_content = f'''"""
Tạo sample data cho {info['name_title']} Agent
"""

import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)


def generate_sample_data(year: int, month: int, num_rows: int = 100) -> pd.DataFrame:
    """Generate sample {info['name_lower']} data"""

    data = []

    for i in range(1, num_rows + 1):
        row = {{}}

        # Generate data for each column
'''

        for col in info['columns']:
            if 'id' in col.lower():
                script_content += f'''        row['{col}'] = f"ID{{i:04d}}"
'''
            elif 'name' in col.lower():
                script_content += f'''        row['{col}'] = f"Name {{i}}"
'''
            elif 'date' in col.lower():
                script_content += f'''        days_offset = random.randint(0, 28)
        row['{col}'] = datetime(year, month, 1) + timedelta(days=days_offset)
'''
            elif any(word in col.lower() for word in ['amount', 'price', 'salary', 'revenue']):
                script_content += f'''        row['{col}'] = random.randint(1000000, 50000000)
'''
            elif 'quantity' in col.lower():
                script_content += f'''        row['{col}'] = random.randint(1, 100)
'''
            else:
                script_content += f'''        row['{col}'] = f"Value{{random.randint(1, 10)}}"
'''

        script_content += f'''
        data.append(row)

    df = pd.DataFrame(data)

    # Convert date columns
    for col in df.columns:
        if 'date' in col.lower():
            df[col] = pd.to_datetime(df[col]).dt.strftime('%Y-%m-%d')

    print(f"[OK] Generated {{len(df)}} records for {{month:02d}}/{{year}}")

    return df


def main():
    print("[START] Creating sample {info['name_lower']} data...\\n")

    # Generate for current month
    df = generate_sample_data(2024, 11, 100)
    df.to_excel('{info['data_prefix']}_2024_11.xlsx', index=False)
    print(f"   Saved: {info['data_prefix']}_2024_11.xlsx\\n")

    print("[OK] Sample data creation complete!")


if __name__ == "__main__":
    main()
'''

        script_file = data_dir / "create_sample_data.py"
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(script_content)

        print(f"   Created: {script_file.name}")

        return script_file

    def generate_test_script(self, info: Dict):
        """Tạo test script"""
        class_name = f"{info['name_title'].replace(' ', '')}Agent"

        test_content = f'''# -*- coding: utf-8 -*-
"""
Test script cho {info['name_title']} Agent
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# Force UTF-8 for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

from agents.{info['name_lower']}_agent import {class_name}

print("Testing {info['name_title']} Agent...\\n")

agent = {class_name}(
    data_dir="./data/{info['name_lower']}",
    output_dir="./reports"
)

result = agent.run(11, 2024)

if result['success']:
    print(f"\\n[SUCCESS] Report: {{result['report_path']}}")
    print(f"Charts: {{len(result['chart_paths'])}} files")
else:
    print(f"\\n[FAILED] {{result['message']}}")
'''

        test_file = self.project_root / "tests" / "unit" / f"test_{info['name_lower']}_agent.py"
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_content)

        print(f"\n[BONUS] Created test script: {test_file.name}")

        return test_file

    def generate_summary(self, info: Dict, agent_dir: Path, data_dir: Path):
        """In ra hướng dẫn tiếp theo"""
        print("\n" + "="*70)
        print("AGENT CREATED SUCCESSFULLY!")
        print("="*70)
        print()
        print(f"Agent Name: {info['name_title']} Agent")
        print(f"Location: {agent_dir}")
        print()
        print("Files created:")
        print(f"  - {agent_dir / 'config.yaml'}")
        print(f"  - {agent_dir / 'tools.py'}")
        print(f"  - {agent_dir / 'agent.py'}")
        print(f"  - {agent_dir / '__init__.py'}")
        print(f"  - mcp_servers/{info['name_lower']}_agent_server.py")
        print(f"  - data/{info['name_lower']}/create_sample_data.py")
        print(f"  - tests/unit/test_{info['name_lower']}_agent.py")
        print()
        print("="*70)
        print("NEXT STEPS:")
        print("="*70)
        print()
        print("1. Generate sample data:")
        print(f"   cd data/{info['name_lower']}")
        print(f"   python create_sample_data.py")
        print()
        print("2. Test the agent:")
        print(f"   python examples/quick_test.py")
        print(f"   # hoặc: pytest tests/unit/test_{info['name_lower']}_agent.py")
        print()
        print("3. Add to Claude Desktop config:")
        print(f'''   {{
     "{info['name_lower']}-agent": {{
       "command": "D:\\\\...\\\\venv\\\\Scripts\\\\python.exe",
       "args": ["D:\\\\...\\\\mcp_servers\\\\{info['name_lower']}_agent_server.py"],
       "env": {{
         "PYTHONPATH": "D:\\\\...\\\\company-agents",
         "PYTHONIOENCODING": "utf-8"
       }}
     }}
   }}''')
        print()
        print("4. Restart Claude Desktop")
        print()
        print("5. Chat:")
        print(f"   'Tạo báo cáo {info['name_lower']} tháng 11 năm 2024'")
        print()
        print("="*70)
        print()
        print("NOTE: Agent code is template-based.")
        print("      Customize analyze_data() and create_visualizations()")
        print("      based on your specific data structure.")
        print()

    def run(self):
        """Main execution"""
        # Collect information
        info = self.collect_info()

        # Generate agent
        agent_dir, data_dir = self.create_directory_structure(info)
        self.generate_config_yaml(info, agent_dir)
        self.generate_tools_py(info, agent_dir)
        self.generate_agent_py(info, agent_dir)
        self.generate_init_py(info, agent_dir)
        self.generate_mcp_server(info)
        script_file = self.generate_sample_data_script(info, data_dir)
        test_file = self.generate_test_script(info)

        # Summary
        self.generate_summary(info, agent_dir, data_dir)


def main():
    try:
        generator = AgentGenerator()
        generator.run()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Agent generation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
