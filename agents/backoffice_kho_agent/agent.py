"""
BackOffice Kho Agent - Main Agent Class

Automated purchasing assistant for medical laboratory that:
1. Calculates supply requirements (VTTH)
2. Calculates chemical requirements (with QC/CALIB)
3. Compares with current inventory
4. Generates purchase orders

Author: Company Agents System
Version: 1.0.0
"""

import os
import yaml
import logging
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
import gspread

from .tools import (
    # Unit conversion
    convert_to_small_unit,
    convert_to_large_unit_roundup,
    roundup,
    # Product matching
    normalize_product_name,
    fuzzy_match_product,
    # QC/CALIB detection
    should_skip_qc_calib,
    is_large_volume_chemical,
    # Formatting
    format_number,
    format_unit_display,
    create_markdown_table,
    create_summary_stats,
    create_error_message,
    # Google Sheets
    get_google_sheets_client,
    read_sheet_data,
    write_sheet_data,
    copy_worksheet,
    append_row_to_sheet,
    # Validation
    safe_float,
    validate_positive_number,
    validate_service_package,
    validate_conversion_ratio,
    # Date/Time
    generate_timestamp_id,
    format_date,
)

logger = logging.getLogger(__name__)


class BackOfficeKhoAgent:
    """
    BackOffice Kho Agent - Automated purchasing assistant for medical laboratory.

    This agent handles:
    - VTTH (medical supplies) calculation
    - Chemical calculation with QC/Calibration
    - Inventory comparison
    - Purchase order generation
    """

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize BackOffice Kho Agent.

        Args:
            config_path: Path to config.yaml file. If None, uses default location.
        """
        # Load configuration
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), "config.yaml")

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        logger.info(f"Loaded configuration from {config_path}")

        # Initialize Google Sheets client
        service_account_key = self.config['google_sheets']['service_account_key']
        self.spreadsheet_id = self.config['google_sheets']['spreadsheet_id']
        self.gs_client = get_google_sheets_client(service_account_key)

        logger.info(f"Initialized BackOffice Kho Agent v{self.config['agent']['version']}")

    # ========================================================================
    # WORKFLOW 1: Calculate VTTH (Medical Supplies) Requirements
    # ========================================================================

    def calculate_vtth_requirements(self, num_customers: int, service_package: str) -> Dict[str, Any]:
        """
        Calculate VTTH (medical supplies) requirements based on customer volume and service package.

        Workflow:
        1. Load VTTH data from Google Sheets
        2. Filter by service package
        3. Calculate consumption: customers × consumption_rate_per_customer
        4. Convert to purchase units (ROUNDUP)

        Args:
            num_customers: Number of customers to service
            service_package: Service package type (gold/basic/silver)

        Returns:
            Dictionary containing:
            - items: List of required items with quantities
            - summary: Summary statistics
            - context: Input parameters

        Example:
            >>> agent.calculate_vtth_requirements(300, "gold")
            {
                'items': [
                    {
                        'product_name': 'Lammen 22x22',
                        'consumption_small': 150.0,
                        'purchase_large': 2,
                        'small_unit': 'pieces',
                        'large_unit': 'Box',
                        'conversion_ratio': 100
                    },
                    ...
                ],
                'summary': {'total_items': 25, 'total_purchase_quantity': 45},
                'context': {'num_customers': 300, 'service_package': 'gold'}
            }
        """
        logger.info(f"Calculating VTTH requirements for {num_customers} customers, package: {service_package}")

        # Validate inputs
        num_customers = int(validate_positive_number(num_customers, "num_customers"))
        package_key = validate_service_package(
            service_package,
            list(self.config['service_packages'].keys())
        )

        # Load VTTH data
        vtth_data = self._load_vtth_data()

        # Get package configuration
        package_config = self.config['service_packages'][package_key]
        consumption_col_idx = package_config['vtth_column_index']

        # Calculate requirements
        items = []
        for row in vtth_data:
            # Skip if row doesn't have enough columns
            if len(row) <= max(consumption_col_idx, self.config['vtth_columns']['conversion_ratio']):
                continue

            product_name = row[self.config['vtth_columns']['name']]
            if not product_name or product_name.strip() == '':
                continue

            # Use safe_float to handle text like "100 lọ"
            consumption_rate = safe_float(row[consumption_col_idx])

            # Skip if not included in package (empty or 0)
            if consumption_rate == 0:
                continue

            conversion_ratio = safe_float(row[self.config['vtth_columns']['conversion_ratio']])
            large_unit = row[self.config['vtth_columns']['large_unit']] if len(row) > self.config['vtth_columns']['large_unit'] else 'Unit'

            # Validate conversion ratio
            if conversion_ratio == 0:
                logger.warning(f"Skipping {product_name}: invalid conversion ratio")
                continue
            validate_conversion_ratio(conversion_ratio, product_name)

            # Calculate consumption in small unit
            consumption_small = num_customers * consumption_rate

            # Convert to large unit (ROUNDUP)
            purchase_large = convert_to_large_unit_roundup(consumption_small, conversion_ratio)

            items.append({
                'product_name': product_name,
                'consumption_small': consumption_small,
                'purchase_large': purchase_large,
                'small_unit': 'units',  # Generic - actual unit depends on product
                'large_unit': large_unit,
                'conversion_ratio': conversion_ratio,
                'consumption_rate_per_customer': consumption_rate
            })

        # Summary statistics
        summary = {
            'total_items': len(items),
            'total_purchase_quantity': sum(item['purchase_large'] for item in items)
        }

        result = {
            'items': items,
            'summary': summary,
            'context': {
                'num_customers': num_customers,
                'service_package': package_key,
                'package_name': package_config['name']
            }
        }

        logger.info(f"VTTH calculation complete: {summary['total_items']} items, {summary['total_purchase_quantity']} units total")

        return result

    # ========================================================================
    # WORKFLOW 2: Calculate Chemical Requirements (with QC/CALIB)
    # ========================================================================

    def calculate_chemical_requirements(
        self,
        num_customers: int,
        service_package: str,
        include_qc_calib_supplements: bool = False
    ) -> Dict[str, Any]:
        """
        Calculate chemical requirements including QC/Calibration tests.

        Workflow:
        1. Filter chemicals from "Hoa Chat Chi Tiet" by type and package
        2. Lookup QC/CALIB info from "Hoa Chat" sheet
        3. Calculate total tests = customer_tests + QC_tests + calibration_tests
        4. Calculate containers needed (ROUNDUP)
        5. Optionally add QC/CALIB supplements

        Args:
            num_customers: Number of customers to service
            service_package: Service package type (gold/basic/silver)
            include_qc_calib_supplements: Whether to add QC/CALIB supplement items

        Returns:
            Dictionary containing:
            - items: List of required chemicals with quantities
            - supplements: QC/CALIB supplement items (if requested)
            - summary: Summary statistics
            - context: Input parameters
        """
        logger.info(f"Calculating chemical requirements for {num_customers} customers, package: {service_package}")

        # Validate inputs
        num_customers = int(validate_positive_number(num_customers, "num_customers"))
        package_key = validate_service_package(
            service_package,
            list(self.config['service_packages'].keys())
        )

        # Load chemical data
        chemical_details = self._load_chemical_details_data()
        qc_calib_data = self._load_chemical_qc_calib_data()

        # Get package configuration
        package_config = self.config['service_packages'][package_key]
        package_col_idx = package_config['chemical_column_index']

        # Get configuration
        required_type = self.config['chemical_filtering']['required_type']
        package_marker = self.config['chemical_filtering']['package_marker']
        no_qc_keywords = self.config['qc_calibration']['no_qc_calib_keywords']

        # Calculate requirements
        items = []
        for row in chemical_details:
            # Skip if row doesn't have enough columns
            if len(row) <= max(package_col_idx,
                              self.config['chemical_details_columns']['tests_per_vial'],
                              self.config['chemical_details_columns']['vials_per_box']):
                continue

            chemical_name = row[self.config['chemical_details_columns']['name']]
            if not chemical_name or chemical_name.strip() == '':
                continue

            chemical_type = row[self.config['chemical_details_columns']['type']] if len(row) > self.config['chemical_details_columns']['type'] else ''
            package_marker_value = row[package_col_idx] if len(row) > package_col_idx else ''

            # Filter: Type must be "Chạy mẫu" AND package must be marked
            if chemical_type != required_type:
                continue
            if package_marker_value != package_marker:
                continue

            # Get chemical specifications using safe_float
            tests_per_vial = safe_float(row[self.config['chemical_details_columns']['tests_per_vial']])
            vials_per_box = safe_float(row[self.config['chemical_details_columns']['vials_per_box']])

            # Skip if invalid specifications
            if tests_per_vial == 0 or vials_per_box == 0:
                logger.warning(f"Skipping {chemical_name}: invalid specifications (tests_per_vial={tests_per_vial}, vials_per_box={vials_per_box})")
                continue

            # Lookup QC/CALIB info
            qc_tests, calib_tests = self._lookup_qc_calib(chemical_name, qc_calib_data, no_qc_keywords)

            # Calculate total tests
            customer_tests = num_customers
            total_tests = customer_tests + qc_tests + calib_tests

            # Calculate containers needed (ROUNDUP)
            containers_needed = roundup(total_tests / tests_per_vial)

            # Calculate purchase quantity in boxes (ROUNDUP)
            purchase_boxes = roundup(containers_needed / vials_per_box)

            # Determine purchase unit
            if is_large_volume_chemical(chemical_name):
                large_unit = "Container"
                purchase_large = containers_needed  # For large volume, buy by container
            else:
                large_unit = "Box"
                purchase_large = purchase_boxes

            items.append({
                'chemical_name': chemical_name,
                'customer_tests': customer_tests,
                'qc_tests': qc_tests,
                'calibration_tests': calib_tests,
                'total_tests': total_tests,
                'tests_per_container': tests_per_vial,
                'containers_needed': containers_needed,
                'purchase_large': purchase_large,
                'large_unit': large_unit,
                'conversion_ratio': vials_per_box
            })

        # Add QC/CALIB supplements if requested
        supplements = []
        if include_qc_calib_supplements:
            supplements = self._get_qc_calib_supplements(items)

        # Summary statistics
        summary = {
            'total_chemicals': len(items),
            'total_purchase_quantity': sum(item['purchase_large'] for item in items),
            'total_customer_tests': sum(item['customer_tests'] for item in items),
            'total_qc_tests': sum(item['qc_tests'] for item in items),
            'total_calibration_tests': sum(item['calibration_tests'] for item in items),
            'supplements_included': len(supplements)
        }

        result = {
            'items': items,
            'supplements': supplements,
            'summary': summary,
            'context': {
                'num_customers': num_customers,
                'service_package': package_key,
                'package_name': package_config['name'],
                'include_qc_calib_supplements': include_qc_calib_supplements
            }
        }

        logger.info(f"Chemical calculation complete: {summary['total_chemicals']} chemicals, {summary['total_purchase_quantity']} units total")

        return result

    # ========================================================================
    # WORKFLOW 3: Compare with Inventory
    # ========================================================================

    def compare_with_inventory(
        self,
        required_items: List[Dict[str, Any]],
        inventory_unit_type: str = "small"
    ) -> Dict[str, Any]:
        """
        Compare calculated requirements with current inventory from Google Sheets.

        CRITICAL: Always compare using smallest unit, then convert to purchase quantity.

        Workflow:
        1. Load inventory from Google Sheets 'Inventory' sheet
        2. Normalize product names for matching
        3. Convert inventory to small unit (if needed based on unit type)
        4. Compare: shortage = max(0, required - inventory)
        5. Convert shortage to purchase quantity (ROUNDUP)
        6. Classify items (SUFFICIENT / NEED TO PURCHASE / OUT OF STOCK)

        Args:
            required_items: List of required items from calculate_vtth or calculate_chemical
            inventory_unit_type: Unit type in inventory - "small" (default) or "large"
                - "small": Inventory quantities are in smallest units (e.g., 217 lọ)
                - "large": Inventory quantities are in large units (e.g., 2.17 túi)

        Returns:
            Dictionary containing:
            - need_purchase: Items that need to be purchased
            - sufficient: Items with adequate inventory
            - unmatched: Items not found in inventory
            - summary: Summary statistics
        """
        # Load inventory from Google Sheets
        logger.info("Loading inventory from Google Sheets 'Inventory' sheet")
        inventory_df = self._load_inventory_from_sheets()

        # Normalize product names in inventory
        inventory_df['normalized_name'] = inventory_df['product_name'].apply(normalize_product_name)

        # Results
        need_purchase = []
        sufficient = []
        unmatched = []

        for item in required_items:
            # Get product name (handle both VTTH and chemical items)
            if 'product_name' in item:
                product_name = item['product_name']
                required_small = item['consumption_small']
            elif 'chemical_name' in item:
                product_name = item['chemical_name']
                # For chemicals, convert containers to smallest unit (tests)
                required_small = item['total_tests']
            else:
                logger.warning(f"Unknown item format: {item}")
                continue

            conversion_ratio = item['conversion_ratio']
            large_unit = item['large_unit']

            # Find matching inventory item
            normalized_target = normalize_product_name(product_name)
            inventory_match = inventory_df[inventory_df['normalized_name'] == normalized_target]

            if inventory_match.empty:
                # Try fuzzy matching
                fuzzy_result = fuzzy_match_product(
                    product_name,
                    inventory_df['product_name'].tolist(),
                    threshold=self.config['inventory']['fuzzy_match_threshold'] / 100
                )

                if fuzzy_result:
                    matched_name, similarity = fuzzy_result
                    inventory_match = inventory_df[inventory_df['product_name'] == matched_name]
                    logger.info(f"Fuzzy matched '{product_name}' to '{matched_name}' (similarity: {similarity:.2%})")
                else:
                    # No match found - treat as out of stock
                    logger.warning(f"Product not found in inventory: {product_name}")
                    unmatched.append({
                        'product_name': product_name,
                        'required_small': required_small,
                        'status': self.config['inventory']['statuses']['out_of_stock']
                    })
                    continue

            # Get inventory quantity and unit
            inventory_quantity = float(inventory_match.iloc[0]['quantity'])
            inventory_unit = inventory_match.iloc[0].get('unit', '')  # Get unit from inventory for PO

            # CRITICAL: Convert inventory to small unit for comparison (if needed)
            if inventory_unit_type == "large":
                # Inventory is in large units (e.g., 2.17 túi) → convert to small units
                inventory_small = convert_to_small_unit(inventory_quantity, conversion_ratio)
                logger.debug(f"{product_name}: inventory {inventory_quantity} {large_unit} = {inventory_small} small units")
            else:
                # Inventory is already in small units (e.g., 217 lọ) → use as-is
                inventory_small = inventory_quantity
                logger.debug(f"{product_name}: inventory {inventory_quantity} small units (no conversion)")

            # Calculate shortage in small unit
            shortage_small = max(0, required_small - inventory_small)

            # Convert shortage to purchase quantity (ROUNDUP)
            purchase_large = convert_to_large_unit_roundup(shortage_small, conversion_ratio)

            # Classify status
            if inventory_small >= required_small:
                # Sufficient stock
                status = self.config['inventory']['statuses']['sufficient']
                sufficient.append({
                    'product_name': product_name,
                    'required_small': required_small,
                    'inventory_small': inventory_small,
                    'large_unit': large_unit,
                    'unit': inventory_unit,  # Include unit for reference
                    'status': status
                })
            else:
                # Need to purchase
                if inventory_small == 0:
                    status = self.config['inventory']['statuses']['out_of_stock']
                else:
                    status = self.config['inventory']['statuses']['need_purchase']

                need_purchase.append({
                    'product_name': product_name,
                    'required_small': required_small,
                    'inventory_small': inventory_small,
                    'shortage_small': shortage_small,
                    'purchase_large': purchase_large,
                    'large_unit': large_unit,
                    'unit': inventory_unit,  # Include unit from inventory for PO
                    'status': status
                })

        # Summary statistics
        summary = {
            'total_items_checked': len(required_items),
            'items_need_purchase': len(need_purchase),
            'items_sufficient': len(sufficient),
            'items_unmatched': len(unmatched),
            'total_purchase_quantity': sum(item['purchase_large'] for item in need_purchase)
        }

        result = {
            'need_purchase': need_purchase,
            'sufficient': sufficient,
            'unmatched': unmatched,
            'summary': summary
        }

        logger.info(f"Inventory comparison complete: {summary['items_need_purchase']} need purchase, {summary['items_sufficient']} sufficient")

        return result

    # ========================================================================
    # WORKFLOW 4: Generate Purchase Order
    # ========================================================================

    def generate_purchase_order(
        self,
        items_to_purchase: List[Dict[str, Any]],
        context: Dict[str, Any],
        requester_name: Optional[str] = None,
        department: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate purchase order from items needing purchase.

        Workflow:
        1. Create new purchase order from template
        2. Populate header with context
        3. Add line items (large unit, ROUNDUP quantities only)
        4. Save to Google Sheets
        5. Record metadata for tracking

        Args:
            items_to_purchase: List of items to purchase (from compare_with_inventory)
            context: Context information (customers, package)
            requester_name: Name of requester (optional)
            department: Department name (optional)

        Returns:
            Dictionary containing:
            - purchase_order_id: Generated PO ID
            - purchase_order_url: URL to Google Sheet
            - summary: Summary of PO
        """
        logger.info("Generating purchase order...")

        if not items_to_purchase:
            logger.warning("No items to purchase - skipping PO generation")
            return {
                'status': 'skipped',
                'message': 'No items need purchase - all items have sufficient stock'
            }

        # Generate PO ID
        po_id = generate_timestamp_id(self.config['purchase_order']['prefix'])

        # Get requester info
        if requester_name is None:
            requester_name = self.config['purchase_order']['default_requester']['name']
        if department is None:
            department = self.config['purchase_order']['default_requester']['department']

        # Copy template to new sheet
        template_sheet = self.config['google_sheets']['sheets']['po_template']
        try:
            copy_worksheet(self.gs_client, self.spreadsheet_id, template_sheet, po_id)
        except Exception as e:
            return {
                'status': 'error',
                'message': create_error_message(
                    "Template Copy Failed",
                    f"Failed to copy purchase order template: {str(e)}",
                    [
                        "Check that template sheet exists",
                        "Verify Google Sheets permissions",
                        "Try again"
                    ]
                )
            }

        # Populate purchase order
        self._populate_purchase_order(
            po_id,
            items_to_purchase,
            context,
            requester_name,
            department
        )

        # Save metadata
        self._save_po_metadata(po_id, context, len(items_to_purchase))

        # Save line items
        self._save_po_line_items(po_id, items_to_purchase, context)

        # Build result
        spreadsheet_url = f"https://docs.google.com/spreadsheets/d/{self.spreadsheet_id}"

        result = {
            'status': 'success',
            'purchase_order_id': po_id,
            'purchase_order_url': spreadsheet_url,
            'summary': {
                'total_items': len(items_to_purchase),
                'total_quantity': sum(item['purchase_large'] for item in items_to_purchase),
                'requester': requester_name,
                'department': department,
                'date': format_date()
            }
        }

        logger.info(f"Purchase order generated: {po_id}")

        return result

    # ========================================================================
    # HELPER METHOD: List Purchase Orders
    # ========================================================================

    def list_purchase_orders(self, limit: int = 10) -> Dict[str, Any]:
        """
        List recent purchase orders.

        Args:
            limit: Maximum number of orders to return

        Returns:
            Dictionary containing list of purchase orders
        """
        logger.info(f"Listing last {limit} purchase orders...")

        try:
            # Read metadata sheet
            metadata_sheet = self.config['google_sheets']['sheets']['purchase_orders_metadata']
            metadata = read_sheet_data(self.gs_client, self.spreadsheet_id, metadata_sheet)

            # Skip header row
            if len(metadata) > 1:
                orders = metadata[1:limit+1]  # Get last N orders
            else:
                orders = []

            # Format results
            formatted_orders = []
            for row in orders:
                if len(row) >= 9:  # Ensure row has enough columns
                    formatted_orders.append({
                        'po_id': row[0],
                        'date': row[1],
                        'requester': row[2],
                        'department': row[3],
                        'num_customers': row[5] if len(row) > 5 else '',
                        'service_package': row[6] if len(row) > 6 else '',
                        'total_items': row[8] if len(row) > 8 else '',
                        'status': row[10] if len(row) > 10 else 'Đã tạo'
                    })

            return {
                'orders': formatted_orders,
                'total': len(formatted_orders)
            }

        except Exception as e:
            logger.error(f"Failed to list purchase orders: {e}")
            return {
                'orders': [],
                'total': 0,
                'error': str(e)
            }

    # ========================================================================
    # PRIVATE HELPER METHODS
    # ========================================================================

    def _load_vtth_data(self) -> List[List[Any]]:
        """Load VTTH data from Google Sheets."""
        sheet_name = self.config['google_sheets']['sheets']['vtth']
        data = read_sheet_data(self.gs_client, self.spreadsheet_id, sheet_name)
        # Skip header row
        return data[1:] if len(data) > 1 else []

    def _load_chemical_details_data(self) -> List[List[Any]]:
        """Load Chemical Details data from Google Sheets."""
        sheet_name = self.config['google_sheets']['sheets']['chemical_details']
        data = read_sheet_data(self.gs_client, self.spreadsheet_id, sheet_name)
        # Skip header row
        return data[1:] if len(data) > 1 else []

    def _load_chemical_qc_calib_data(self) -> List[List[Any]]:
        """Load Chemical QC/CALIB data from Google Sheets."""
        sheet_name = self.config['google_sheets']['sheets']['chemical_qc_calib']
        data = read_sheet_data(self.gs_client, self.spreadsheet_id, sheet_name)
        # Skip header row
        return data[1:] if len(data) > 1 else []

    def _lookup_qc_calib(
        self,
        chemical_name: str,
        qc_calib_data: List[List[Any]],
        no_qc_keywords: List[str]
    ) -> Tuple[int, int]:
        """
        Lookup QC and Calibration test counts for a chemical.

        Args:
            chemical_name: Name of chemical
            qc_calib_data: QC/CALIB data from sheet
            no_qc_keywords: Keywords indicating no QC/CALIB

        Returns:
            Tuple of (qc_tests, calibration_tests)
        """
        # Check if should skip QC/CALIB
        if should_skip_qc_calib(chemical_name, no_qc_keywords):
            return (0, 0)

        # Try to find in QC/CALIB sheet
        normalized_name = normalize_product_name(chemical_name)

        for row in qc_calib_data:
            # Skip if row doesn't have enough columns
            if len(row) <= max(self.config['chemical_qc_calib_columns']['test_name'],
                              self.config['chemical_qc_calib_columns']['qc_tests_per_run'],
                              self.config['chemical_qc_calib_columns']['calib_tests_per_run']):
                continue

            row_name = row[self.config['chemical_qc_calib_columns']['test_name']]
            if normalize_product_name(row_name) == normalized_name:
                # Found match - use safe_float
                qc_tests = int(safe_float(row[self.config['chemical_qc_calib_columns']['qc_tests_per_run']]))
                calib_tests = int(safe_float(row[self.config['chemical_qc_calib_columns']['calib_tests_per_run']]))
                return (qc_tests, calib_tests)

        # Use defaults if not found
        defaults = self.config['qc_calibration']['defaults']
        return (defaults['qc_tests'], defaults['calibration_tests'])

    def _get_qc_calib_supplements(self, chemicals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Get QC/CALIB supplement items.

        Args:
            chemicals: List of chemicals being ordered

        Returns:
            List of supplement items
        """
        supplements = []

        supplement_defs = self.config['qc_calibration']['supplements']

        for supp_def in supplement_defs:
            # Check conditions
            if 'condition' in supp_def:
                # Check if condition is met
                if 'HDL/LDL' in supp_def['condition']:
                    # Check if any chemical contains HDL or LDL
                    has_hdl_ldl = any(
                        'hdl' in chem['chemical_name'].lower() or 'ldl' in chem['chemical_name'].lower()
                        for chem in chemicals
                    )
                    if not has_hdl_ldl:
                        continue

            supplements.append({
                'product_name': supp_def['name'],
                'type': supp_def['type'],
                'quantity': supp_def['quantity'],
                'unit': supp_def['unit']
            })

        return supplements

    def _load_inventory_from_sheets(self) -> pd.DataFrame:
        """
        Load inventory from Google Sheets 'Inventory' sheet.

        Returns:
            DataFrame with columns: product_name, quantity

        Raises:
            ValueError if sheet not found or invalid format
        """
        sheet_name = self.config['google_sheets']['sheets']['inventory']

        try:
            logger.info(f"Loading inventory from Google Sheets sheet: {sheet_name}")
            data = read_sheet_data(self.gs_client, self.spreadsheet_id, sheet_name)

            if len(data) < 2:  # Need header + at least 1 row
                raise ValueError(f"Inventory sheet '{sheet_name}' is empty or has no data")

            # First row is header
            headers = data[0]
            rows = data[1:]

            # Create DataFrame
            df = pd.DataFrame(rows, columns=headers)

            # Normalize column names (case-insensitive)
            df.columns = [col.lower().strip() for col in df.columns]

            # Check required columns
            required_cols = ['product_name', 'quantity']
            missing_cols = [col for col in required_cols if col not in df.columns]

            if missing_cols:
                raise ValueError(
                    f"Inventory sheet '{sheet_name}' missing required columns: {missing_cols}. "
                    f"Available columns: {list(df.columns)}"
                )

            # Convert quantity to numeric
            df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')

            # Remove rows with invalid quantities
            invalid_rows = df['quantity'].isna().sum()
            if invalid_rows > 0:
                logger.warning(f"Removed {invalid_rows} rows with invalid quantity values")
                df = df.dropna(subset=['quantity'])

            # Handle negative quantities
            df['quantity'] = df['quantity'].apply(lambda x: max(0, float(x)))

            logger.info(f"Loaded inventory from Google Sheets: {len(df)} items")

            return df

        except Exception as e:
            logger.error(f"Failed to load inventory from Google Sheets: {e}")
            raise ValueError(
                f"Cannot load inventory from sheet '{sheet_name}': {str(e)}\n\n"
                "Please ensure:\n"
                "1. Sheet 'Inventory' exists in the spreadsheet\n"
                "2. Sheet has columns: product_name, quantity\n"
                "3. Sheet has at least one data row"
            )

    def _populate_purchase_order(
        self,
        po_id: str,
        items: List[Dict[str, Any]],
        context: Dict[str, Any],
        requester_name: str,
        department: str
    ) -> None:
        """
        Populate purchase order sheet with data.

        Args:
            po_id: Purchase order ID (sheet name)
            items: Items to purchase
            context: Context information
            requester_name: Name of requester
            department: Department name
        """
        # Prepare line items data
        line_items = []
        for i, item in enumerate(items, start=1):
            line_items.append([
                i,  # Column A: STT
                item['product_name'],  # Column B: Tên hàng
                '',  # Column C: (empty - spacing)
                item.get('unit', ''),  # Column D: Đặc điểm/Quy cách (unit from inventory)
                item['large_unit'],  # Column E: ĐVT
                item['purchase_large'],  # Column F: Số lượng (ROUNDUP)
                f"Phục vụ {context.get('num_customers', 'N/A')} khách - {context.get('package_name', 'N/A')}"  # Column G: Mục đích
            ])

        # Write line items starting from configured row
        start_row = self.config['purchase_order']['line_items_start_row']
        start_cell = f"A{start_row}"

        write_sheet_data(self.gs_client, self.spreadsheet_id, po_id, line_items, start_cell)

        # Update header fields
        # Note: This would require specific cell updates - simplified for now
        logger.info(f"Populated purchase order {po_id} with {len(items)} items")

    def _save_po_metadata(self, po_id: str, context: Dict[str, Any], total_items: int) -> None:
        """
        Save purchase order metadata to tracking sheet.

        Args:
            po_id: Purchase order ID
            context: Context information
            total_items: Total number of items
        """
        metadata_sheet = self.config['google_sheets']['sheets']['purchase_orders_metadata']

        metadata_row = [
            po_id,  # Mã Phiếu
            format_date(),  # Ngày Lập
            self.config['purchase_order']['default_requester']['name'],  # Người Đề Nghị
            self.config['purchase_order']['default_requester']['department'],  # Phòng Ban
            "VTTH/Hóa Chất",  # Loại Mua Hàng
            context.get('num_customers', ''),  # Số Khách Hàng
            context.get('package_name', ''),  # Gói Dịch Vụ
            f"Mua cho {context.get('num_customers', 'N/A')} khách - {context.get('package_name', 'N/A')}",  # Nội Dung
            total_items,  # Tổng Số Loại
            '',  # Tổng Số Lượng (calculated later if needed)
            "Đã tạo",  # Trạng Thái
            '',  # Ghi Chú
            f"https://docs.google.com/spreadsheets/d/{self.spreadsheet_id}",  # File Đính Kèm
            po_id  # Chi Tiết Phiếu Mua Hàng
        ]

        append_row_to_sheet(self.gs_client, self.spreadsheet_id, metadata_sheet, metadata_row)
        logger.info(f"Saved metadata for {po_id}")

    def _save_po_line_items(self, po_id: str, items: List[Dict[str, Any]], context: Dict[str, Any]) -> None:
        """
        Save purchase order line items to detail tracking sheet.

        Args:
            po_id: Purchase order ID
            items: Items to purchase
            context: Context information
        """
        details_sheet = self.config['google_sheets']['sheets']['purchase_orders_details']

        purpose = f"Phục vụ {context.get('num_customers', 'N/A')} khách - {context.get('package_name', 'N/A')}"

        for item in items:
            detail_row = [
                item['product_name'],  # Tên Sản Phẩm
                po_id,  # Phiếu Mua Hàng
                item['purchase_large'],  # Số Lượng (large unit, ROUNDUP)
                item['large_unit'],  # ĐVT
                '',  # Quy Cách
                purpose,  # Mục Đích Sử Dụng
                '',  # Đơn Giá
                '',  # Thành Tiền
                '',  # Nhà Cung Cấp
                ''   # Ghi Chú
            ]

            append_row_to_sheet(self.gs_client, self.spreadsheet_id, details_sheet, detail_row)

        logger.info(f"Saved {len(items)} line items for {po_id}")
