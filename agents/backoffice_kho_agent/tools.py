"""
Helper tools and utility functions for BackOffice Kho Agent.

This module provides utility functions for:
- Unit conversions (small <-> large units)
- ROUNDUP calculations
- Product name normalization and fuzzy matching
- Google Sheets operations
- Data validation and cleaning
- Number formatting
"""

import math
import re
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
import logging
from difflib import SequenceMatcher
import gspread
from google.oauth2.service_account import Credentials

logger = logging.getLogger(__name__)


# ============================================================================
# UNIT CONVERSION FUNCTIONS
# ============================================================================

def convert_to_small_unit(large_quantity: float, conversion_ratio: float) -> float:
    """
    Convert quantity from large unit to small unit.

    Args:
        large_quantity: Quantity in large unit (e.g., 1.5 boxes)
        conversion_ratio: Number of small units per large unit (e.g., 100 pieces/box)

    Returns:
        Quantity in small unit (e.g., 150 pieces)

    Example:
        >>> convert_to_small_unit(1.5, 100)
        150.0
    """
    if conversion_ratio <= 0:
        raise ValueError(f"Invalid conversion ratio: {conversion_ratio}. Must be > 0.")

    return large_quantity * conversion_ratio


def convert_to_large_unit_roundup(small_quantity: float, conversion_ratio: float) -> int:
    """
    Convert quantity from small unit to large unit with ROUNDUP (ceiling).

    This is CRITICAL for purchase orders - we can only buy whole units (boxes, bottles).

    Args:
        small_quantity: Quantity in small unit (e.g., 150 pieces)
        conversion_ratio: Number of small units per large unit (e.g., 100 pieces/box)

    Returns:
        Quantity in large unit, rounded UP to nearest integer (e.g., 2 boxes)

    Example:
        >>> convert_to_large_unit_roundup(150, 100)
        2
        >>> convert_to_large_unit_roundup(101, 100)
        2
        >>> convert_to_large_unit_roundup(100, 100)
        1
    """
    if conversion_ratio <= 0:
        raise ValueError(f"Invalid conversion ratio: {conversion_ratio}. Must be > 0.")

    if small_quantity < 0:
        logger.warning(f"Negative quantity detected: {small_quantity}. Treating as 0.")
        return 0

    # Use ceiling to always round up
    return math.ceil(small_quantity / conversion_ratio)


def roundup(value: float) -> int:
    """
    Round up a number to the nearest integer (ceiling function).

    Args:
        value: Number to round up

    Returns:
        Rounded up integer

    Example:
        >>> roundup(1.1)
        2
        >>> roundup(1.0)
        1
        >>> roundup(0.1)
        1
    """
    return math.ceil(value)


# ============================================================================
# PRODUCT NAME NORMALIZATION AND MATCHING
# ============================================================================

def normalize_product_name(name: str) -> str:
    """
    Normalize product name for matching.

    Steps:
    1. Convert to lowercase
    2. Trim leading/trailing spaces
    3. Remove special characters
    4. Collapse multiple spaces to single space

    Args:
        name: Raw product name

    Returns:
        Normalized product name

    Example:
        >>> normalize_product_name("  GLUCOSE GLU-440  ")
        'glucose glu 440'
        >>> normalize_product_name("Lammen 22x22")
        'lammen 22x22'
    """
    if not name:
        return ""

    # Convert to lowercase
    normalized = name.lower()

    # Trim spaces
    normalized = normalized.strip()

    # Remove special characters (keep alphanumeric, spaces, and Vietnamese chars)
    normalized = re.sub(r'[^\w\s]', ' ', normalized)

    # Collapse multiple spaces
    normalized = re.sub(r'\s+', ' ', normalized)

    return normalized


def fuzzy_match_product(target: str, candidates: List[str], threshold: float = 0.85) -> Optional[Tuple[str, float]]:
    """
    Find best fuzzy match for a product name from a list of candidates.

    Args:
        target: Product name to match
        candidates: List of candidate product names
        threshold: Minimum similarity score (0-1) to accept match

    Returns:
        Tuple of (best_match, similarity_score) if found, None otherwise

    Example:
        >>> candidates = ["GLUCOSE GLU 440", "CHOLESTEROL", "TRIGLYCERIDES"]
        >>> fuzzy_match_product("glucose glu440", candidates)
        ('GLUCOSE GLU 440', 0.95)
    """
    if not target or not candidates:
        return None

    # Normalize target
    target_norm = normalize_product_name(target)

    best_match = None
    best_score = 0.0

    for candidate in candidates:
        candidate_norm = normalize_product_name(candidate)

        # Calculate similarity using SequenceMatcher
        similarity = SequenceMatcher(None, target_norm, candidate_norm).ratio()

        if similarity > best_score:
            best_score = similarity
            best_match = candidate

    if best_score >= threshold:
        return (best_match, best_score)
    else:
        return None


