"""
Unit tests cho Sales Agent
"""

import pytest
import pandas as pd
from pathlib import Path
import sys
from datetime import datetime

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.sales_agent import SalesReportAgent
from agents.sales_agent.tools import (
    format_currency,
    format_percentage,
    calculate_growth_rate,
    detect_column_names,
    validate_data,
    clean_data,
    add_calculated_columns
)


class TestSalesAgentTools:
    """Test helper functions"""

    def test_format_currency(self):
        """Test currency formatting"""
        assert format_currency(1000000) == "1,000,000 ₫"
        assert format_currency(0) == "0 ₫"
        assert format_currency(123456789) == "123,456,789 ₫"

    def test_format_percentage(self):
        """Test percentage formatting"""
        assert format_percentage(15.5) == "15.50%"
        assert format_percentage(0) == "0.00%"
        assert format_percentage(100.123) == "100.12%"

    def test_calculate_growth_rate(self):
        """Test growth rate calculation"""
        # Normal growth
        assert calculate_growth_rate(110, 100) == 10.0

        # Negative growth
        assert calculate_growth_rate(90, 100) == -10.0

        # Zero previous
        assert calculate_growth_rate(100, 0) == 100.0

        # Both zero
        assert calculate_growth_rate(0, 0) == 0.0

    def test_detect_column_names(self):
        """Test column name detection"""
        df = pd.DataFrame({
            'ngay': ['2024-01-01'],
            'san_pham': ['Product A'],
            'so_luong': [10],
            'gia': [100000]
        })

        column_mapping = {
            'date': ['date', 'ngay', 'ngày'],
            'product': ['product', 'san_pham', 'sản phẩm'],
            'quantity': ['quantity', 'so_luong', 'số lượng'],
            'unit_price': ['unit_price', 'gia', 'giá']
        }

        detected = detect_column_names(df, column_mapping)

        assert 'date' in detected
        assert detected['date'] == 'ngay'
        assert detected['product'] == 'san_pham'
        assert detected['quantity'] == 'so_luong'
        assert detected['unit_price'] == 'gia'

    def test_validate_data(self):
        """Test data validation"""
        df = pd.DataFrame({
            'date': ['2024-01-01'],
            'product': ['Product A']
        })

        # Should be valid
        is_valid, missing = validate_data(df, ['date', 'product'])
        assert is_valid
        assert len(missing) == 0

        # Should be invalid
        is_valid, missing = validate_data(df, ['date', 'product', 'quantity'])
        assert not is_valid
        assert 'quantity' in missing

    def test_add_calculated_columns(self):
        """Test adding calculated columns"""
        df = pd.DataFrame({
            'date': pd.to_datetime(['2024-10-01', '2024-10-02']),
            'product': ['Product A', 'Product B'],
            'quantity': [2, 3],
            'unit_price': [100000, 200000]
        })

        column_map = {
            'date': 'date',
            'quantity': 'quantity',
            'unit_price': 'unit_price'
        }

        result = add_calculated_columns(df, column_map)

        # Should have revenue column
        assert 'revenue' in result.columns
        assert result.loc[0, 'revenue'] == 200000
        assert result.loc[1, 'revenue'] == 600000

        # Should have time columns
        assert 'day_of_week' in result.columns
        assert 'week_number' in result.columns
        assert 'day' in result.columns


class TestSalesAgent:
    """Test Sales Agent class"""

    @pytest.fixture
    def agent(self, tmp_path):
        """Create agent with temporary directories"""
        data_dir = tmp_path / "data"
        output_dir = tmp_path / "reports"

        data_dir.mkdir()
        output_dir.mkdir()

        return SalesReportAgent(
            data_dir=str(data_dir),
            output_dir=str(output_dir)
        )

    @pytest.fixture
    def sample_data(self):
        """Create sample DataFrame"""
        return pd.DataFrame({
            'date': pd.date_range('2024-10-01', periods=10),
            'product': ['Laptop'] * 5 + ['Phone'] * 5,
            'quantity': [1, 2, 1, 3, 2, 1, 1, 2, 1, 1],
            'unit_price': [25000000] * 5 + [10000000] * 5,
            'customer_id': [f'C{i:04d}' for i in range(1, 11)],
            'region': ['North', 'South'] * 5
        })

    def test_agent_initialization(self, agent):
        """Test agent initializes correctly"""
        assert agent.data_dir.exists()
        assert agent.output_dir.exists()
        assert agent.config is not None

    def test_find_sales_data_not_found(self, agent):
        """Test when data file doesn't exist"""
        result = agent.find_sales_data(10, 2024)
        assert result is None

    def test_find_sales_data_found(self, agent, tmp_path, sample_data):
        """Test when data file exists"""
        # Create sample file
        data_file = agent.data_dir / "sales_2024_10.xlsx"
        sample_data.to_excel(data_file, index=False)

        result = agent.find_sales_data(10, 2024)
        assert result is not None
        assert result == data_file

    def test_load_data_excel(self, agent, tmp_path, sample_data):
        """Test loading Excel file"""
        # Create sample file
        data_file = agent.data_dir / "sales_2024_10.xlsx"
        sample_data.to_excel(data_file, index=False)

        df = agent.load_data(data_file)
        assert df is not None
        assert len(df) == len(sample_data)

    def test_load_data_csv(self, agent, tmp_path, sample_data):
        """Test loading CSV file"""
        # Create sample file
        data_file = agent.data_dir / "sales_2024_10.csv"
        sample_data.to_csv(data_file, index=False)

        df = agent.load_data(data_file)
        assert df is not None
        assert len(df) == len(sample_data)

    def test_analyze_data(self, agent, sample_data):
        """Test data analysis"""
        analysis = agent.analyze_data(sample_data, 10, 2024)

        assert analysis is not None
        assert 'total_revenue' in analysis
        assert 'total_orders' in analysis
        assert 'average_order_value' in analysis
        assert 'top_products' in analysis

        # Check metrics
        assert analysis['total_revenue'] > 0
        assert analysis['total_orders'] == len(sample_data)

    def test_full_run_with_data(self, agent, sample_data):
        """Test full run with sample data"""
        # Create sample file
        data_file = agent.data_dir / "sales_2024_10.xlsx"
        sample_data.to_excel(data_file, index=False)

        # Run agent
        result = agent.run(10, 2024)

        # Check result
        assert result['success'] is True
        assert 'report_path' in result
        assert 'chart_paths' in result
        assert 'analysis' in result

        # Check report file exists
        report_path = Path(result['report_path'])
        assert report_path.exists()

    def test_run_without_data(self, agent):
        """Test run when data file doesn't exist"""
        result = agent.run(10, 2024)

        assert result['success'] is False
        assert 'message' in result


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
