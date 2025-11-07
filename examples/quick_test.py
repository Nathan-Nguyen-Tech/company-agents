# -*- coding: utf-8 -*-
"""
Quick test - minimal output for Windows
"""
import sys
import os

# Force UTF-8 encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from pathlib import Path
# Add parent directory to path so we can import from agents
sys.path.insert(0, str(Path(__file__).parent.parent))

# Suppress emoji output from agent
os.environ['NO_EMOJI'] = '1'

from agents.sales_agent import SalesReportAgent

print("Testing Sales Agent...")
print()

try:
    # Create agent (data is now organized by agent in data/sales/)
    agent = SalesReportAgent(data_dir="./data/sales", output_dir="./reports")

    # Test October
    print("Running report for October 2024...")
    result = agent.run(10, 2024)

    if result['success']:
        print(f"SUCCESS! Report saved to: {result['report_path']}")
        print(f"Total Revenue: {result['analysis']['total_revenue']:,.0f} VND")
        print(f"Charts created: {len(result['chart_paths'])}")
    else:
        print(f"FAILED: {result['message']}")
        sys.exit(1)

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nTest completed successfully!")
print("Check the reports/ folder for output files.")
