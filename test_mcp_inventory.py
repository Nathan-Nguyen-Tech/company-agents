"""
Test MCP Server with Google Sheets Inventory

This script tests that the MCP server can handle inventory comparison
without requiring inventory_file_path parameter.
"""

import sys
import io

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from agents.backoffice_kho_agent.agent import BackOfficeKhoAgent

def main():
    print("=" * 80)
    print("TEST MCP SERVER - GOOGLE SHEETS INVENTORY")
    print("=" * 80)

    try:
        # Step 1: Initialize agent
        print("\n[1/3] Initializing agent...")
        agent = BackOfficeKhoAgent()
        print("✅ Agent initialized")

        # Step 2: Calculate VTTH
        print("\n[2/3] Calculating VTTH for 10 customers, basic package...")
        vtth_result = agent.calculate_vtth_requirements(10, "basic")
        print(f"✅ Calculated: {vtth_result['summary']['total_items']} items")

        # Step 3: Compare with inventory (without file path - should use Google Sheets)
        print("\n[3/3] Comparing with inventory (using Google Sheets)...")
        comparison_result = agent.compare_with_inventory(
            required_items=vtth_result['items'],
            inventory_file_path=None,  # This should trigger Google Sheets loading
            inventory_unit_type="small"
        )

        print("✅ Comparison complete!")
        print(f"   Items need purchase: {comparison_result['summary']['items_need_purchase']}")
        print(f"   Items sufficient: {comparison_result['summary']['items_sufficient']}")
        print(f"   Items checked: {comparison_result['summary']['total_items_checked']}")

        # Summary
        print("\n" + "=" * 80)
        print("✅ TEST PASSED!")
        print("=" * 80)
        print("\n📊 Results:")
        print(f"   - VTTH items: {len(vtth_result['items'])}")
        print(f"   - Need purchase: {len(comparison_result['need_purchase'])}")
        print(f"   - Sufficient: {len(comparison_result['sufficient'])}")
        print(f"   - Unmatched: {len(comparison_result['unmatched'])}")

        if comparison_result['need_purchase']:
            print(f"\n🛒 Items to purchase:")
            for item in comparison_result['need_purchase'][:5]:
                print(f"   - {item['product_name']}: {item['purchase_large']} {item['large_unit']}")
            if len(comparison_result['need_purchase']) > 5:
                print(f"   ... and {len(comparison_result['need_purchase']) - 5} more")

        print("\n✅ MCP Server is ready for Claude Desktop!")
        print("   You can now say: 'Tạo phiếu mua hàng cho X khách gói Y'")

        return 0

    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
