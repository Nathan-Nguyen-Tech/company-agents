"""
Verify Inventory Sheet Data
"""

import sys
import io

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from agents.backoffice_kho_agent.agent import BackOfficeKhoAgent

def main():
    print("=" * 80)
    print("VERIFY INVENTORY SHEET")
    print("=" * 80)

    try:
        print("\n[1/2] Loading inventory from Google Sheets...")
        agent = BackOfficeKhoAgent()
        df = agent._load_inventory_from_sheets()

        print(f"✅ Successfully loaded {len(df)} products from Google Sheets")

        print("\n[2/2] Sample data (first 10 items):")
        print("-" * 80)
        for idx, row in df.head(10).iterrows():
            print(f"{idx + 1:2d}. {row['product_name']:30s} | Qty: {row['quantity']:6.0f} | Unit: {row.get('unit', 'N/A')}")

        print("-" * 80)
        print(f"\n📊 Statistics:")
        print(f"   Total products: {len(df)}")
        print(f"   Total quantity: {df['quantity'].sum():.0f} items")
        print(f"   Average quantity: {df['quantity'].mean():.1f} items/product")
        print(f"   Min quantity: {df['quantity'].min():.0f}")
        print(f"   Max quantity: {df['quantity'].max():.0f}")

        print("\n✅ Verification PASSED!")
        print("   Sheet 'Inventory' is ready to use with BackOffice Kho Agent")

        return 0

    except Exception as e:
        print(f"\n❌ Verification FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
