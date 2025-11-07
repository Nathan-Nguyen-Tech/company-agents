"""
Script để tạo sample data cho testing
Tạo dữ liệu bán hàng giả lập cho 2 tháng: 10/2024 và 11/2024
"""

import pandas as pd
import random
from datetime import datetime, timedelta

# Seed để reproducible
random.seed(42)


def generate_sample_data(year: int, month: int, num_days: int = 30) -> pd.DataFrame:
    """
    Generate sample sales data cho một tháng

    Args:
        year: Năm
        month: Tháng
        num_days: Số ngày trong tháng

    Returns:
        DataFrame với dữ liệu bán hàng
    """

    products = [
        ("Laptop Dell XPS 13", 25000000, 28000000),
        ("Laptop HP Pavilion", 18000000, 22000000),
        ("Laptop Asus ROG", 35000000, 40000000),
        ("iPhone 15 Pro", 28000000, 32000000),
        ("Samsung Galaxy S24", 22000000, 26000000),
        ("iPad Pro 11", 20000000, 24000000),
        ("MacBook Air M2", 30000000, 35000000),
        ("Monitor LG 27\"", 6000000, 8000000),
        ("Keyboard Mechanical", 2000000, 3500000),
        ("Mouse Gaming", 1500000, 2500000),
    ]

    regions = ["North", "South", "Central"]

    data = []
    customer_id = 1000

    for day in range(1, num_days + 1):
        # Random số đơn hàng mỗi ngày (5-15 đơn)
        num_orders = random.randint(5, 15)

        for _ in range(num_orders):
            # Random product
            product_name, min_price, max_price = random.choice(products)

            # Random quantity (thường là 1-3 cho điện tử)
            quantity = random.choices([1, 2, 3], weights=[70, 20, 10])[0]

            # Random price trong range
            unit_price = random.randint(int(min_price), int(max_price))

            # Random region
            region = random.choice(regions)

            # Create date
            date = datetime(year, month, day)

            # Create order
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'product': product_name,
                'quantity': quantity,
                'unit_price': unit_price,
                'customer_id': f"C{customer_id:04d}",
                'region': region
            })

            customer_id += 1

    df = pd.DataFrame(data)

    print(f"[OK] Generated {len(df)} sales records for {month:02d}/{year}")
    print(f"   Total revenue: {(df['quantity'] * df['unit_price']).sum():,.0f} VND")
    print(f"   Date range: {df['date'].min()} to {df['date'].max()}")

    return df


def main():
    """
    Tạo sample data cho 2 tháng
    """
    print("[START] Creating sample sales data...\n")

    # Tháng 10/2024
    df_oct = generate_sample_data(2024, 10, 31)
    df_oct.to_excel('sales_2024_10.xlsx', index=False)
    print(f"   Saved: sales_2024_10.xlsx\n")

    # Tháng 11/2024
    df_nov = generate_sample_data(2024, 11, 30)
    df_nov.to_excel('sales_2024_11.xlsx', index=False)
    print(f"   Saved: sales_2024_11.xlsx\n")

    # Tạo thêm CSV format cho tháng 11
    df_nov.to_csv('sales_2024_11.csv', index=False)
    print(f"   Saved: sales_2024_11.csv\n")

    print("[OK] Sample data creation complete!")
    print("\n[SUMMARY]:")
    print(f"   - sales_2024_10.xlsx: {len(df_oct)} records")
    print(f"   - sales_2024_11.xlsx: {len(df_nov)} records")
    print(f"   - sales_2024_11.csv: {len(df_nov)} records")

    print("\n[TIP] Run the agent with: python test_agent.py")


if __name__ == "__main__":
    main()
