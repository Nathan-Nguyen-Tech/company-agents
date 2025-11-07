"""
Helper functions cho Sales Agent
Cung cấp các utility functions để xử lý dữ liệu và formatting
"""

from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime


def format_currency(amount: float, symbol: str = "₫") -> str:
    """
    Format số tiền theo định dạng Việt Nam

    Args:
        amount: Số tiền cần format
        symbol: Ký hiệu tiền tệ (mặc định: ₫)

    Returns:
        String đã format với dấu phân cách và ký hiệu tiền tệ
    """
    return f"{amount:,.0f} {symbol}"


def format_percentage(value: float) -> str:
    """
    Format phần trăm với 2 chữ số thập phân

    Args:
        value: Giá trị phần trăm

    Returns:
        String đã format (ví dụ: "15.50%")
    """
    return f"{value:.2f}%"


def calculate_growth_rate(current: float, previous: float) -> float:
    """
    Tính tỷ lệ tăng trưởng giữa 2 giá trị

    Args:
        current: Giá trị hiện tại
        previous: Giá trị trước đó

    Returns:
        Tỷ lệ tăng trưởng (%) - có thể âm nếu giảm
    """
    if previous == 0:
        return 100.0 if current > 0 else 0.0

    return ((current - previous) / previous) * 100


def detect_column_names(df: pd.DataFrame, column_mapping: Dict[str, List[str]]) -> Dict[str, str]:
    """
    Tự động phát hiện tên cột trong DataFrame dựa trên mapping config

    Args:
        df: DataFrame cần phân tích
        column_mapping: Dictionary mapping từ tên chuẩn sang các tên có thể

    Returns:
        Dictionary mapping từ tên chuẩn sang tên cột thực tế trong df
    """
    detected_columns = {}
    df_columns_lower = [col.lower() for col in df.columns]

    for standard_name, possible_names in column_mapping.items():
        for possible_name in possible_names:
            if possible_name.lower() in df_columns_lower:
                # Tìm tên cột gốc (giữ nguyên case)
                idx = df_columns_lower.index(possible_name.lower())
                detected_columns[standard_name] = df.columns[idx]
                break

    return detected_columns


def validate_data(df: pd.DataFrame, required_columns: List[str]) -> tuple[bool, List[str]]:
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
    Làm sạch dữ liệu: xử lý missing values, chuyển đổi kiểu dữ liệu

    Args:
        df: DataFrame cần làm sạch
        column_map: Dictionary mapping tên cột chuẩn sang tên thực tế

    Returns:
        DataFrame đã được làm sạch
    """
    df_clean = df.copy()

    # Xử lý missing values
    df_clean = df_clean.dropna(subset=[
        column_map.get('date'),
        column_map.get('product'),
        column_map.get('quantity'),
        column_map.get('unit_price')
    ])

    # Chuyển đổi kiểu dữ liệu
    if 'date' in column_map:
        df_clean[column_map['date']] = pd.to_datetime(df_clean[column_map['date']], errors='coerce')

    if 'quantity' in column_map:
        df_clean[column_map['quantity']] = pd.to_numeric(df_clean[column_map['quantity']], errors='coerce')

    if 'unit_price' in column_map:
        df_clean[column_map['unit_price']] = pd.to_numeric(df_clean[column_map['unit_price']], errors='coerce')

    # Xóa các dòng có giá trị không hợp lệ sau khi convert
    df_clean = df_clean.dropna()

    return df_clean


def add_calculated_columns(df: pd.DataFrame, column_map: Dict[str, str]) -> pd.DataFrame:
    """
    Thêm các cột tính toán: revenue, day_of_week, week_number, etc.

    Args:
        df: DataFrame gốc
        column_map: Dictionary mapping tên cột

    Returns:
        DataFrame với các cột mới
    """
    df_calc = df.copy()

    # Tính revenue (doanh thu)
    if 'quantity' in column_map and 'unit_price' in column_map:
        df_calc['revenue'] = df_calc[column_map['quantity']] * df_calc[column_map['unit_price']]

    # Thêm các cột thời gian
    if 'date' in column_map:
        date_col = column_map['date']
        df_calc['day_of_week'] = df_calc[date_col].dt.day_name()
        df_calc['week_number'] = df_calc[date_col].dt.isocalendar().week
        df_calc['day'] = df_calc[date_col].dt.day

    return df_calc


def generate_insights(analysis: Dict[str, Any], previous_analysis: Optional[Dict[str, Any]] = None) -> List[str]:
    """
    Tạo insights tự động dựa trên dữ liệu phân tích

    Args:
        analysis: Dictionary chứa kết quả phân tích tháng hiện tại
        previous_analysis: Dictionary chứa kết quả phân tích tháng trước (optional)

    Returns:
        List các insights (strings)
    """
    insights = []

    # Insight về doanh thu
    total_revenue = analysis.get('total_revenue', 0)
    if total_revenue > 0:
        insights.append(f"💰 Tổng doanh thu đạt {format_currency(total_revenue)}")

    # Insight về tăng trưởng
    if previous_analysis:
        prev_revenue = previous_analysis.get('total_revenue', 0)
        if prev_revenue > 0:
            growth = calculate_growth_rate(total_revenue, prev_revenue)
            trend = "tăng" if growth > 0 else "giảm"
            insights.append(f"📈 Doanh thu {trend} {format_percentage(abs(growth))} so với tháng trước")

    # Insight về sản phẩm
    top_products = analysis.get('top_products', [])
    if top_products:
        top_product = top_products[0]
        insights.append(f"🏆 Sản phẩm bán chạy nhất: {top_product['product']}")

    # Insight về vùng
    revenue_by_region = analysis.get('revenue_by_region', {})
    if revenue_by_region:
        top_region = max(revenue_by_region.items(), key=lambda x: x[1])
        insights.append(f"🗺️ Vùng có doanh thu cao nhất: {top_region[0]}")

    # Insight về đơn hàng
    total_orders = analysis.get('total_orders', 0)
    avg_order_value = analysis.get('average_order_value', 0)
    if total_orders > 0 and avg_order_value > 0:
        insights.append(f"📦 {total_orders:,} đơn hàng với giá trị trung bình {format_currency(avg_order_value)}")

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
        'total_revenue': 'Tổng Doanh Thu',
        'total_orders': 'Tổng Số Đơn',
        'average_order_value': 'Giá Trị Đơn TB',
        'total_quantity': 'Tổng Số Lượng',
        'unique_customers': 'Số Khách Hàng',
    }

    for key, label in metric_labels.items():
        if key in metrics:
            value = metrics[key]
            if key in ['total_revenue', 'average_order_value']:
                formatted_value = format_currency(value)
            elif key in ['total_quantity']:
                formatted_value = f"{value:,.0f}"
            else:
                formatted_value = f"{int(value):,}"

            table += f"| {label} | {formatted_value} |\n"

    return table
