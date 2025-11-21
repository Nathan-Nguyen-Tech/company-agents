"""
BackOffice Kho Agent MCP Server

MCP server providing automated purchasing assistant tools for medical laboratory.

This server exposes a single unified tool that handles:
- VTTH (medical supplies) calculation
- Chemical calculation with QC/Calibration
- Inventory comparison
- Purchase order generation
- Purchase order listing

Usage:
    python mcp_servers/backoffice_kho_agent_server.py
"""

import sys
import os
import logging
import json
from typing import Any, Dict, Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server.fastmcp import FastMCP
from agents.backoffice_kho_agent import BackOfficeKhoAgent
from agents.backoffice_kho_agent.tools import create_markdown_table, create_summary_stats

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize MCP server
mcp = FastMCP("BackOffice Kho Agent")

# Initialize agent (lazy loading)
_agent_instance: Optional[BackOfficeKhoAgent] = None


def get_agent() -> BackOfficeKhoAgent:
    """Get or create agent instance (lazy loading)."""
    global _agent_instance
    if _agent_instance is None:
        logger.info("Initializing BackOffice Kho Agent...")
        _agent_instance = BackOfficeKhoAgent()
    return _agent_instance


@mcp.tool()
def process_warehouse_request(
    workflow: str,
    num_customers: Optional[int] = None,
    service_package: Optional[str] = None,
    include_qc_calib_supplements: bool = False,
    required_items_json: Optional[Any] = None,
    items_to_purchase_json: Optional[Any] = None,
    inventory_unit_type: str = "small",
    requester_name: Optional[str] = None,
    department: Optional[str] = None,
    limit: int = 10
) -> str:
    """
    Process warehouse purchasing requests for medical laboratory.

    This unified tool handles all purchasing workflows:
    1. create_purchase_order - ONE-STEP: Calculate VTTH, compare inventory, generate PO (RECOMMENDED)
    2. calculate_vtth - Calculate medical supplies requirements only
    3. calculate_chemicals - Calculate chemical requirements with QC/CALIB only
    4. compare_inventory - Compare requirements with current inventory (from Google Sheets)
    5. generate_po - Generate purchase order from comparison results
    6. list_po - List recent purchase orders

    Args:
        workflow: Workflow to execute. Options:
            - "create_purchase_order": ONE-STEP - Create full PO for VTTH (RECOMMENDED for users)
            - "calculate_vtth": Calculate VTTH (medical supplies) only
            - "calculate_chemicals": Calculate chemicals with QC/CALIB only
            - "compare_inventory": Compare with inventory from Google Sheets
            - "generate_po": Generate purchase order from comparison results
            - "list_po": List purchase orders

        num_customers: Number of customers to service (for calculate_vtth, calculate_chemicals)
        service_package: Service package type - "gold", "basic", or "silver" (for calculate_vtth, calculate_chemicals)
        include_qc_calib_supplements: Include QC/CALIB supplement items (for calculate_chemicals)
        required_items_json: Required items from calculate workflow - can be JSON string or list/dict (for compare_inventory)
        items_to_purchase_json: Items to purchase from compare - can be JSON string or list/dict (for generate_po)
        inventory_unit_type: Unit type in inventory - "small" (default) or "large" (for compare_inventory)
        requester_name: Name of person requesting purchase (for generate_po)
        department: Department name (for generate_po)
        limit: Maximum number of orders to list (for list_po)

    Returns:
        Formatted report as string

    Examples:
        1. Create Purchase Order (ONE-STEP - RECOMMENDED):
           workflow="create_purchase_order", num_customers=300, service_package="gold"

           This automatically:
           - Calculates VTTH requirements
           - Loads inventory from Google Sheets
           - Compares and identifies items to purchase
           - Generates purchase order
           - Returns PO ID and link

        2. Calculate VTTH only:
           workflow="calculate_vtth", num_customers=300, service_package="gold"

        3. Calculate chemicals only:
           workflow="calculate_chemicals", num_customers=300, service_package="gold", include_qc_calib_supplements=True

        4. Compare inventory (manual step):
           workflow="compare_inventory", required_items_json='[...]'

        5. Generate PO (manual step):
           workflow="generate_po", items_to_purchase_json='[...]', requester_name="John Doe"

        6. List POs:
           workflow="list_po", limit=10
    """
    try:
        agent = get_agent()

        # Route to appropriate workflow
        if workflow == "create_purchase_order":
            return _handle_create_purchase_order(agent, num_customers, service_package, requester_name, department, inventory_unit_type)

        elif workflow == "calculate_vtth":
            return _handle_calculate_vtth(agent, num_customers, service_package)

        elif workflow == "calculate_chemicals":
            return _handle_calculate_chemicals(agent, num_customers, service_package, include_qc_calib_supplements)

        elif workflow == "compare_inventory":
            return _handle_compare_inventory(agent, required_items_json, inventory_unit_type)

        elif workflow == "generate_po":
            return _handle_generate_po(agent, items_to_purchase_json, requester_name, department)

        elif workflow == "list_po":
            return _handle_list_po(agent, limit)

        else:
            return f"❌ Invalid workflow: {workflow}\n\nValid options:\n- create_purchase_order (RECOMMENDED)\n- calculate_vtth\n- calculate_chemicals\n- compare_inventory\n- generate_po\n- list_po"

    except Exception as e:
        logger.error(f"Error processing warehouse request: {e}", exc_info=True)
        return f"❌ **Error**\n\n{str(e)}\n\nPlease check your inputs and try again."


