"""
MCP Server cho Sales Report Agent
Expose agent functions qua Model Context Protocol để tích hợp với Claude Desktop
"""

import sys
import os
from pathlib import Path
import json
from typing import Any, Dict
import asyncio

# Add parent directory to path để import agents
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.sales_agent import SalesReportAgent
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
import mcp.server.stdio
import mcp.types as types


class SalesAgentMCPServer:
    """
    MCP Server wrapper cho Sales Report Agent
    """

    def __init__(self):
        """Khởi tạo MCP Server"""
        # Determine paths
        project_root = Path(__file__).parent.parent
        self.data_dir = project_root / "data" / "sales"
        self.reports_dir = project_root / "reports"

        # Initialize agent
        self.agent = SalesReportAgent(
            data_dir=str(self.data_dir),
            output_dir=str(self.reports_dir)
        )

        # Create MCP server
        self.server = Server("sales-agent")

        # Register handlers
        self._register_handlers()

        print("✅ Sales Agent MCP Server initialized")
        print(f"   Data directory: {self.data_dir}")
        print(f"   Reports directory: {self.reports_dir}")

    def _register_handlers(self):
        """Đăng ký các handlers cho MCP server"""

        @self.server.list_tools()
        async def handle_list_tools() -> list[types.Tool]:
            """
            List tất cả tools available
            """
            return [
                types.Tool(
                    name="create_sales_report",
                    description=(
                        "Tạo báo cáo phân tích bán hàng đầy đủ cho một tháng cụ thể. "
                        "Báo cáo bao gồm: metrics tổng quan, top sản phẩm, phân tích theo vùng, "
                        "xu hướng theo ngày, và visualizations (charts). "
                        "Kết quả được lưu dưới dạng file Markdown kèm các biểu đồ."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "month": {
                                "type": "number",
                                "description": "Tháng cần phân tích (1-12)",
                                "minimum": 1,
                                "maximum": 12
                            },
                            "year": {
                                "type": "number",
                                "description": "Năm cần phân tích (ví dụ: 2024)",
                                "minimum": 2000,
                                "maximum": 2100
                            }
                        },
                        "required": ["month", "year"]
                    }
                ),
                types.Tool(
                    name="list_available_reports",
                    description=(
                        "Liệt kê tất cả các báo cáo đã được tạo. "
                        "Trả về danh sách các file báo cáo có trong thư mục reports/ "
                        "kèm thông tin về thời gian tạo và kích thước file."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                types.Tool(
                    name="analyze_product",
                    description=(
                        "Phân tích chi tiết một sản phẩm cụ thể trong một tháng. "
                        "Cung cấp thông tin về: tổng doanh thu, số lượng bán, "
                        "xu hướng theo ngày, phân bố theo vùng (nếu có)."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "month": {
                                "type": "number",
                                "description": "Tháng cần phân tích (1-12)",
                                "minimum": 1,
                                "maximum": 12
                            },
                            "year": {
                                "type": "number",
                                "description": "Năm cần phân tích",
                                "minimum": 2000,
                                "maximum": 2100
                            },
                            "product_name": {
                                "type": "string",
                                "description": "Tên sản phẩm cần phân tích"
                            }
                        },
                        "required": ["month", "year", "product_name"]
                    }
                ),
                types.Tool(
                    name="compare_months",
                    description=(
                        "So sánh kết quả kinh doanh giữa hai tháng. "
                        "Tính toán tỷ lệ tăng trưởng cho các metrics chính: "
                        "doanh thu, số đơn hàng, giá trị đơn trung bình, v.v."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "month1": {
                                "type": "number",
                                "description": "Tháng thứ nhất (1-12)",
                                "minimum": 1,
                                "maximum": 12
                            },
                            "year1": {
                                "type": "number",
                                "description": "Năm thứ nhất",
                                "minimum": 2000,
                                "maximum": 2100
                            },
                            "month2": {
                                "type": "number",
                                "description": "Tháng thứ hai (1-12)",
                                "minimum": 1,
                                "maximum": 12
                            },
                            "year2": {
                                "type": "number",
                                "description": "Năm thứ hai",
                                "minimum": 2000,
                                "maximum": 2100
                            }
                        },
                        "required": ["month1", "year1", "month2", "year2"]
                    }
                )
            ]

        @self.server.call_tool()
        async def handle_call_tool(
            name: str,
            arguments: dict | None
        ) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
            """
            Handle tool execution
            """
            try:
                if name == "create_sales_report":
                    return await self._create_sales_report(arguments or {})

                elif name == "list_available_reports":
                    return await self._list_available_reports()

                elif name == "analyze_product":
                    return await self._analyze_product(arguments or {})

                elif name == "compare_months":
                    return await self._compare_months(arguments or {})

                else:
                    raise ValueError(f"Unknown tool: {name}")

            except Exception as e:
                return [
                    types.TextContent(
                        type="text",
                        text=f"❌ Error: {str(e)}"
                    )
                ]

    async def _create_sales_report(self, args: Dict[str, Any]) -> list[types.TextContent]:
        """
        Tool: Tạo báo cáo bán hàng
        """
        month = int(args.get("month", 0))
        year = int(args.get("year", 0))

        if not (1 <= month <= 12):
            return [types.TextContent(
                type="text",
                text="❌ Tháng không hợp lệ. Vui lòng nhập từ 1-12."
            )]

        # Run agent
        result = self.agent.run(month, year)

        if result['success']:
            response = f"""✅ **Báo cáo đã được tạo thành công!**

📊 **Thông tin báo cáo:**
- **Kỳ báo cáo:** Tháng {month:02d}/{year}
- **File báo cáo:** {Path(result['report_path']).name}
- **Số biểu đồ:** {len(result['chart_paths'])} charts

💰 **Tóm tắt nhanh:**
- **Tổng doanh thu:** {result['analysis']['total_revenue']:,.0f} ₫
- **Tổng đơn hàng:** {result['analysis']['total_orders']:,}
- **Giá trị TB/đơn:** {result['analysis']['average_order_value']:,.0f} ₫

📁 **Vị trí file:** `{result['report_path']}`

🔍 Mở file báo cáo để xem chi tiết phân tích và biểu đồ!
"""
        else:
            response = f"❌ **Lỗi khi tạo báo cáo:**\n{result['message']}"

        return [types.TextContent(type="text", text=response)]

    async def _list_available_reports(self) -> list[types.TextContent]:
        """
        Tool: Liệt kê các báo cáo đã tạo
        """
        try:
            reports = list(self.reports_dir.glob("sales_report_*.md"))

            if not reports:
                return [types.TextContent(
                    type="text",
                    text="📂 Chưa có báo cáo nào được tạo."
                )]

            # Sort by modification time (newest first)
            reports.sort(key=lambda p: p.stat().st_mtime, reverse=True)

            response_lines = ["📊 **DANH SÁCH BÁO CÁO ĐÃ TẠO**\n"]

            for idx, report in enumerate(reports, 1):
                stat = report.stat()
                size_kb = stat.st_size / 1024

                # Parse filename to get month/year
                filename = report.stem  # sales_report_MM_YYYY
                parts = filename.split('_')
                if len(parts) >= 4:
                    month, year = parts[2], parts[3]
                    period = f"Tháng {month}/{year}"
                else:
                    period = "Unknown"

                from datetime import datetime
                modified = datetime.fromtimestamp(stat.st_mtime)

                response_lines.append(
                    f"{idx}. **{period}**\n"
                    f"   - File: `{report.name}`\n"
                    f"   - Kích thước: {size_kb:.1f} KB\n"
                    f"   - Tạo lúc: {modified.strftime('%d/%m/%Y %H:%M')}\n"
                )

            response_lines.append(f"\n✅ Tổng cộng: {len(reports)} báo cáo")

            return [types.TextContent(type="text", text="\n".join(response_lines))]

        except Exception as e:
            return [types.TextContent(
                type="text",
                text=f"❌ Lỗi khi liệt kê báo cáo: {str(e)}"
            )]

    async def _analyze_product(self, args: Dict[str, Any]) -> list[types.TextContent]:
        """
        Tool: Phân tích chi tiết một sản phẩm
        """
        month = int(args.get("month", 0))
        year = int(args.get("year", 0))
        product_name = args.get("product_name", "").strip()

        if not product_name:
            return [types.TextContent(
                type="text",
                text="❌ Vui lòng cung cấp tên sản phẩm."
            )]

        try:
            # Find and load data
            data_file = self.agent.find_sales_data(month, year)
            if not data_file:
                return [types.TextContent(
                    type="text",
                    text=f"❌ Không tìm thấy dữ liệu cho tháng {month}/{year}"
                )]

            df = self.agent.load_data(data_file)
            if df is None:
                return [types.TextContent(
                    type="text",
                    text="❌ Lỗi khi load dữ liệu"
                )]

            # Analyze
            from agents.sales_agent.tools import (
                detect_column_names,
                clean_data,
                add_calculated_columns,
                format_currency
            )

            column_mapping = self.agent.config['data']['column_mapping']
            column_map = detect_column_names(df, column_mapping)

            df_clean = clean_data(df, column_map)
            df_final = add_calculated_columns(df_clean, column_map)

            # Filter by product
            product_col = column_map['product']
            product_data = df_final[df_final[product_col].str.contains(product_name, case=False, na=False)]

            if len(product_data) == 0:
                available_products = df_final[product_col].unique().tolist()
                return [types.TextContent(
                    type="text",
                    text=f"❌ Không tìm thấy sản phẩm '{product_name}'\n\n"
                         f"Các sản phẩm có sẵn: {', '.join(available_products)}"
                )]

            # Calculate metrics
            total_revenue = product_data['revenue'].sum()
            total_quantity = product_data[column_map['quantity']].sum()
            num_orders = len(product_data)
            avg_price = product_data[column_map['unit_price']].mean()

            response = f"""🔍 **PHÂN TÍCH SẢN PHẨM: {product_name}**

📅 **Kỳ:** Tháng {month:02d}/{year}

💰 **Metrics:**
- **Tổng doanh thu:** {format_currency(total_revenue)}
- **Số lượng bán:** {total_quantity:,.0f}
- **Số đơn hàng:** {num_orders:,}
- **Giá trung bình:** {format_currency(avg_price)}

📊 **Tỷ trọng:**
- Chiếm {(total_revenue / df_final['revenue'].sum() * 100):.2f}% tổng doanh thu
"""

            # Revenue by region if available
            if 'region' in column_map:
                region_col = column_map['region']
                by_region = product_data.groupby(region_col)['revenue'].sum()

                response += "\n🗺️ **Doanh thu theo vùng:**\n"
                for region, revenue in by_region.sort_values(ascending=False).items():
                    response += f"- {region}: {format_currency(revenue)}\n"

            return [types.TextContent(type="text", text=response)]

        except Exception as e:
            return [types.TextContent(
                type="text",
                text=f"❌ Lỗi khi phân tích sản phẩm: {str(e)}"
            )]

    async def _compare_months(self, args: Dict[str, Any]) -> list[types.TextContent]:
        """
        Tool: So sánh hai tháng
        """
        month1 = int(args.get("month1", 0))
        year1 = int(args.get("year1", 0))
        month2 = int(args.get("month2", 0))
        year2 = int(args.get("year2", 0))

        try:
            # Load data for both months
            data_file1 = self.agent.find_sales_data(month1, year1)
            data_file2 = self.agent.find_sales_data(month2, year2)

            if not data_file1:
                return [types.TextContent(
                    type="text",
                    text=f"❌ Không tìm thấy dữ liệu cho tháng {month1}/{year1}"
                )]

            if not data_file2:
                return [types.TextContent(
                    type="text",
                    text=f"❌ Không tìm thấy dữ liệu cho tháng {month2}/{year2}"
                )]

            # Analyze both
            df1 = self.agent.load_data(data_file1)
            df2 = self.agent.load_data(data_file2)

            analysis1 = self.agent.analyze_data(df1, month1, year1)
            analysis2 = self.agent.analyze_data(df2, month2, year2)

            if not analysis1 or not analysis2:
                return [types.TextContent(
                    type="text",
                    text="❌ Lỗi khi phân tích dữ liệu"
                )]

            # Calculate growth rates
            from agents.sales_agent.tools import calculate_growth_rate, format_currency, format_percentage

            revenue_growth = calculate_growth_rate(analysis2['total_revenue'], analysis1['total_revenue'])
            orders_growth = calculate_growth_rate(analysis2['total_orders'], analysis1['total_orders'])
            aov_growth = calculate_growth_rate(analysis2['average_order_value'], analysis1['average_order_value'])

            response = f"""📊 **SO SÁNH HAI THÁNG**

📅 **Kỳ so sánh:**
- Tháng 1: {month1:02d}/{year1}
- Tháng 2: {month2:02d}/{year2}

💰 **Doanh thu:**
- Tháng {month1}/{year1}: {format_currency(analysis1['total_revenue'])}
- Tháng {month2}/{year2}: {format_currency(analysis2['total_revenue'])}
- Tăng trưởng: {format_percentage(revenue_growth)} {'📈' if revenue_growth > 0 else '📉'}

📦 **Số đơn hàng:**
- Tháng {month1}/{year1}: {analysis1['total_orders']:,}
- Tháng {month2}/{year2}: {analysis2['total_orders']:,}
- Tăng trưởng: {format_percentage(orders_growth)} {'📈' if orders_growth > 0 else '📉'}

💵 **Giá trị đơn trung bình:**
- Tháng {month1}/{year1}: {format_currency(analysis1['average_order_value'])}
- Tháng {month2}/{year2}: {format_currency(analysis2['average_order_value'])}
- Tăng trưởng: {format_percentage(aov_growth)} {'📈' if aov_growth > 0 else '📉'}

{'🎉 **Kết luận:** Tháng ' + f'{month2}/{year2}' + ' có kết quả tốt hơn!' if revenue_growth > 0 else '⚠️ **Kết luận:** Tháng ' + f'{month2}/{year2}' + ' có kết quả kém hơn.'}
"""

            return [types.TextContent(type="text", text=response)]

        except Exception as e:
            return [types.TextContent(
                type="text",
                text=f"❌ Lỗi khi so sánh: {str(e)}"
            )]

    async def run(self):
        """
        Start the MCP server
        """
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="sales-agent",
                    server_version="1.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={}
                    )
                )
            )


def main():
    """
    Main entry point
    """
    print("🚀 Starting Sales Agent MCP Server...")

    server = SalesAgentMCPServer()

    # Run the server
    asyncio.run(server.run())


if __name__ == "__main__":
    main()
