"""
Setup Inventory Sheet on Google Sheets and Import Data

This script:
1. Creates "Inventory" sheet in Google Sheets (if not exists)
2. Imports data from tonkho_clean.xlsx
"""

import sys
import io
import pandas as pd
from datetime import datetime

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from agents.backoffice_kho_agent.agent import BackOfficeKhoAgent
from agents.backoffice_kho_agent.tools import write_sheet_data

def main():
    print("=" * 80)
    print("SETUP INVENTORY SHEET - GOOGLE SHEETS")
    print("=" * 80)

    # Step 1: Initialize agent
    print("\n[1/5] Initializing BackOffice Kho Agent...")
    try:
        agent = BackOfficeKhoAgent()
        print(f"✅ Agent initialized")
        print(f"   Spreadsheet ID: {agent.spreadsheet_id}")
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        return 1

    # Step 2: Create "Inventory" sheet if not exists
    print("\n[2/5] Creating 'Inventory' sheet...")
    try:
        sheet_name = agent.config['google_sheets']['sheets']['inventory']
        spreadsheet = agent.gs_client.open_by_key(agent.spreadsheet_id)

        # Check if sheet already exists
        try:
            worksheet = spreadsheet.worksheet(sheet_name)
            print(f"⚠️  Sheet '{sheet_name}' already exists - will overwrite data")
        except:
            # Create new sheet
            worksheet = spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=10)
            print(f"✅ Created sheet '{sheet_name}'")
    except Exception as e:
        print(f"❌ Failed to create sheet: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Step 3: Read sample data from tonkho_clean.xlsx
    print("\n[3/5] Reading sample data from tonkho_clean.xlsx...")
    try:
        df = pd.read_excel('tonkho_clean.xlsx')
        print(f"✅ Read {len(df)} rows from tonkho_clean.xlsx")

        # Normalize column names
        df.columns = [col.lower().strip() for col in df.columns]

        # Validate required columns
        required_cols = ['product_name', 'quantity']
        missing_cols = [col for col in required_cols if col not in df.columns]

        if missing_cols:
            print(f"❌ Missing required columns: {missing_cols}")
            print(f"   Available columns: {list(df.columns)}")
            return 1

        # Clean data
        df = df[df['product_name'].notna()]
        df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
        df = df.dropna(subset=['quantity'])
        df['quantity'] = df['quantity'].apply(lambda x: max(0, x))

        print(f"✅ Cleaned data: {len(df)} products")

    except FileNotFoundError:
        print("❌ File tonkho_clean.xlsx not found in current directory")
        print("   Please ensure the file exists in: d:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\")
        return 1
    except Exception as e:
        print(f"❌ Failed to read Excel file: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Step 4: Prepare data for Google Sheets
    print("\n[4/5] Preparing data for Google Sheets...")
    try:
        headers = ['product_name', 'quantity', 'unit', 'last_updated', 'notes']
        data = [headers]

        today = datetime.now().strftime('%Y-%m-%d')

        for _, row in df.iterrows():
            data.append([
                row['product_name'],
                float(row['quantity']),
                row.get('unit', ''),
                today,
                'Imported from tonkho_clean.xlsx'
            ])

        print(f"✅ Prepared {len(data) - 1} rows for import")

    except Exception as e:
        print(f"❌ Failed to prepare data: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Step 5: Write to Google Sheets
    print("\n[5/5] Writing to Google Sheets...")
    try:
        write_sheet_data(
            agent.gs_client,
            agent.spreadsheet_id,
            sheet_name,
            data,
            'A1'
        )

        print(f"✅ Successfully imported {len(data) - 1} products to '{sheet_name}' sheet!")
        print(f"\n📊 Summary:")
        print(f"   - Spreadsheet ID: {agent.spreadsheet_id}")
        print(f"   - Sheet name: {sheet_name}")
        print(f"   - Products imported: {len(data) - 1}")
        print(f"   - Last updated: {today}")
        print(f"\n🔗 Link to spreadsheet:")
        print(f"   https://docs.google.com/spreadsheets/d/{agent.spreadsheet_id}")

    except Exception as e:
        print(f"❌ Failed to write to Google Sheets: {e}")
        import traceback
        traceback.print_exc()
        return 1

    print("\n" + "=" * 80)
    print("✅ SETUP COMPLETE!")
    print("=" * 80)

    print("\n📝 Next steps:")
    print("1. Open Google Sheets to verify the data")
    print("2. Test with Claude Desktop:")
    print('   "Tạo phiếu mua hàng cho 100 khách gói đồng"')
    print("\n3. Or test with command line:")
    print("   python create_purchase_order.py -c 100 -p basic")
    print("\n✨ From now on, NO need to provide inventory file path!")

    return 0

if __name__ == "__main__":
    sys.exit(main())