# ============================================================================
# WORKFLOW HANDLERS
# ============================================================================

def _handle_create_purchase_order(
    agent: BackOfficeKhoAgent,
    num_customers: Optional[int],
    service_package: Optional[str],
    requester_name: Optional[str],
    department: Optional[str],
    inventory_unit_type: str = "small"
) -> str:
    """
    Handle full purchase order creation workflow (ONE-STEP).

    This is the RECOMMENDED workflow for users. It automatically:
    1. Calculates VTTH requirements
    2. Loads inventory from Google Sheets
    3. Compares requirements with inventory
    4. Generates purchase order if items need purchasing
    """
    if num_customers is None or service_package is None:
        return "❌ Missing required parameters: num_customers and service_package"

    logger.info(f"Creating purchase order for {num_customers} customers, package: {service_package}")

    try:
        # Step 1: Calculate VTTH
        logger.info("Step 1/3: Calculating VTTH requirements...")
        vtth_result = agent.calculate_vtth_requirements(num_customers, service_package)

        # Step 2: Compare with inventory
        logger.info("Step 2/3: Comparing with inventory from Google Sheets...")
        comparison_result = agent.compare_with_inventory(vtth_result['items'], inventory_unit_type)

        # Step 3: Generate PO if needed
        if comparison_result['need_purchase']:
            logger.info(f"Step 3/3: Generating purchase order for {len(comparison_result['need_purchase'])} items...")
            po_result = agent.generate_purchase_order(
                comparison_result['need_purchase'],
                vtth_result['context'],
                requester_name,
                department
            )

            # Format output
            output = []
            output.append("# ✅ Purchase Order Created Successfully")
            output.append("")
            output.append(f"**Purchase Order ID:** {po_result['purchase_order_id']}")
            output.append(f"**Date:** {po_result['summary']['date']}")
            output.append(f"**Requester:** {po_result['summary']['requester']}")
            output.append(f"**Department:** {po_result['summary']['department']}")
            output.append("")
            output.append("## Summary")
            output.append(f"- **Customers:** {num_customers}")
            output.append(f"- **Service Package:** {vtth_result['context']['package_name']}")
            output.append(f"- **Items to Purchase:** {po_result['summary']['total_items']}")
            output.append(f"- **Total Quantity:** {po_result['summary']['total_quantity']} units")
            output.append("")
            output.append(f"🔗 **View Purchase Order:** {po_result['purchase_order_url']}")
            output.append("")
            output.append("---")
            output.append("**Workflow Completed:**")
            output.append(f"1. ✅ Calculated VTTH: {vtth_result['summary']['total_items']} items required")
            output.append(f"2. ✅ Loaded inventory: {comparison_result['summary']['total_items_checked']} items checked")
            output.append(f"3. ✅ Generated PO: {po_result['purchase_order_id']}")

            return "\n".join(output)
        else:
            # No purchase needed
            output = []
            output.append("# ✅ No Purchase Order Needed")
            output.append("")
            output.append(f"**Customers:** {num_customers}")
            output.append(f"**Service Package:** {vtth_result['context']['package_name']}")
            output.append("")
            output.append("## Result")
            output.append("All required items have **sufficient stock** in inventory!")
            output.append("")
            output.append("### Details")
            output.append(f"- **VTTH Items:** {vtth_result['summary']['total_items']}")
            output.append(f"- **Items Sufficient:** {comparison_result['summary']['items_sufficient']}")
            output.append(f"- **Items Need Purchase:** 0")
            output.append("")
            output.append("**No action needed** - your inventory is ready for this order.")

            return "\n".join(output)

    except Exception as e:
        logger.error(f"Error in create_purchase_order workflow: {e}", exc_info=True)
        return f"❌ **Error Creating Purchase Order**\n\n{str(e)}\n\n" + \
               "Please check:\n" + \
               "1. Service package is valid: gold, basic, or silver\n" + \
               "2. Google Sheets 'Inventory' sheet exists and has data\n" + \
               "3. All required sheets are accessible"