# ============================================================================
# QC/CALIBRATION DETECTION
# ============================================================================

def should_skip_qc_calib(chemical_name: str, keywords: List[str]) -> bool:
    """
    Check if a chemical should skip QC/Calibration based on keywords.

    Chemicals containing these keywords do NOT need QC/CALIB:
    - wash, dung dịch (solution), diluit, lyse, clean, dye, tiểu (urine)

    Args:
        chemical_name: Name of the chemical
        keywords: List of keywords indicating no QC/CALIB needed

    Returns:
        True if should skip QC/CALIB, False otherwise

    Example:
        >>> should_skip_qc_calib("Wash Solution 1L", ["wash", "dung dịch"])
        True
        >>> should_skip_qc_calib("GLUCOSE GLU 440", ["wash", "dung dịch"])
        False
    """
    if not chemical_name:
        return False

    chemical_lower = chemical_name.lower()

    for keyword in keywords:
        if keyword.lower() in chemical_lower:
            logger.debug(f"Chemical '{chemical_name}' contains keyword '{keyword}' - skipping QC/CALIB")
            return True

    return False


def is_large_volume_chemical(chemical_name: str, keywords: List[str] = None) -> bool:
    """
    Check if a chemical is large volume (e.g., 20L containers).

    Large volume chemicals use "Container" as purchase unit instead of "Box".

    Args:
        chemical_name: Name of the chemical
        keywords: List of keywords indicating large volume (default: ["20L", "20l"])

    Returns:
        True if large volume, False otherwise

    Example:
        >>> is_large_volume_chemical("Wash Solution 20L")
        True
        >>> is_large_volume_chemical("GLUCOSE GLU 440")
        False
    """
    if keywords is None:
        keywords = ["20L", "20l", "20 L", "20 l"]

    if not chemical_name:
        return False

    for keyword in keywords:
        if keyword in chemical_name:
            return True

    return False


# ============================================================================
# NUMBER FORMATTING
# ============================================================================

def format_number(value: float, decimal_places: int = 2, thousands_sep: str = ",") -> str:
    """
    Format number with thousands separator and decimal places.

    Args:
        value: Number to format
        decimal_places: Number of decimal places
        thousands_sep: Thousands separator character

    Returns:
        Formatted number string

    Example:
        >>> format_number(1234567.89)
        '1,234,567.89'
        >>> format_number(1000, 0)
        '1,000'
    """
    if decimal_places == 0:
        formatted = f"{int(value):,}".replace(",", thousands_sep)
    else:
        formatted = f"{value:,.{decimal_places}f}".replace(",", thousands_sep)

    return formatted


def format_unit_display(small_quantity: float, large_quantity: int, small_unit: str, large_unit: str) -> str:
    """
    Format quantity for display with both small and large units.

    Args:
        small_quantity: Quantity in small unit
        large_quantity: Quantity in large unit (ROUNDUP)
        small_unit: Small unit name (e.g., "pieces")
        large_unit: Large unit name (e.g., "boxes")

    Returns:
        Formatted string

    Example:
        >>> format_unit_display(150, 2, "pieces", "boxes")
        '150 pieces (2 boxes)'
    """
    return f"{format_number(small_quantity, 0)} {small_unit} ({large_quantity} {large_unit})"


# ============================================================================
# GOOGLE SHEETS OPERATIONS
# ============================================================================

def get_google_sheets_client(service_account_key_path: str) -> gspread.Client:
    """
    Get authenticated Google Sheets client.

    Args:
        service_account_key_path: Path to service account JSON key file

    Returns:
        Authenticated gspread client

    Raises:
        Exception if authentication fails
    """
    try:
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]

        credentials = Credentials.from_service_account_file(
            service_account_key_path,
            scopes=scopes
        )

        client = gspread.authorize(credentials)
        logger.info("Successfully authenticated with Google Sheets API")

        return client

    except Exception as e:
        logger.error(f"Failed to authenticate with Google Sheets: {e}")
        raise


def read_sheet_data(client: gspread.Client, spreadsheet_id: str, sheet_name: str) -> List[List[Any]]:
    """
    Read all data from a Google Sheets worksheet.

    Args:
        client: Authenticated gspread client
        spreadsheet_id: Google Sheets spreadsheet ID
        sheet_name: Name of the worksheet to read

    Returns:
        List of rows, where each row is a list of cell values

    Raises:
        Exception if sheet not found or read fails
    """
    try:
        spreadsheet = client.open_by_key(spreadsheet_id)
        worksheet = spreadsheet.worksheet(sheet_name)

        # Get all values
        data = worksheet.get_all_values()

        logger.info(f"Successfully read {len(data)} rows from sheet '{sheet_name}'")
        return data

    except gspread.exceptions.WorksheetNotFound:
        logger.error(f"Worksheet '{sheet_name}' not found in spreadsheet")
        raise
    except Exception as e:
        logger.error(f"Failed to read sheet '{sheet_name}': {e}")
        raise


