# BackOffice Kho Agent

**Version:** 2.0.0
**Last Updated:** 2025-11-19

Automated purchasing assistant for medical laboratory - calculates supply requirements, compares with Google Sheets inventory, and generates purchase orders.

---

## 🎯 What It Does

1. **Calculate VTTH (Medical Supplies)** - Based on customer volume and service package
2. **Calculate Chemicals** - Including QC/Calibration requirements
3. **Compare with Inventory** - Uses Google Sheets "Inventory" sheet automatically
4. **Generate Purchase Orders** - Creates formatted POs in Google Sheets

---

## 🚀 For Claude Desktop Users

### Quick Start

Just say what you need:

```
"Tạo phiếu mua hàng cho 100 khách gói đồng"
"Create purchase order for 300 customers, gold package"
```

Claude will automatically:
1. Calculate VTTH requirements
2. Load inventory from Google Sheets
3. Compare and identify what to purchase
4. Generate purchase order

**No file paths needed. No uploads. Just works.** ✅

### Service Packages

| Code | Vietnamese | English |
|------|-----------|---------|
| `basic` | Gói đồng | Bronze Package |
| `gold` | Gói vàng | Gold Package |
| `silver` | Gói bạc | Silver Package |

**Examples:**
- "Tạo PO cho 200 khách gói vàng"
- "Calculate VTTH for 50 customers, bronze package"
- "Generate purchase order for 100 customers with silver package"

---

## 📊 Google Sheets Structure

**Spreadsheet ID:** `1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800`

**Required Sheets:**
1. `VTTH` - Medical supplies master data
2. `Hoa Chat Chi Tiet` - Chemical details and package markers
3. `Hoa Chat` - Chemical QC/CALIB lookup
4. `Inventory` - **Current inventory levels** (auto-loaded by agent)
5. `Phiếu Mua Hàng` - Purchase order metadata
6. `Chi Tiết Phiếu Mua Hàng` - Purchase order line items
7. `Phiếu mua hàng mẫu version 1` - PO template

---

## 🔧 Inventory Management

### The "Inventory" Sheet

**Location:** Same spreadsheet as above
**Format:**
```
product_name | quantity | unit | last_updated | notes
-------------|----------|------|--------------|-------
Lọ đựng nước tiểu | 217 | lọ | 2025-11-18 |
Băng cá nhân | 623 | hộp | 2025-11-18 |
```

**Required columns:**
- `product_name` - Must match master data names
- `quantity` - Current stock level (can be decimal like 2.5)

**Optional columns:**
- `unit`, `last_updated`, `notes`

### How to Update Inventory

1. Open Google Sheets (link above)
2. Go to "Inventory" sheet
3. Edit quantities
4. Save (auto-saves)

Next purchase order will use updated values automatically.

---

## 📋 MCP Tool Reference

### process_warehouse_request

**For Claude Desktop - all workflows use this single tool.**

#### Workflow 1: Calculate VTTH
```json
{
  "workflow": "calculate_vtth",
  "num_customers": 300,
  "service_package": "gold"
}
```

#### Workflow 2: Calculate Chemicals
```json
{
  "workflow": "calculate_chemicals",
  "num_customers": 300,
  "service_package": "gold",
  "include_qc_calib_supplements": true
}
```

#### Workflow 3: Compare Inventory
```json
{
  "workflow": "compare_inventory",
  "required_items_json": "[...]"
}
```
*Automatically loads from Google Sheets "Inventory" sheet.*

#### Workflow 4: Generate Purchase Order
```json
{
  "workflow": "generate_po",
  "items_to_purchase_json": "[...]",
  "requester_name": "Laboratory Manager"
}
```

#### Workflow 5: List Purchase Orders
```json
{
  "workflow": "list_po",
  "limit": 10
}
```

---

## ⚙️ Configuration

**File:** `agents/backoffice_kho_agent/config.yaml`

