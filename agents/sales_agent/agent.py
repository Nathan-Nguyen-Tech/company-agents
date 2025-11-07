"""
Sales Report Agent - Core Implementation
Xử lý phân tích dữ liệu bán hàng và tạo báo cáo tự động
"""

import os
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns

# Import helper functions
from .tools import (
    format_currency,
    format_percentage,
    calculate_growth_rate,
    detect_column_names,
    validate_data,
    clean_data,
    add_calculated_columns,
    generate_insights,
    create_summary_table
)

# Set matplotlib backend để tránh lỗi threading
matplotlib.use('Agg')


class SalesReportAgent:
    """
    Agent tự động tạo báo cáo phân tích dữ liệu bán hàng

    Chức năng chính:
    - Tìm và load dữ liệu từ Excel/CSV
    - Phân tích doanh thu, sản phẩm, vùng
    - Tạo visualizations (charts)
    - Generate báo cáo Markdown hoàn chỉnh
    """

    def __init__(self, data_dir: str = "./data/sales", output_dir: str = "./reports"):
        """
        Khởi tạo Sales Report Agent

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

        print(f"✅ Sales Report Agent initialized")
        print(f"   Data directory: {self.data_dir.absolute()}")
        print(f"   Output directory: {self.output_dir.absolute()}")

    def find_sales_data(self, month: int, year: int) -> Optional[Path]:
        """
        Tìm file dữ liệu bán hàng theo tháng/năm

        Args:
            month: Tháng (1-12)
            year: Năm (YYYY)

        Returns:
            Path đến file nếu tìm thấy, None nếu không
        """
        file_patterns = self.config['data']['file_patterns']

        for pattern in file_patterns:
            # Format pattern với month và year
            filename = pattern.format(year=year, month=month)
            filepath = self.data_dir / filename

            if filepath.exists():
                print(f"✅ Found data file: {filepath.name}")
                return filepath

        # Không tìm thấy file nào
        print(f"❌ No data file found for {month}/{year}")
        print(f"   Looked for patterns: {file_patterns}")
        return None

    def load_data(self, file_path: Path) -> Optional[pd.DataFrame]:
        """
        Load dữ liệu từ Excel hoặc CSV

        Args:
            file_path: Path đến file dữ liệu

        Returns:
            DataFrame hoặc None nếu lỗi
        """
        try:
            if file_path.suffix.lower() == '.csv':
                df = pd.read_csv(file_path)
                print(f"✅ Loaded CSV file: {len(df)} rows")
            elif file_path.suffix.lower() in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
                print(f"✅ Loaded Excel file: {len(df)} rows")
            else:
                print(f"❌ Unsupported file format: {file_path.suffix}")
                return None

            return df

        except Exception as e:
            print(f"❌ Error loading file: {str(e)}")
            return None

    def analyze_data(self, df: pd.DataFrame, month: int, year: int) -> Optional[Dict[str, Any]]:
        """
        Phân tích dữ liệu bán hàng và tính toán các metrics

        Args:
            df: DataFrame chứa dữ liệu
            month: Tháng phân tích
            year: Năm phân tích

        Returns:
            Dictionary chứa kết quả phân tích
        """
        try:
            # Detect column names
            column_mapping = self.config['data']['column_mapping']
            column_map = detect_column_names(df, column_mapping)

            print(f"📊 Detected columns: {column_map}")

            # Validate required columns
            required = ['date', 'product', 'quantity', 'unit_price']
            is_valid, missing = validate_data(df, [column_map.get(col) for col in required if col in column_map])

            if not is_valid:
                print(f"❌ Missing required columns: {missing}")
                return None

            # Clean and prepare data
            df_clean = clean_data(df, column_map)
            df_final = add_calculated_columns(df_clean, column_map)

            print(f"✅ Data cleaned: {len(df_final)} valid rows")

            # Calculate metrics
            analysis = {
                'month': month,
                'year': year,
                'column_map': column_map,
                'data': df_final
            }

            # Basic metrics
            analysis['total_revenue'] = df_final['revenue'].sum()
            analysis['total_orders'] = len(df_final)
            analysis['average_order_value'] = df_final['revenue'].mean()
            analysis['total_quantity'] = df_final[column_map['quantity']].sum()

            # Unique customers (nếu có)
            if 'customer' in column_map:
                analysis['unique_customers'] = df_final[column_map['customer']].nunique()

            # Top products
            top_products_count = self.config['analysis']['top_products_count']
            product_col = column_map['product']

            product_revenue = df_final.groupby(product_col)['revenue'].sum().sort_values(ascending=False)
            product_quantity = df_final.groupby(product_col)[column_map['quantity']].sum()

            top_products = []
            for product, revenue in product_revenue.head(top_products_count).items():
                top_products.append({
                    'product': product,
                    'revenue': revenue,
                    'quantity': product_quantity[product],
                    'percentage': (revenue / analysis['total_revenue']) * 100
                })

            analysis['top_products'] = top_products

            # Revenue by region (nếu có)
            if 'region' in column_map:
                region_col = column_map['region']
                revenue_by_region = df_final.groupby(region_col)['revenue'].sum().to_dict()
                analysis['revenue_by_region'] = revenue_by_region

            # Daily trend
            date_col = column_map['date']
            daily_revenue = df_final.groupby(df_final[date_col].dt.date)['revenue'].sum()
            analysis['daily_revenue'] = daily_revenue

            print(f"✅ Analysis complete: {len(analysis)} metrics calculated")

            return analysis

        except Exception as e:
            print(f"❌ Error analyzing data: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

    def create_visualizations(self, analysis: Dict[str, Any], month: int, year: int) -> List[str]:
        """
        Tạo các biểu đồ visualization

        Args:
            analysis: Dictionary chứa kết quả phân tích
            month: Tháng
            year: Năm

        Returns:
            List các đường dẫn đến file chart
        """
        chart_paths = []

        try:
            # Set style
            plt.style.use('seaborn-v0_8-darkgrid')
            sns.set_palette("Set2")

            # 1. Top Products Bar Chart
            if 'top_products' in analysis:
                fig, ax = plt.subplots(figsize=(12, 6))

                products = [p['product'] for p in analysis['top_products']]
                revenues = [p['revenue'] for p in analysis['top_products']]

                bars = ax.bar(products, revenues)

                # Color gradient
                colors = plt.cm.viridis(range(len(products)))
                for bar, color in zip(bars, colors):
                    bar.set_color(color)

                ax.set_xlabel('Sản Phẩm', fontsize=12)
                ax.set_ylabel('Doanh Thu (₫)', fontsize=12)
                ax.set_title(f'Top {len(products)} Sản Phẩm Bán Chạy - Tháng {month}/{year}', fontsize=14, fontweight='bold')

                # Format y-axis
                ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))

                plt.xticks(rotation=45, ha='right')
                plt.tight_layout()

                chart_path = self.output_dir / f"top_products_{year}_{month:02d}.png"
                plt.savefig(chart_path, dpi=300, bbox_inches='tight')
                plt.close()

                chart_paths.append(str(chart_path))
                print(f"✅ Created chart: {chart_path.name}")

            # 2. Daily Revenue Trend Line Chart
            if 'daily_revenue' in analysis:
                fig, ax = plt.subplots(figsize=(14, 6))

                daily_revenue = analysis['daily_revenue']
                ax.plot(daily_revenue.index, daily_revenue.values, marker='o', linewidth=2, markersize=6)

                ax.set_xlabel('Ngày', fontsize=12)
                ax.set_ylabel('Doanh Thu (₫)', fontsize=12)
                ax.set_title(f'Xu Hướng Doanh Thu Theo Ngày - Tháng {month}/{year}', fontsize=14, fontweight='bold')

                # Format y-axis
                ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))

                # Add grid
                ax.grid(True, alpha=0.3)

                plt.xticks(rotation=45, ha='right')
                plt.tight_layout()

                chart_path = self.output_dir / f"revenue_trend_{year}_{month:02d}.png"
                plt.savefig(chart_path, dpi=300, bbox_inches='tight')
                plt.close()

                chart_paths.append(str(chart_path))
                print(f"✅ Created chart: {chart_path.name}")

            # 3. Revenue by Region Pie Chart
            if 'revenue_by_region' in analysis:
                fig, ax = plt.subplots(figsize=(10, 8))

                regions = list(analysis['revenue_by_region'].keys())
                revenues = list(analysis['revenue_by_region'].values())

                # Create pie chart
                wedges, texts, autotexts = ax.pie(
                    revenues,
                    labels=regions,
                    autopct='%1.1f%%',
                    startangle=90,
                    textprops={'fontsize': 11}
                )

                # Make percentage text bold
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')

                ax.set_title(f'Doanh Thu Theo Vùng - Tháng {month}/{year}', fontsize=14, fontweight='bold')

                plt.tight_layout()

                chart_path = self.output_dir / f"revenue_by_region_{year}_{month:02d}.png"
                plt.savefig(chart_path, dpi=300, bbox_inches='tight')
                plt.close()

                chart_paths.append(str(chart_path))
                print(f"✅ Created chart: {chart_path.name}")

            return chart_paths

        except Exception as e:
            print(f"❌ Error creating visualizations: {str(e)}")
            import traceback
            traceback.print_exc()
            return chart_paths

    def generate_report(
        self,
        analysis: Dict[str, Any],
        chart_paths: List[str],
        month: int,
        year: int,
        previous_analysis: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """
        Tạo báo cáo Markdown hoàn chỉnh

        Args:
            analysis: Dictionary chứa kết quả phân tích
            chart_paths: List đường dẫn đến charts
            month: Tháng
            year: Năm
            previous_analysis: Phân tích tháng trước (optional)

        Returns:
            Path đến file báo cáo
        """
        try:
            report_lines = []

            # Header
            report_lines.append(f"# 📊 BÁO CÁO BÁN HÀNG - THÁNG {month:02d}/{year}\n")
            report_lines.append(f"**Ngày tạo:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
            report_lines.append(f"**Người tạo:** Sales Report Agent v{self.config['agent']['version']}\n")
            report_lines.append("---\n")

            # Executive Summary
            report_lines.append("## 📝 TÓM TẮT ĐIỀU HÀNH\n")
            insights = generate_insights(analysis, previous_analysis)
            for insight in insights:
                report_lines.append(f"- {insight}\n")
            report_lines.append("\n")

            # Key Metrics Table
            report_lines.append("## 📈 CHỈ SỐ CHÍNH\n")
            metrics_table = create_summary_table(analysis)
            report_lines.append(metrics_table)
            report_lines.append("\n")

            # Top Products
            if 'top_products' in analysis:
                report_lines.append("## 🏆 SẢN PHẨM BÁN CHẠY\n")
                report_lines.append("| #  | Sản Phẩm | Doanh Thu | Số Lượng | % Tổng DT |\n")
                report_lines.append("|----|----------|-----------|----------|----------|\n")

                for idx, product in enumerate(analysis['top_products'], 1):
                    report_lines.append(
                        f"| {idx} | {product['product']} | "
                        f"{format_currency(product['revenue'])} | "
                        f"{product['quantity']:,.0f} | "
                        f"{format_percentage(product['percentage'])} |\n"
                    )

                report_lines.append("\n")

                # Add chart
                top_products_chart = next((p for p in chart_paths if 'top_products' in p), None)
                if top_products_chart:
                    report_lines.append(f"![Top Products]({Path(top_products_chart).name})\n\n")

            # Regional Analysis
            if 'revenue_by_region' in analysis:
                report_lines.append("## 🗺️ PHÂN TÍCH THEO VÙNG\n")
                report_lines.append("| Vùng | Doanh Thu | % Tổng |\n")
                report_lines.append("|------|-----------|--------|\n")

                total_revenue = analysis['total_revenue']
                for region, revenue in sorted(
                    analysis['revenue_by_region'].items(),
                    key=lambda x: x[1],
                    reverse=True
                ):
                    percentage = (revenue / total_revenue) * 100
                    report_lines.append(
                        f"| {region} | {format_currency(revenue)} | "
                        f"{format_percentage(percentage)} |\n"
                    )

                report_lines.append("\n")

                # Add chart
                region_chart = next((p for p in chart_paths if 'region' in p), None)
                if region_chart:
                    report_lines.append(f"![Revenue by Region]({Path(region_chart).name})\n\n")

            # Trend Analysis
            if 'daily_revenue' in analysis:
                report_lines.append("## 📉 XU HƯỚNG THEO NGÀY\n")

                daily_revenue = analysis['daily_revenue']
                avg_daily = daily_revenue.mean()
                max_day = daily_revenue.idxmax()
                max_revenue = daily_revenue.max()
                min_day = daily_revenue.idxmin()
                min_revenue = daily_revenue.min()

                report_lines.append(f"- **Doanh thu trung bình/ngày:** {format_currency(avg_daily)}\n")
                report_lines.append(f"- **Ngày cao nhất:** {max_day.strftime('%d/%m/%Y')} - {format_currency(max_revenue)}\n")
                report_lines.append(f"- **Ngày thấp nhất:** {min_day.strftime('%d/%m/%Y')} - {format_currency(min_revenue)}\n")
                report_lines.append("\n")

                # Add chart
                trend_chart = next((p for p in chart_paths if 'trend' in p), None)
                if trend_chart:
                    report_lines.append(f"![Revenue Trend]({Path(trend_chart).name})\n\n")

            # Growth Comparison
            if previous_analysis:
                report_lines.append("## 📊 SO SÁNH VỚI THÁNG TRƯỚC\n")

                current_revenue = analysis['total_revenue']
                prev_revenue = previous_analysis['total_revenue']
                revenue_growth = calculate_growth_rate(current_revenue, prev_revenue)

                current_orders = analysis['total_orders']
                prev_orders = previous_analysis['total_orders']
                orders_growth = calculate_growth_rate(current_orders, prev_orders)

                report_lines.append("| Chỉ Số | Tháng Trước | Tháng Này | Tăng Trưởng |\n")
                report_lines.append("|--------|-------------|-----------|-------------|\n")
                report_lines.append(
                    f"| Doanh Thu | {format_currency(prev_revenue)} | "
                    f"{format_currency(current_revenue)} | "
                    f"{format_percentage(revenue_growth)} |\n"
                )
                report_lines.append(
                    f"| Số Đơn | {prev_orders:,} | {current_orders:,} | "
                    f"{format_percentage(orders_growth)} |\n"
                )
                report_lines.append("\n")

            # Insights & Recommendations
            report_lines.append("## 💡 NHẬN XÉT & KHUYẾN NGHỊ\n")
            report_lines.append("### Điểm Mạnh\n")
            if 'top_products' in analysis and len(analysis['top_products']) > 0:
                top_product = analysis['top_products'][0]
                report_lines.append(
                    f"- Sản phẩm **{top_product['product']}** đang rất được ưa chuộng, "
                    f"chiếm {format_percentage(top_product['percentage'])} tổng doanh thu\n"
                )

            if 'revenue_by_region' in analysis:
                top_region = max(analysis['revenue_by_region'].items(), key=lambda x: x[1])[0]
                report_lines.append(f"- Vùng **{top_region}** đang có hiệu suất kinh doanh tốt nhất\n")

            report_lines.append("\n### Cơ Hội Cải Thiện\n")

            if 'revenue_by_region' in analysis and len(analysis['revenue_by_region']) > 1:
                bottom_region = min(analysis['revenue_by_region'].items(), key=lambda x: x[1])[0]
                report_lines.append(f"- Cần tăng cường marketing và bán hàng tại vùng **{bottom_region}**\n")

            report_lines.append("- Phân tích sâu hơn về nhu cầu khách hàng để tối ưu sản phẩm\n")
            report_lines.append("- Xem xét các chương trình khuyến mãi cho các sản phẩm có doanh số thấp\n")

            report_lines.append("\n---\n")
            report_lines.append("*Báo cáo này được tạo tự động bởi Sales Report Agent*\n")

            # Write to file
            report_path = self.output_dir / f"sales_report_{month:02d}_{year}.md"
            with open(report_path, 'w', encoding='utf-8') as f:
                f.writelines(report_lines)

            print(f"✅ Report generated: {report_path.name}")

            return str(report_path)

        except Exception as e:
            print(f"❌ Error generating report: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

    def run(self, month: int, year: int) -> Dict[str, Any]:
        """
        Main orchestration method - chạy toàn bộ quy trình tạo báo cáo

        Args:
            month: Tháng cần phân tích (1-12)
            year: Năm cần phân tích

        Returns:
            Dictionary chứa kết quả và đường dẫn các file
        """
        print(f"\n{'='*60}")
        print(f"🚀 Starting Sales Report Generation")
        print(f"   Period: {month:02d}/{year}")
        print(f"{'='*60}\n")

        result = {
            'success': False,
            'month': month,
            'year': year,
            'message': ''
        }

        try:
            # Step 1: Find data file
            data_file = self.find_sales_data(month, year)
            if not data_file:
                result['message'] = f"Không tìm thấy file dữ liệu cho tháng {month}/{year}"
                return result

            # Step 2: Load data
            df = self.load_data(data_file)
            if df is None:
                result['message'] = "Lỗi khi load dữ liệu"
                return result

            # Step 3: Analyze data
            analysis = self.analyze_data(df, month, year)
            if not analysis:
                result['message'] = "Lỗi khi phân tích dữ liệu"
                return result

            # Step 4: Create visualizations
            chart_paths = self.create_visualizations(analysis, month, year)

            # Step 5: Try to load previous month data for comparison
            prev_month = month - 1 if month > 1 else 12
            prev_year = year if month > 1 else year - 1

            previous_analysis = None
            prev_data_file = self.find_sales_data(prev_month, prev_year)
            if prev_data_file:
                prev_df = self.load_data(prev_data_file)
                if prev_df is not None:
                    previous_analysis = self.analyze_data(prev_df, prev_month, prev_year)
                    print(f"✅ Loaded previous month data for comparison")

            # Step 6: Generate report
            report_path = self.generate_report(analysis, chart_paths, month, year, previous_analysis)
            if not report_path:
                result['message'] = "Lỗi khi tạo báo cáo"
                return result

            # Success!
            result['success'] = True
            result['report_path'] = report_path
            result['chart_paths'] = chart_paths
            result['analysis'] = {
                'total_revenue': analysis['total_revenue'],
                'total_orders': analysis['total_orders'],
                'average_order_value': analysis['average_order_value']
            }
            result['message'] = "Báo cáo đã được tạo thành công!"

            print(f"\n{'='*60}")
            print(f"✅ Report Generation Complete!")
            print(f"   Report: {Path(report_path).name}")
            print(f"   Charts: {len(chart_paths)} files")
            print(f"{'='*60}\n")

            return result

        except Exception as e:
            result['message'] = f"Lỗi không xác định: {str(e)}"
            print(f"\n❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return result