def _handle_calculate_vtth(
    agent: BackOfficeKhoAgent,
    num_customers: Optional[int],
    service_package: Optional[str]
) -> str:
    """Handle VTTH calculation workflow."""
    if num_customers is None or service_package is None:
        return "❌ Missing required parameters: num_customers and service_package"

    logger.info(f"Calculating VTTH for {num_customers} customers, package: {service_package}")

    result = agent.calculate_vtth_requirements(num_customers, service_package)

    # Format output
    output = []
    output.append("# VTTH (Medical Supplies) Requirements")
    output.append("")
    output.append(f"**Customers:** {result['context']['num_customers']}")
    output.append(f"**Service Package:** {result['context']['package_name']}")
    output.append("")

    # Summary
    output.append(create_summary_stats(result['summary']))
    output.append("")

    # Items table
    if result['items']:
        headers = ["#", "Product Name", "Consumption", "Purchase", "Unit"]
        rows = []
        for i, item in enumerate(result['items'][:50], 1):  # Limit to 50 for display
            rows.append([
                i,
                item['product_name'],
                f"{item['consumption_small']:.0f} units",
                item['purchase_large'],
                item['large_unit']
            ])

        output.append("## Items Required")
        output.append("")
        output.append(create_markdown_table(headers, rows, ['left', 'left', 'right', 'right', 'left']))

        if len(result['items']) > 50:
            output.append(f"\n*Showing first 50 of {len(result['items'])} items*")
    else:
        output.append("No items required for this package.")

    output.append("")
    output.append("---")
    output.append("**Next steps:**")
    output.append("1. Compare with inventory: Use workflow='compare_inventory' (will automatically read from Google Sheets 'Inventory')")
    output.append("2. Generate purchase order: Use workflow='generate_po' for items that need purchasing")

    return "\n".join(output)