**Key Settings:**
```yaml
service_packages:
  gold:
    name: "Gói vàng"
    english_name: "Gold Package"
  basic:
    name: "Gói đồng"
    english_name: "Bronze Package"
  silver:
    name: "Gói bạc"
    english_name: "Silver Package"

google_sheets:
  spreadsheet_id: "1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800"
  sheets:
    inventory: "Inventory"  # ← Auto-loaded for inventory comparison
```

---

## 🧪 Testing

### Test with Claude Desktop

1. Open Claude Desktop
2. Say: `"Tạo phiếu mua hàng cho 10 khách gói đồng"`
3. Verify:
   - ✅ Calculates 28 VTTH items
   - ✅ Loads inventory from Google Sheets
   - ✅ Compares and identifies items to purchase
   - ✅ Creates PO with ID `Phiếu_YYYYMMDD_HHMMSS`

### Test Inventory Loading

```python
from agents.backoffice_kho_agent import BackOfficeKhoAgent

agent = BackOfficeKhoAgent()
inventory_df = agent._load_inventory_from_sheets()
print(f"Loaded {len(inventory_df)} items from Google Sheets")
```

---

## ⚠️ Critical Business Rules

### Rule #1: Unit Conversion

**ALWAYS compare in smallest unit, then convert to purchase quantity.**

```python
# Step 1: Convert inventory to small unit
inventory_small = inventory_large × conversion_ratio

# Step 2: Calculate shortage
shortage_small = max(0, required_small - inventory_small)

# Step 3: Convert to purchase (ROUNDUP)
purchase_large = ⌈shortage_small ÷ conversion_ratio⌉
```

### Rule #2: Chemical Filtering

**Two-Sheet Process:**
1. Filter from "Hoa Chat Chi Tiet" (has type and package markers)
2. Lookup QC/CALIB from "Hoa Chat" (has QC/CALIB counts)

### Rule #3: Purchase Order Format

- Copy from template (preserves formatting)
- Use large units only (Box, Bottle, Container)
- ROUNDUP all quantities (no decimals)
- Include metadata for tracking

---

## 🔍 Troubleshooting

### "WorksheetNotFound: Inventory"

**Problem:** Sheet doesn't exist or wrong name

**Solution:**
1. Open Google Sheets
2. Create sheet named exactly `Inventory` (case-sensitive)
3. Add headers: `product_name`, `quantity`
4. Import data using `setup_inventory_sheet.py`

### "No data in Inventory sheet"

**Problem:** Sheet is empty

**Solution:**
```bash
python setup_inventory_sheet.py
```
This imports data from `tonkho_clean.xlsx` to Google Sheets.

### "Invalid service package"

**Problem:** Package name not recognized

**Valid inputs:**
- Codes: `basic`, `gold`, `silver`
- Vietnamese: `gói đồng`, `gói vàng`, `gói bạc`
- English: `bronze package`, `gold package`, `silver package`

### "Product not found in inventory"

**Problem:** Product name doesn't match

**Solution:**
- Check spelling in Google Sheets "Inventory" sheet
- Product names must match VTTH/Chemical master data exactly
- Agent attempts fuzzy matching automatically

---

## 📚 Additional Documentation

- **Quick Start:** `CLAUDE_DESKTOP_QUICK_GUIDE.md`
- **Inventory Setup:** `INVENTORY_SHEET_SETUP_COMPLETE.md`
- **Migration Summary:** `GOOGLE_SHEETS_INVENTORY_MIGRATION_SUMMARY.md`
- **Requirements:** `BackOffice_Kho_Requirements_v2.md`

---

## 🔐 Security

- Service account auth via `Config/service-account-key.json`
- Spreadsheet shared with service account email
- All data stored in Google Sheets (no local storage)
- Audit trail maintained for all operations

---

## 📝 Version History

### v2.0.0 (2025-11-19)
- ✅ **BREAKING:** Removed local file support entirely
- ✅ Inventory ONLY from Google Sheets "Inventory" sheet
- ✅ Simplified agent and MCP server code
- ✅ Improved Claude Desktop integration
- ✅ Updated all documentation

### v1.0.0 (2025-02-07)
- Initial release with file-based inventory

---

**For Claude Desktop Users:** This is all you need to know. Just talk to Claude naturally and it will handle the rest! 🚀
