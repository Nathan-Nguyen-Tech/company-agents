"""
Import Inventory Data từ Excel vào Google Sheets

Script này giúp import dữ liệu tồn kho từ file Excel local vào Google Sheets sheet "Inventory"
"""

import sys
import io
import pandas as pd
import argparse

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from agents.backoffice_kho_agent.agent import BackOfficeKhoAgent
from agents.backoffice_kho_agent.tools import write_sheet_data

def main():
    parser = argparse.ArgumentParser(
        description='Import inventory data từ Excel vào Google Sheets',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ:
  # Import từ file Excel
  python import_inventory_to_sheets.py -f tonkho_clean.xlsx

  # Import và preview trước
  python import_inventory_to_sheets.py -f tonkho.xlsx --preview
        """
    )

    parser.add_argument('-f', '--file', type=str, required=True,
                        help='Đường dẫn file Excel inventory')
    parser.add_argument('--preview', action='store_true',
                        help='Preview data trước khi import')
    parser.add_argument('--clear', action='store_true',
                        help='Xóa dữ liệu cũ trước khi import')

    args = parser.parse_args()

    print("=" * 80)
    print("IMPORT INVENTORY TO GOOGLE SHEETS")
    print("=" * 80)

    # Step 1: Read Excel file
    print(f"\n[1/4] Đọc file Excel: {args.file}")
    try:
        df = pd.read_excel(args.file)
        print(f"✅ Đọc thành công: {len(df)} dòng")
    except Exception as e:
        print(f"❌ Lỗi đọc file: {e}")
        return 1

    # Step 2: Validate columns
    print("\n[2/4] Kiểm tra cấu trúc dữ liệu...")
    df.columns = [col.lower().strip() for col in df.columns]

    required_cols = ['product_name', 'quantity']
    missing_cols = [col for col in required_cols if col not in df.columns]

    if missing_cols:
        print(f"❌ File thiếu cột: {missing_cols}")
        print(f"   Các cột hiện có: {list(df.columns)}")
        return 1

    # Clean data
    df = df[df['product_name'].notna()]
    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
    df = df.dropna(subset=['quantity'])
    df['quantity'] = df['quantity'].apply(lambda x: max(0, x))

    print(f"✅ Dữ liệu hợp lệ: {len(df)} sản phẩm")

    # Step 3: Preview
    if args.preview:
        print("\n[3/4] Preview dữ liệu (10 dòng đầu):")
        print(df.head(10).to_string(index=False))

        response = input("\nTiếp tục import? (y/n): ")
        if response.lower() != 'y':
            print("Đã hủy import")
            return 0
    else:
        print(f"\n[3/4] Chuẩn bị import {len(df)} sản phẩm...")

    # Step 4: Import to Google Sheets
    print("\n[4/4] Import vào Google Sheets...")
    try:
        agent = BackOfficeKhoAgent()
        sheet_name = agent.config['google_sheets']['sheets']['inventory']

        # Prepare data for Google Sheets
        headers = ['product_name', 'quantity', 'unit', 'last_updated', 'notes']
        data = [headers]

        from datetime import datetime
        today = datetime.now().strftime('%Y-%m-%d')

        for _, row in df.iterrows():
            data.append([
                row['product_name'],
                float(row['quantity']),
                row.get('unit', ''),
                today,
                row.get('notes', '')
            ])

        # Write to Google Sheets
        write_sheet_data(
            agent.gs_client,
            agent.spreadsheet_id,
            sheet_name,
            data,
            'A1'  # Start from A1
        )

        print(f"✅ Import thành công vào sheet '{sheet_name}'!")
        print(f"   Số lượng: {len(df)} sản phẩm")
        print(f"   Link: https://docs.google.com/spreadsheets/d/{agent.spreadsheet_id}")

    except Exception as e:
        print(f"❌ Lỗi khi import: {e}")
        import traceback
        traceback.print_exc()
        return 1

    print("\n" + "=" * 80)
    print("✅ HOÀN THÀNH!")
    print("=" * 80)

    print("\n📝 Các bước tiếp theo:")
    print("1. Mở Google Sheets để xem dữ liệu")
    print("2. Kiểm tra tất cả sản phẩm đã được import đúng")
    print("3. Từ giờ có thể dùng Claude Desktop mà không cần cung cấp file path!")
    print("\nVí dụ sử dụng:")
    print('  "Tạo phiếu mua hàng cho 100 khách gói đồng"')
    print("  → Agent tự động đọc từ Google Sheets 'Inventory'")

    return 0

if __name__ == "__main__":
    sys.exit(main())
