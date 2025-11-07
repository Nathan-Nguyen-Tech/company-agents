# Data Directory

This directory contains data files organized by agent type. Each agent has its own subdirectory with sample data and data generation scripts.

## Structure

```
data/
├── README.md (this file)
└── <agent_name>/
    ├── <agent_name>_YYYY_MM.xlsx    # Monthly data files
    ├── <agent_name>_YYYY_MM.csv     # CSV format alternative
    └── create_sample_data.py        # Sample data generator
```

## Current Agents

### Sales Agent

**Location:** `data/sales/`

**Data Files:**
- `sales_2024_10.xlsx` - October 2024 sales data (307 records, ~9.2B VND revenue)
- `sales_2024_11.xlsx` - November 2024 sales data (288 records, ~8.6B VND revenue)
- `sales_2024_11.csv` - Same as above in CSV format

**Required Columns:**
- `date` (YYYY-MM-DD) - Transaction date
- `product` (string) - Product name
- `quantity` (int) - Quantity sold
- `unit_price` (float) - Price per unit

**Optional Columns:**
- `customer_id` (string) - Customer identifier
- `region` (string) - Sales region (North/South/Central)

**Generate Sample Data:**
```bash
cd data/sales
python create_sample_data.py
```

## Adding Your Own Data

### File Naming Convention

Data files must follow this naming pattern:
```
<agent_name>_YYYY_MM.<extension>
```

**Examples:**
- `sales_2024_12.xlsx` - December 2024 sales
- `hr_2024_11.csv` - November 2024 HR data
- `finance_2025_01.xlsx` - January 2025 finance data

### Supported Formats

- **Excel (.xlsx)** - Preferred for complex data
- **CSV (.csv)** - Good for simple tabular data

### Data Requirements

Each agent may have specific column requirements. Check the agent's `config.yaml` file for:
- Required columns
- Optional columns
- Column name alternatives (Vietnamese/English support)
- Data types and formats

### Creating Data for New Agents

When you create a new agent using the Agent Generator, it will automatically:
1. Create a subdirectory: `data/<agent_name>/`
2. Generate a `create_sample_data.py` script
3. Create sample data files for testing

**Steps:**
```bash
# After creating agent with /create-agent or agent_generator.py

# 1. Navigate to agent data folder
cd data/<agent_name>

# 2. Generate sample data
python create_sample_data.py

# 3. Verify files created
ls
```

## Data Privacy & Security

### Important Notes

- **Never commit sensitive data** to version control
- The `.gitignore` includes `*.xlsx` and `*.csv` by default
- Sample data is randomly generated and contains no real information
- Use `.env` file for any data source credentials (database, API)

### Best Practices

1. **Development:**
   - Use generated sample data for testing
   - Keep sample data small (< 1000 rows)

2. **Production:**
   - Store real data outside the repository
   - Use environment variables for data paths
   - Consider database integration for large datasets

3. **Data Handling:**
   - Validate data before processing
   - Clean and normalize column names
   - Handle missing values appropriately
   - Log data quality issues

## Data Format Examples

### Sales Data Example

```csv
date,product,quantity,unit_price,customer_id,region
2024-10-01,Laptop,2,15000000,C001,North
2024-10-01,Phone,1,8000000,C002,South
2024-10-02,Tablet,3,5000000,C003,Central
```

### HR Data Example

```csv
date,employee_id,name,department,salary,status
2024-10-01,E001,Nguyen Van A,IT,25000000,Active
2024-10-01,E002,Tran Thi B,Sales,20000000,Active
```

### Finance Data Example

```csv
date,transaction_id,category,amount,description
2024-10-01,T001,Revenue,50000000,Product sales
2024-10-02,T002,Expense,10000000,Office supplies
```

## Troubleshooting

### "No data file found"

**Cause:** Agent can't find data file for requested month/year

**Solutions:**
1. Check file naming: `<agent_name>_YYYY_MM.xlsx`
2. Verify file is in correct directory: `data/<agent_name>/`
3. Generate sample data: `python create_sample_data.py`

### "Missing required columns"

**Cause:** Data file doesn't have required columns

**Solutions:**
1. Check agent's `config.yaml` for required columns
2. Verify column names match (case-sensitive)
3. Check for alternative column names (Vietnamese/English)

### "Encoding error"

**Cause:** Unicode characters in data (Vietnamese text)

**Solutions:**
1. Ensure Excel files are UTF-8 encoded
2. For CSV, save with UTF-8 encoding
3. Use `encoding='utf-8'` when reading CSV in Python

### "Data validation failed"

**Cause:** Invalid data types or values

**Solutions:**
1. Check date format: YYYY-MM-DD
2. Verify numeric columns contain numbers
3. Remove empty rows
4. Check for special characters in IDs

## Integration with Agents

### How Agents Find Data

1. Agent receives request for specific month/year
2. Searches `data/<agent_name>/` directory
3. Looks for file matching `<agent_name>_YYYY_MM.xlsx` or `.csv`
4. Loads and validates data
5. Processes and generates report

### Data Flow

```
data/<agent_name>/
  └── <agent_name>_YYYY_MM.xlsx
         ↓
    agent.find_data(month, year)
         ↓
    agent.load_data(file_path)
         ↓
    agent.analyze_data(df, month, year)
         ↓
    reports/<agent_name>_report_MM_YYYY.md
```

## Future Enhancements

### Planned Features

- [ ] Database integration (PostgreSQL, MySQL)
- [ ] API data fetching
- [ ] Real-time data streaming
- [ ] Data versioning
- [ ] Automated data validation
- [ ] Data quality dashboard

### Database Integration Example

```python
# Future: agents/<agent_name>/agent.py
def find_data(self, month, year):
    # Option 1: File-based (current)
    if self.use_files:
        return self._find_file(month, year)

    # Option 2: Database (future)
    elif self.use_database:
        return self._fetch_from_db(month, year)

    # Option 3: API (future)
    elif self.use_api:
        return self._fetch_from_api(month, year)
```

## Support

For data-related issues:
1. Check agent's `config.yaml` for column requirements
2. Review this README for formatting guidelines
3. Verify sample data generator works
4. Check agent logs for specific errors

---

**Note:** This is a living document. Update as new agents and data formats are added.
