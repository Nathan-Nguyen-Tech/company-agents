"""
Test that unit field from inventory is captured and used in PO generation
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from agents.backoffice_kho_agent import BackOfficeKhoAgent

# Initialize agent
agent = BackOfficeKhoAgent()

print("=" * 80)
print("Testing Unit Field Capture and PO Generation")
print("=" * 80)
print()

# Step 1: Calculate VTTH
print("[1/4] Calculating VTTH for 10 customers, Bronze package...")
vtth_result = agent.calculate_vtth_requirements(10, 'basic')
print(f"✅ VTTH calculated: {len(vtth_result['items'])} items")
print()

# Step 2: Compare with inventory (uses Google Sheets)
print("[2/4] Comparing with inventory from Google Sheets...")
comparison_result = agent.compare_with_inventory(vtth_result['items'])
print(f"✅ Inventory comparison complete:")
print(f"   - Need purchase: {comparison_result['summary']['items_need_purchase']}")
print(f"   - Sufficient: {comparison_result['summary']['items_sufficient']}")
print()

# Step 3: Check unit field
print("[3/4] Checking unit field capture...")
if comparison_result['need_purchase']:
    sample_items = comparison_result['need_purchase'][:3]  # First 3 items
    print("Sample items with unit field:")
    for item in sample_items:
        unit = item.get('unit', '(MISSING)')
        print(f"   - {item['product_name']}")
        print(f"     Unit: {unit}")
        print(f"     Purchase: {item['purchase_large']} {item['large_unit']}")
    print()
else:
    print("⚠️ No items need purchase - cannot test unit field")
    print()

# Step 4: Generate PO
if comparison_result['need_purchase']:
    print("[4/4] Generating purchase order...")
    po_result = agent.generate_purchase_order(
        comparison_result['need_purchase'],
        vtth_result['context']
    )
    print(f"✅ Purchase Order Created: {po_result['purchase_order_id']}")
    if 'total_items' in po_result:
        print(f"   - Total items: {po_result['total_items']}")
    if 'total_quantity' in po_result:
        print(f"   - Total quantity: {po_result['total_quantity']}")
    if 'sheet_url' in po_result:
        print(f"   - View PO: {po_result['sheet_url']}")
    print()
    print("✅ Test complete! Please check the purchase order to verify:")
    print("   1. Columns D,E,F,G are correctly aligned")
    print("   2. Column D (Đặc điểm/Quy cách) contains unit from inventory")
else:
    print("[4/4] Skipping PO generation - no items need purchase")

print()
print("=" * 80)