def _handle_calculate_chemicals(
    agent: BackOfficeKhoAgent,
    num_customers: Optional[int],
    service_package: Optional[str],
    include_qc_calib_supplements: bool
) -> str:
    """Handle chemical calculation workflow."""
    if num_customers is None or service_package is None:
        return "❌ Missing required parameters: num_customers and service_package"

    logger.info(f"Calculating chemicals for {num_customers} customers, package: {service_package}")

    result = agent.calculate_chemical_requirements(num_customers, service_package, include_qc_calib_supplements)

    # Format output
    output = []
    output.append("# Chemical Requirements (with QC/Calibration)")
    output.append("")
    output.append(f"**Customers:** {result['context']['num_customers']}")
    output.append(f"**Service Package:** {result['context']['package_name']}")
    output.append(f"**QC/CALIB Supplements:** {'YES' if include_qc_calib_supplements else 'NO'}")
    output.append("")

    # Summary
    output.append(create_summary_stats(result['summary']))
    output.append("")

    # Chemicals table
    if result['items']:
        headers = ["#", "Chemical Name", "Customer Tests", "QC", "Calib", "Total Tests", "Containers", "Purchase", "Unit"]
        rows = []
        for i, item in enumerate(result['items'][:50], 1):
            rows.append([
                i,
                item['chemical_name'],
                item['customer_tests'],
                item['qc_tests'],
                item['calibration_tests'],
                item['total_tests'],
                item['containers_needed'],
                item['purchase_large'],
                item['large_unit']
            ])

        output.append("## Chemicals Required")
        output.append("")
        output.append(create_markdown_table(headers, rows, ['left', 'left', 'right', 'right', 'right', 'right', 'right', 'right', 'left']))

        if len(result['items']) > 50:
            output.append(f"\n*Showing first 50 of {len(result['items'])} items*")
    else:
        output.append("No chemicals required for this package.")

    # Supplements
    if result['supplements']:
        output.append("")
        output.append("## QC/CALIB Supplements")
        output.append("")
        for supp in result['supplements']:
            output.append(f"- **{supp['product_name']}** ({supp['type']}): {supp['quantity']} {supp['unit']}")

    output.append("")
    output.append("---")
    output.append("**Next steps:**")
    output.append("1. Compare with inventory: Use workflow='compare_inventory' (will automatically read from Google Sheets 'Inventory')")
    output.append("2. Generate purchase order: Use workflow='generate_po' for items that need purchasing")

    return "\n".join(output)


def _handle_compare_inventory(
    agent: BackOfficeKhoAgent,
    required_items_json: Optional[Any],
    inventory_unit_type: str = "small"
) -> str:
    """Handle inventory comparison workflow."""
    if required_items_json is None:
        return "❌ Missing required parameter: required_items_json"

    # Handle both JSON string and list/dict
    if isinstance(required_items_json, str):
        try:
            required_items = json.loads(required_items_json)
        except json.JSONDecodeError as e:
            return f"❌ Invalid JSON in required_items_json: {e}"
    elif isinstance(required_items_json, (list, dict)):
        required_items = required_items_json
    else:
        return f"❌ Invalid type for required_items_json: {type(required_items_json)}"

    # Log inventory source
    logger.info("Loading inventory from Google Sheets 'Inventory' sheet")

    # Call agent - always uses Google Sheets
    try:
        result = agent.compare_with_inventory(required_items, inventory_unit_type)
    except Exception as e:
        return f"❌ Error comparing inventory: {str(e)}\n\n" + \
               "Please check:\n" + \
               "1. Google Sheets 'Inventory' sheet exists and has data\n" + \
               "2. Sheet has columns: product_name, quantity\n" + \
               "3. Inventory data is properly formatted"

    # Format output
    output = []
    output.append("# Inventory Comparison Report")
    output.append("")

    # Summary
    output.append(create_summary_stats(result['summary']))
    output.append("")

    # Items needing purchase
    if result['need_purchase']:
        headers = ["#", "Product Name", "Required", "Inventory", "Shortage", "Purchase", "Status"]
        rows = []
        for i, item in enumerate(result['need_purchase'], 1):
            status_icon = "🔴" if item['status'] == "OUT OF STOCK" else "⚠️"
            rows.append([
                i,
                item['product_name'],
                f"{item['required_small']:.0f}",
                f"{item['inventory_small']:.0f}",
                f"{item['shortage_small']:.0f}",
                f"{item['purchase_large']} {item['large_unit']}",
                f"{status_icon} {item['status']}"
            ])

        output.append("## ⚠️ Items Needing Purchase")
        output.append("")
        output.append(create_markdown_table(headers, rows, ['left', 'left', 'right', 'right', 'right', 'right', 'left']))
    else:
        output.append("## ✅ All Items Sufficient")
        output.append("")
        output.append("No items need to be purchased - all requirements are covered by current inventory!")

    # Sufficient items (summary only)
    if result['sufficient']:
        output.append("")
        output.append(f"## ✅ Items with Sufficient Stock ({len(result['sufficient'])})")
        output.append("")
        output.append("*These items have adequate inventory and do not need to be purchased.*")

    # Unmatched items
    if result['unmatched']:
        output.append("")
        output.append("## ❓ Unmatched Items")
        output.append("")
        output.append("The following items were not found in inventory file:")
        for item in result['unmatched']:
            output.append(f"- {item['product_name']}")

    output.append("")
    output.append("---")
    output.append("**Next steps:**")
    if result['need_purchase']:
        output.append("1. Review the items listed above that need purchasing")
        output.append("2. Generate purchase order: Use workflow='generate_po' with the items needing purchase")
        output.append("")
        output.append("**Tip:** You can say 'Generate purchase order for the items that need purchasing' and I will automatically use the items from this comparison.")
    else:
        output.append("✅ No action needed - all items have sufficient inventory!")

    return "\n".join(output)