def write_sheet_data(client: gspread.Client, spreadsheet_id: str, sheet_name: str, data: List[List[Any]], start_cell: str = 'A1') -> None:
    """
    Write data to a Google Sheets worksheet.

    Args:
        client: Authenticated gspread client
        spreadsheet_id: Google Sheets spreadsheet ID
        sheet_name: Name of the worksheet to write to
        data: List of rows to write
        start_cell: Starting cell (e.g., 'A1')

    Raises:
        Exception if write fails
    """
    try:
        spreadsheet = client.open_by_key(spreadsheet_id)
        worksheet = spreadsheet.worksheet(sheet_name)

        # Update values
        worksheet.update(start_cell, data)

        logger.info(f"Successfully wrote {len(data)} rows to sheet '{sheet_name}'")

    except Exception as e:
        logger.error(f"Failed to write to sheet '{sheet_name}': {e}")
        raise


def copy_worksheet(client: gspread.Client, spreadsheet_id: str, source_sheet_name: str, new_sheet_name: str) -> None:
    """
    Copy a worksheet to a new worksheet in the same spreadsheet.

    This is used to create new purchase orders from template.

    Args:
        client: Authenticated gspread client
        spreadsheet_id: Google Sheets spreadsheet ID
        source_sheet_name: Name of the worksheet to copy
        new_sheet_name: Name for the new worksheet

    Raises:
        Exception if copy fails
    """
    try:
        spreadsheet = client.open_by_key(spreadsheet_id)
        source_worksheet = spreadsheet.worksheet(source_sheet_name)

        # Duplicate the worksheet (gspread API doesn't accept new_sheet_title parameter)
        new_worksheet = source_worksheet.duplicate()

        # Rename the duplicated worksheet
        new_worksheet.update_title(new_sheet_name)

        logger.info(f"Successfully copied sheet '{source_sheet_name}' to '{new_sheet_name}'")

    except Exception as e:
        logger.error(f"Failed to copy worksheet: {e}")
        raise


def append_row_to_sheet(client: gspread.Client, spreadsheet_id: str, sheet_name: str, row_data: List[Any]) -> None:
    """
    Append a row to the end of a Google Sheets worksheet.

    Args:
        client: Authenticated gspread client
        spreadsheet_id: Google Sheets spreadsheet ID
        sheet_name: Name of the worksheet
        row_data: List of cell values to append

    Raises:
        Exception if append fails
    """
    try:
        spreadsheet = client.open_by_key(spreadsheet_id)
        worksheet = spreadsheet.worksheet(sheet_name)

        # Append row
        worksheet.append_row(row_data)

        logger.info(f"Successfully appended row to sheet '{sheet_name}'")

    except Exception as e:
        logger.error(f"Failed to append row to sheet '{sheet_name}': {e}")
        raise


# ============================================================================
# DATA VALIDATION
# ============================================================================

def safe_float(value: Any, default: float = 0.0) -> float:
    """
    Safely convert value to float, extracting numbers from text if needed.

    Args:
        value: Value to convert (can be number, string with number, or text)
        default: Default value if conversion fails

    Returns:
        Float value

    Example:
        >>> safe_float("100")
        100.0
        >>> safe_float("100 lọ")
        100.0
        >>> safe_float("abc")
        0.0
        >>> safe_float("")
        0.0
    """
    if value is None or value == '':
        return default

    # If already a number
    if isinstance(value, (int, float)):
        return float(value)

    # Try direct conversion
    try:
        return float(value)
    except (ValueError, TypeError):
        pass

    # Try extracting number from text
    if isinstance(value, str):
        import re
        # Extract first number from string
        match = re.search(r'-?\d+\.?\d*', value)
        if match:
            try:
                return float(match.group())
            except ValueError:
                pass

    # Return default if all fails
    logger.warning(f"Could not convert '{value}' to float, using default: {default}")
    return default


def validate_positive_number(value: Any, field_name: str) -> float:
    """
    Validate that a value is a positive number.

    Args:
        value: Value to validate
        field_name: Name of the field (for error messages)

    Returns:
        Validated float value

    Raises:
        ValueError if validation fails
    """
    try:
        num_value = safe_float(value)
        if num_value < 0:
            raise ValueError(f"{field_name} must be non-negative, got: {num_value}")
        return num_value
    except (TypeError, ValueError) as e:
        raise ValueError(f"Invalid {field_name}: {value}. Must be a non-negative number.") from e


