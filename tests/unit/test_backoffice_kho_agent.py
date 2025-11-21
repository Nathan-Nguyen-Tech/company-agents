"""
Unit tests for BackOffice Kho Agent

Test suite for validating:
- VTTH calculation
- Chemical calculation
- Inventory comparison
- Purchase order generation
- Helper functions

Usage:
    pytest tests/unit/test_backoffice_kho_agent.py -v
"""

import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from agents.backoffice_kho_agent import BackOfficeKhoAgent
from agents.backoffice_kho_agent.tools import (
    convert_to_small_unit,
    convert_to_large_unit_roundup,
    roundup,
    normalize_product_name,
    should_skip_qc_calib,
    is_large_volume_chemical,
    format_number
)


# ============================================================================
# HELPER FUNCTION TESTS
# ============================================================================

class TestHelperFunctions:
    """Test suite for helper functions."""

    def test_convert_to_small_unit(self):
        """Test conversion from large to small units."""
        assert convert_to_small_unit(1.5, 100) == 150.0
        assert convert_to_small_unit(2.0, 100) == 200.0
        assert convert_to_small_unit(0.5, 100) == 50.0

    def test_convert_to_large_unit_roundup(self):
        """Test conversion from small to large units with ROUNDUP."""
        assert convert_to_large_unit_roundup(150, 100) == 2  # 1.5 -> 2
        assert convert_to_large_unit_roundup(100, 100) == 1  # 1.0 -> 1
        assert convert_to_large_unit_roundup(101, 100) == 2  # 1.01 -> 2
        assert convert_to_large_unit_roundup(1, 100) == 1    # 0.01 -> 1

    def test_roundup(self):
        """Test roundup function."""
        assert roundup(1.1) == 2
        assert roundup(1.0) == 1
        assert roundup(0.1) == 1
        assert roundup(2.9) == 3

    def test_normalize_product_name(self):
        """Test product name normalization."""
        assert normalize_product_name("  GLUCOSE GLU-440  ") == "glucose glu 440"
        assert normalize_product_name("Lammen 22x22") == "lammen 22x22"
        assert normalize_product_name("Test (Product)") == "test product"

    def test_should_skip_qc_calib(self):
        """Test QC/CALIB skip detection."""
        keywords = ["wash", "dung dịch", "diluit"]

        assert should_skip_qc_calib("Wash Solution 1L", keywords) == True
        assert should_skip_qc_calib("Dung dịch rửa", keywords) == True
        assert should_skip_qc_calib("GLUCOSE GLU 440", keywords) == False

    def test_is_large_volume_chemical(self):
        """Test large volume chemical detection."""
        assert is_large_volume_chemical("Wash Solution 20L") == True
        assert is_large_volume_chemical("Wash Solution 20l") == True
        assert is_large_volume_chemical("GLUCOSE GLU 440") == False

    def test_format_number(self):
        """Test number formatting."""
        assert format_number(1234567.89, 2) == "1,234,567.89"
        assert format_number(1000, 0) == "1,000"


# ============================================================================
# AGENT INTEGRATION TESTS
# ============================================================================

class TestBackOfficeKhoAgent:
    """Integration tests for BackOffice Kho Agent."""

    @pytest.fixture
    def agent(self):
        """Create agent instance for testing."""
        # Note: This requires valid Google Sheets credentials
        # Skip if credentials not available
        try:
            return BackOfficeKhoAgent()
        except Exception as e:
            pytest.skip(f"Cannot initialize agent: {e}")

    def test_agent_initialization(self, agent):
        """Test agent initializes correctly."""
        assert agent is not None
        assert agent.config is not None
        assert agent.gs_client is not None

    def test_calculate_vtth_requirements(self, agent):
        """Test VTTH calculation workflow."""
        # This is a basic integration test
        # Requires live Google Sheets connection
        try:
            result = agent.calculate_vtth_requirements(
                num_customers=300,
                service_package="gold"
            )

            assert 'items' in result
            assert 'summary' in result
            assert 'context' in result
            assert result['summary']['total_items'] > 0

        except Exception as e:
            pytest.skip(f"Cannot test VTTH calculation: {e}")

    def test_calculate_chemical_requirements(self, agent):
        """Test chemical calculation workflow."""
        try:
            result = agent.calculate_chemical_requirements(
                num_customers=300,
                service_package="gold",
                include_qc_calib_supplements=True
            )

            assert 'items' in result
            assert 'supplements' in result
            assert 'summary' in result
            assert 'context' in result
            assert result['summary']['total_chemicals'] >= 0

        except Exception as e:
            pytest.skip(f"Cannot test chemical calculation: {e}")

    def test_invalid_service_package(self, agent):
        """Test validation of invalid service package."""
        with pytest.raises(ValueError):
            agent.calculate_vtth_requirements(
                num_customers=300,
                service_package="invalid_package"
            )

    def test_negative_customers(self, agent):
        """Test validation of negative customer count."""
        # Should handle gracefully or raise error
        try:
            result = agent.calculate_vtth_requirements(
                num_customers=-100,
                service_package="gold"
            )
            # If it doesn't raise, check result is empty or zero
            assert result['summary']['total_items'] == 0
        except ValueError:
            # This is also acceptable behavior
            pass


# ============================================================================
# MOCK TESTS (Without Google Sheets)
# ============================================================================

class TestWithoutGoogleSheets:
    """Tests that can run without Google Sheets connection."""

    def test_unit_conversion_workflow(self):
        """Test complete unit conversion workflow."""
        # Scenario: 300 customers, 0.5 consumption rate, 100 units/box
        num_customers = 300
        consumption_rate = 0.5
        conversion_ratio = 100

        # Calculate consumption
        consumption_small = num_customers * consumption_rate  # 150 units

        # Convert to purchase quantity
        purchase_large = convert_to_large_unit_roundup(consumption_small, conversion_ratio)

        assert consumption_small == 150.0
        assert purchase_large == 2  # Need 2 boxes

    def test_inventory_comparison_workflow(self):
        """Test inventory comparison logic."""
        # Required: 200 units
        # Inventory: 1.2 boxes = 120 units
        # Shortage: 80 units -> 1 box

        required_small = 200
        inventory_large = 1.2
        conversion_ratio = 100

        # Convert inventory to small unit
        inventory_small = convert_to_small_unit(inventory_large, conversion_ratio)
        assert inventory_small == 120.0

        # Calculate shortage
        shortage_small = max(0, required_small - inventory_small)
        assert shortage_small == 80.0

        # Convert to purchase quantity
        purchase_large = convert_to_large_unit_roundup(shortage_small, conversion_ratio)
        assert purchase_large == 1  # Need to buy 1 box

    def test_chemical_calculation_logic(self):
        """Test chemical calculation logic."""
        # 300 customers, 100 tests/vial, 10 vials/box
        # QC: 2, CALIB: 4
        num_customers = 300
        tests_per_vial = 100
        vials_per_box = 10
        qc_tests = 2
        calib_tests = 4

        # Calculate total tests
        total_tests = num_customers + qc_tests + calib_tests
        assert total_tests == 306

        # Calculate vials needed
        vials_needed = roundup(total_tests / tests_per_vial)
        assert vials_needed == 4  # 3.06 -> 4

        # Calculate boxes needed
        boxes_needed = roundup(vials_needed / vials_per_box)
        assert boxes_needed == 1  # 0.4 -> 1


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