def _handle_generate_po(
    agent: BackOfficeKhoAgent,
    items_to_purchase_json: Optional[Any],
    requester_name: Optional[str],
    department: Optional[str]
) -> str:
    """Handle purchase order generation workflow."""
    if items_to_purchase_json is None:
        return "❌ Missing required parameter: items_to_purchase_json"

    # Handle both JSON string and list/dict
    if isinstance(items_to_purchase_json, str):
        try:
            items_data = json.loads(items_to_purchase_json)
        except json.JSONDecodeError as e:
            return f"❌ Invalid JSON in items_to_purchase_json: {e}"
    elif isinstance(items_to_purchase_json, (list, dict)):
        items_data = items_to_purchase_json
    else:
        return f"❌ Invalid type for items_to_purchase_json: {type(items_to_purchase_json)}"

    # Extract items and context
    if isinstance(items_data, list):
        # If it's a list, assume it's directly the items
        items_to_purchase = items_data
        context = {}
    elif isinstance(items_data, dict):
        # If it's a dict, extract items and context
        items_to_purchase = items_data.get('items', items_data.get('need_purchase', []))
        context = items_data.get('context', {})
    else:
        return f"❌ Invalid data structure in items_to_purchase_json"

    logger.info(f"Generating purchase order for {len(items_to_purchase)} items")

    result = agent.generate_purchase_order(items_to_purchase, context, requester_name, department)

    # Format output
    if result['status'] == 'skipped':
        return f"ℹ️ **{result['message']}**"

    if result['status'] == 'error':
        return result['message']

    output = []
    output.append("# ✅ Purchase Order Generated")
    output.append("")
    output.append(f"**Purchase Order ID:** `{result['purchase_order_id']}`")
    output.append(f"**Date:** {result['summary']['date']}")
    output.append(f"**Requester:** {result['summary']['requester']}")
    output.append(f"**Department:** {result['summary']['department']}")
    output.append("")

    # Summary
    summary_stats = {
        "Total Items": result['summary']['total_items'],
        "Total Quantity": result['summary']['total_quantity']
    }
    output.append(create_summary_stats(summary_stats))
    output.append("")

    output.append(f"**View Purchase Order:** [Open in Google Sheets]({result['purchase_order_url']})")
    output.append("")
    output.append("---")
    output.append("**Purchase order has been created and saved to Google Sheets.**")
    output.append("")
    output.append("Next steps:")
    output.append("1. Review the purchase order in Google Sheets")
    output.append("2. Submit for approval")
    output.append("3. Send to supplier")

    return "\n".join(output)


def _handle_list_po(agent: BackOfficeKhoAgent, limit: int) -> str:
    """Handle list purchase orders workflow."""
    logger.info(f"Listing last {limit} purchase orders")

    result = agent.list_purchase_orders(limit)

    # Format output
    output = []
    output.append("# Recent Purchase Orders")
    output.append("")

    if result['orders']:
        headers = ["PO ID", "Date", "Requester", "Customers", "Package", "Items", "Status"]
        rows = []
        for order in result['orders']:
            rows.append([
                order['po_id'],
                order['date'],
                order['requester'],
                order['num_customers'],
                order['service_package'],
                order['total_items'],
                order['status']
            ])

        output.append(create_markdown_table(headers, rows, ['left', 'left', 'left', 'right', 'left', 'right', 'left']))
        output.append("")
        output.append(f"*Showing {len(result['orders'])} most recent purchase orders*")
    else:
        output.append("No purchase orders found.")
        if 'error' in result:
            output.append(f"\n❌ Error: {result['error']}")

    return "\n".join(output)


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    logger.info("Starting BackOffice Kho Agent MCP Server...")
    mcp.run()