def validate_service_package(package: str, valid_packages: List[str]) -> str:
    """
    Validate that service package is valid.

    Args:
        package: Service package name
        valid_packages: List of valid package names

    Returns:
        Validated package name

    Raises:
        ValueError if package not valid
    """
    package_lower = package.lower()

    for valid in valid_packages:
        if valid.lower() == package_lower:
            return valid

    raise ValueError(f"Invalid service package: {package}. Valid options: {valid_packages}")


def validate_conversion_ratio(ratio: float, product_name: str) -> float:
    """
    Validate conversion ratio is positive.

    Args:
        ratio: Conversion ratio
        product_name: Product name (for error message)

    Returns:
        Validated ratio

    Raises:
        ValueError if ratio <= 0
    """
    if ratio <= 0:
        raise ValueError(
            f"Invalid conversion ratio for '{product_name}': {ratio}. "
            f"Cannot proceed with calculation. Please correct master data."
        )
    return ratio


# ============================================================================
# DATE/TIME UTILITIES
# ============================================================================

def generate_timestamp_id(prefix: str = "Phiếu") -> str:
    """
    Generate ID with timestamp.

    Format: {prefix}_YYYYMMDD_HHMMSS

    Args:
        prefix: Prefix for the ID

    Returns:
        Generated ID

    Example:
        >>> generate_timestamp_id("Phiếu")
        'Phiếu_20250207_143052'
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}"


def format_date(date_format: str = "%d/%m/%Y") -> str:
    """
    Format current date.

    Args:
        date_format: Date format string

    Returns:
        Formatted date string

    Example:
        >>> format_date()
        '07/02/2025'
    """
    return datetime.now().strftime(date_format)


# ============================================================================
# TABLE FORMATTING
# ============================================================================

def create_markdown_table(headers: List[str], rows: List[List[Any]], alignments: List[str] = None) -> str:
    """
    Create a formatted Markdown table.

    Args:
        headers: List of column headers
        rows: List of rows (each row is a list of cell values)
        alignments: List of alignments ('left', 'right', 'center') for each column

    Returns:
        Formatted Markdown table string

    Example:
        >>> headers = ["Product", "Quantity", "Unit"]
        >>> rows = [["Lammen", "2", "Box"], ["GLUCOSE", "1", "Box"]]
        >>> print(create_markdown_table(headers, rows))
        | Product | Quantity | Unit |
        |---------|----------|------|
        | Lammen  | 2        | Box  |
        | GLUCOSE | 1        | Box  |
    """
    if not headers or not rows:
        return ""

    # Default alignments to left if not provided
    if alignments is None:
        alignments = ['left'] * len(headers)

    # Calculate column widths
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    # Create header row
    header_row = "| " + " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers)) + " |"

    # Create separator row
    separators = []
    for i, align in enumerate(alignments):
        width = col_widths[i]
        if align == 'left':
            sep = '-' * width
        elif align == 'right':
            sep = '-' * (width - 1) + ':'
        elif align == 'center':
            sep = ':' + '-' * (width - 2) + ':'
        else:
            sep = '-' * width
        separators.append(sep)

    separator_row = "| " + " | ".join(separators) + " |"

    # Create data rows
    data_rows = []
    for row in rows:
        formatted_cells = []
        for i, cell in enumerate(row):
            cell_str = str(cell)
            if alignments[i] == 'right':
                formatted_cells.append(cell_str.rjust(col_widths[i]))
            else:
                formatted_cells.append(cell_str.ljust(col_widths[i]))
        data_rows.append("| " + " | ".join(formatted_cells) + " |")

    # Combine all rows
    table = "\n".join([header_row, separator_row] + data_rows)

    return table


def create_summary_stats(stats: Dict[str, Any]) -> str:
    """
    Create summary statistics display.

    Args:
        stats: Dictionary of statistics to display

    Returns:
        Formatted summary string

    Example:
        >>> stats = {"Total Items": 25, "Items Needed": 10, "Sufficient": 15}
        >>> print(create_summary_stats(stats))
        **Summary:**
        - Total Items: 25
        - Items Needed: 10
        - Sufficient: 15
    """
    lines = ["**Summary:**"]
    for key, value in stats.items():
        lines.append(f"- {key}: {value}")

    return "\n".join(lines)


# ============================================================================
# ERROR MESSAGES
# ============================================================================

def create_error_message(error_type: str, details: str, suggestions: List[str] = None) -> str:
    """
    Create formatted error message.

    Args:
        error_type: Type of error
        details: Error details
        suggestions: List of suggested solutions

    Returns:
        Formatted error message
    """
    message = f"❌ **{error_type}**\n\n{details}"

    if suggestions:
        message += "\n\n**Possible solutions:**"
        for i, suggestion in enumerate(suggestions, 1):
            message += f"\n{i}. {suggestion}"

    return message
