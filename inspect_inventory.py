"""
Inspect inventory file structure
"""

import sys
import io

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import pandas as pd

# Read inventory file
inventory_path = r'c:\Users\nguye\Downloads\Tong_hop_ton_kho (1).xlsx'

print("=" * 80)
print("Inventory File Inspection")
print("=" * 80)

try:
    df = pd.read_excel(inventory_path)

    print(f"\n✅ File loaded successfully")
    print(f"   Rows: {len(df)}")
    print(f"   Columns: {len(df.columns)}")

    print(f"\n📋 Column Names:")
    for i, col in enumerate(df.columns, 1):
        print(f"   {i}. {col}")

    print(f"\n📊 First 10 rows:")
    print(df.head(10).to_string())

    print(f"\n💾 Data types:")
    print(df.dtypes)

    print(f"\n🔍 Sample values from key columns:")
    if len(df.columns) >= 2:
        print(f"\nFirst column (likely product name):")
        print(df.iloc[:5, 0].tolist())

        print(f"\nSecond column (likely quantity):")
        print(df.iloc[:5, 1].tolist())

except Exception as e:
    print(f"❌ Error loading file: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
