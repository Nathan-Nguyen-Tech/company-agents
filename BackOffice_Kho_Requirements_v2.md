# BackOffice_Kho - Business Requirements for Agent Creation

> **Agent Type**: Warehouse Purchasing Automation System for Medical Laboratory
>
> **Purpose**: Automated calculation of supply needs, inventory comparison, and purchase order generation

---

## 🎯 SYSTEM PURPOSE

An intelligent purchasing assistant for medical laboratories that:

- **Calculates supply requirements** based on customer volume and service packages
- **Calculates chemical requirements** including QC/Calibration tests
- **Compares with current inventory** to determine purchase needs
- **Generates purchase orders** automatically with proper unit conversions
- **Maintains purchase history** for audit trail

---

## 📊 CORE WORKFLOWS

### **Workflow 1: Calculate VTTH (Medical Supplies)**

**Input**:
- Number of customers to service
- Service package type (Gold/Basic/Silver)

**Process**:
1. Filter supplies by service package
2. Calculate consumption: `customers × consumption_rate_per_customer`
3. Convert to purchase units (with ROUNDUP)

**Output**:
- List of supplies needed
- Quantities in both smallest unit (for accuracy) and largest unit (for purchasing)

**Example**:
```
Input: 300 customers, Gold Package
Output:
- Lammen 22x22: 150 pieces → 2 boxes
- Test tubes: 450 units → 5 boxes
- Cotton swabs: 90 units → 1 box
```

---

### **Workflow 2: Calculate Chemicals**

**Input**:
- Number of customers to service
- Service package type
- Optional: Add QC/Calibration supplements (YES/NO)

**Process**:
1. Filter chemicals by type "Running Samples" and package inclusion
2. Calculate total tests: `customer_tests + QC_tests + calibration_tests`
3. Calculate containers needed: `⌈total_tests ÷ tests_per_container⌉`
4. Determine purchase units (Box/Bottle/Container based on product type)
5. Optionally add QC/Calibration supplements:
   - ERBA PATH (QC serum): 2 vials
   - ERBA NORM Level-2 (QC serum): 2 vials
   - XL MULTICAL 4×3ml (Calibrator): 2 vials
   - HDL/LDL Cal (if HDL/LDL tests included): 1 vial

**Output**:
- List of chemicals needed
- Test breakdown (customer/QC/calibration)
- Container quantities (smallest unit)
- Purchase quantities (largest unit, ROUNDUP)

**Example**:
```
Input: 300 customers, Gold Package, Add QC/CALIB: YES

Output:
- GLUCOSE GLU 440:
  Customer tests: 300
  QC tests: 2
  Calibration tests: 4
  Total: 306 tests → 4 containers → 1 box

- ERBA PATH (QC supplement): 2 vials
- XL MULTICAL: 2 vials
```

**Special Rules**:
- Some chemicals have NO QC/Calibration requirements:
  - Wash solutions
  - Dilution solutions
  - Lyse reagents
  - Dye solutions
  - Cleaning solutions
- Large volume items (20L containers) use "Container" as purchase unit
- Regular chemicals use "Box" as purchase unit
- Liquid reagents use "Bottle" as purchase unit

---

### **Workflow 3: Compare with Inventory**

**Input**:
- Calculated supply/chemical requirements (from Workflow 1 or 2)
- Current inventory file (Excel or CSV format)

**Process**:
1. Read inventory file
2. Normalize product names for matching
3. **CRITICAL**: Convert inventory to smallest unit for comparison
   ```
   inventory_small_unit = inventory_large_unit × conversion_ratio
   ```
4. Compare using smallest unit:
   ```
   shortage_small_unit = max(0, required_small_unit - inventory_small_unit)
   ```
5. Convert shortage to purchase quantity (ROUNDUP):
   ```
   purchase_large_unit = ⌈shortage_small_unit ÷ conversion_ratio⌉
   ```
6. Classify each item:
   - **SUFFICIENT**: inventory ≥ required
   - **NEED TO PURCHASE**: 0 < inventory < required
   - **OUT OF STOCK**: inventory = 0

**Output**:
- **Table 1 - NEED TO PURCHASE**: Items with shortage + purchase quantities
- **Table 2 - SUFFICIENT STOCK**: Items with adequate inventory
- Summary statistics: Total items, items needing purchase, items sufficient

**Example**:
```
Lammen 22x22:
- Required: 200 pieces (2 boxes)
- Inventory: 120 pieces (1.2 boxes)
- Shortage: 80 pieces
- Purchase: ⌈80 ÷ 100⌉ = 1 box
- Status: NEED TO PURCHASE

GLUCOSE:
- Required: 150 containers (1.5 boxes)
- Inventory: 250 containers (2.5 boxes)
- Status: SUFFICIENT STOCK
```

**Why convert to smallest unit?**
- Inventory can be fractional (e.g., 1.5 boxes, 2.3 bottles)
- Comparing large units directly causes calculation errors
- Example error:
  ```
  ❌ WRONG: 1.5 boxes needed - 1.2 boxes inventory = 0.3 boxes → Purchase 1 box
  ✅ CORRECT: 150 pieces needed - 120 pieces inventory = 30 pieces → ⌈30÷100⌉ = 1 box

  (Results are same but first method fails in other cases!)
  ```

---

### **Workflow 4: Generate Purchase Order**

**Input**:
- Items needing purchase (from Workflow 3)
- Service package and customer context

**Process**:
1. Create new purchase order from standard template
2. Add timestamp to order name
3. Populate order with:
   - Order date and requester information
   - Context (customers, service package)
   - Line items with: item name, **large unit**, **purchase quantity (ROUNDUP)**
4. Save purchase order metadata for tracking
5. Save detailed line items for audit

**Output**:
- New purchase order document (in standard format)
- Metadata record (order number, date, summary)
- Detailed line items record

**Example Purchase Order**:
```
PURCHASE ORDER: PO_20250202_143052
Date: 02/02/2025
Requester: Laboratory Department
Purpose: Supplies for 300 customers - Gold Package

LINE ITEMS:
#  | Item Name        | Unit | Quantity | Purpose
---|------------------|------|----------|------------------
1  | Lammen 22x22     | Box  | 2        | Service 300 customers
2  | GLUCOSE GLU 440  | Box  | 1        | Service 300 customers
3  | Test Tubes       | Box  | 5        | Service 300 customers
...

Total Items: 15
Approval: ________________
```

**Critical Rules**:
- ALWAYS use large unit (Box, Bottle, Container)
- ALWAYS use ROUNDUP quantities (no decimals)
- NEVER use small units in purchase orders
- Preserve template formatting exactly

---

## 🔢 DATA REQUIREMENTS

### **Input Data Sources**

| Data Category | Required Fields | Examples |
|--------------|-----------------|----------|
| **VTTH (Supplies)** | Product name, consumption rate per customer, small unit, large unit, conversion ratio, service packages | Lammen: 0.5 pieces/customer, 100 pieces/box, Gold/Basic/Silver |
| **Chemicals** | Product name, container type, tests per container, QC requirements, calibration requirements, service packages | GLUCOSE: 100 tests/vial, 10 vials/box, QC: 2 tests, Calib: 4 tests |
| **QC/Calibration Info** | Chemical name, QC test count, calibration test count | GLUCOSE: QC 2, Calib 4 |
| **Service Packages** | Package name, included supplies list, included chemicals list | Gold: Full list, Basic: Reduced, Silver: Minimal |
| **Current Inventory** | Product name (standardized), quantity on hand, unit | Lammen: 1.2 boxes, GLUCOSE: 2.5 boxes |
| **Customer Volume** | Number of customers to service | 300, 150, 500 |

### **Data Attributes Needed**

**For Supplies/Chemicals**:
- Standardized product name
- Consumption definition (per customer or per test)
- Smallest unit of measure (pieces, vials, ml)
- Largest unit of measure (boxes, bottles, containers)
- Conversion ratio (e.g., 100 pieces = 1 box)
- Service package associations (which packages include this item)
- QC/Calibration requirements (for chemicals only)

**For Inventory**:
- Product name (must match master list)
- Quantity on hand
- Unit of measure (should be large unit)

**For Service Packages**:
- Package identifier (Gold, Basic, Silver)
- List of included supplies
- List of included chemicals

---

## ⚠️ CRITICAL BUSINESS RULES

### **Rule #1: Unit Conversion for Inventory Comparison**

**The Golden Rule**: ALWAYS compare using smallest unit, then convert to largest unit for purchase orders.

**Why?**
- Inventory quantities can be fractional (1.5 boxes, 2.3 bottles)
- Comparing with large units directly leads to calculation errors

**Correct Method**:
```
Step 1: Convert inventory to small unit
inventory_small = inventory_large × conversion_ratio
(Example: 1.2 boxes × 100 = 120 pieces)

Step 2: Calculate shortage in small unit
shortage_small = max(0, required_small - inventory_small)
(Example: 200 pieces - 120 pieces = 80 pieces)

Step 3: Convert to large unit for purchase (ROUNDUP)
purchase_large = ⌈shortage_small ÷ conversion_ratio⌉
(Example: ⌈80 ÷ 100⌉ = 1 box)
```

**Wrong Method (DO NOT USE)**:
```
❌ purchase = required_large - inventory_large
❌ purchase = ⌈required_large - inventory_large⌉

This fails when dealing with fractional units!
```

**Example Demonstrating the Difference**:
```
Scenario:
- Required: 320 pieces (3.2 boxes)
- Inventory: 150 pieces (1.5 boxes)
- Conversion: 100 pieces/box

✅ CORRECT:
shortage = 320 - 150 = 170 pieces
purchase = ⌈170 ÷ 100⌉ = 2 boxes

❌ WRONG (happens to be same result, but WRONG LOGIC):
shortage = 3.2 - 1.5 = 1.7 boxes
purchase = ⌈1.7⌉ = 2 boxes

Why correct method is safer:
In other scenarios, wrong method gives incorrect results!
```

---

### **Rule #2: Chemical Filtering Logic**

**The Process**:
1. Read chemical master data from "Chemical Details" sheet
2. Filter chemicals where:
   - Type = "Running Samples" (chạy mẫu)
   - Service package column has "x" marking
3. For each filtered chemical, lookup QC/Calibration info from "Chemical QC/CALIB" sheet
4. Calculate total tests = customer tests + QC tests + calibration tests

**Special Cases**:
- Chemicals with these keywords have NO QC/Calibration:
  - "wash", "dung dịch" (solution), "diluit", "lyse", "clean", "dye", "tiểu" (urine)
- Large volume chemicals (containing "20L" or "20l"):
  - Use "Container" as purchase unit instead of "Box"

**Why Two Sheets?**
- "Chemical Details" sheet: Has complete product list with type and package markings → Used for filtering
- "Chemical QC/CALIB" sheet: Has QC/Calibration test counts → Used for lookup only

**Common Mistake**:
- ❌ Filtering from "Chemical QC/CALIB" sheet → Missing type and package info → Wrong chemical list!

---

### **Rule #3: Purchase Order Format**

**Requirements**:
- MUST copy from existing template (preserves formatting)
- MUST use large unit only (Box, Bottle, Container)
- MUST use ROUNDUP on all quantities (no decimals, no fractions)
- MUST include proper metadata for tracking

**Purchase Order Structure**:
```
Header Section:
- Order number (auto-generated with timestamp)
- Order date
- Requester name and department
- Service context (customers, package)

Line Items:
- Sequential number
- Product name
- Purchase unit (large unit)
- Purchase quantity (integer, ROUNDUP)
- Purpose/notes

Footer:
- Total items count
- Approval signature line
```

**Why Use Large Units in Purchase Orders?**
- Cannot purchase partial boxes (0.5 box is impossible)
- Vendors sell in complete units only
- Warehouse receives in complete units
- Easier for approval and processing

---

## 📈 CALCULATIONS & FORMULAS

### **1. VTTH Calculation**

**Formula**:
```
Total consumption (small unit) = number_of_customers × consumption_rate_per_customer

Purchase quantity (large unit) = ⌈total_consumption ÷ conversion_ratio⌉
```

**Example**:
```
Product: Lammen 22x22
- Customers: 300
- Consumption rate: 0.5 pieces/customer
- Conversion: 100 pieces/box

Calculation:
- Total consumption = 300 × 0.5 = 150 pieces
- Purchase = ⌈150 ÷ 100⌉ = ⌈1.5⌉ = 2 boxes
```

---

### **2. Chemical Calculation**

**Formula**:
```
Customer tests = number_of_customers

QC tests = predefined_QC_count (usually 2, but 0 for wash/dilute solutions)

Calibration tests = predefined_calibration_count (usually 4, but 0 for wash/dilute solutions)

Total tests = customer_tests + QC_tests + calibration_tests

Containers needed = ⌈total_tests ÷ tests_per_container⌉

Purchase quantity = ⌈containers_needed ÷ containers_per_box⌉
```

**Example**:
```
Chemical: GLUCOSE GLU 440
- Customers: 300
- Tests per vial: 100
- Vials per box: 10
- QC tests: 2
- Calibration tests: 4

Calculation:
- Total tests = 300 + 2 + 4 = 306
- Vials needed = ⌈306 ÷ 100⌉ = ⌈3.06⌉ = 4 vials
- Boxes needed = ⌈4 ÷ 10⌉ = ⌈0.4⌉ = 1 box
```

**Example with No QC/CALIB**:
```
Chemical: Wash Solution 1L
- Customers: 300
- Tests per bottle: 500
- Bottles per case: 6
- QC tests: 0 (wash solution)
- Calibration tests: 0

Calculation:
- Total tests = 300 + 0 + 0 = 300
- Bottles needed = ⌈300 ÷ 500⌉ = ⌈0.6⌉ = 1 bottle
- Cases needed = ⌈1 ÷ 6⌉ = ⌈0.17⌉ = 1 case
```

---

### **3. Inventory Comparison**

**Formula**:
```
Step 1: Convert inventory to small unit
inventory_small = inventory_large × conversion_ratio

Step 2: Calculate shortage
shortage_small = max(0, required_small - inventory_small)

Step 3: Convert to purchase quantity
purchase_large = ⌈shortage_small ÷ conversion_ratio⌉

Step 4: Classify status
if inventory_small >= required_small:
    status = "SUFFICIENT STOCK"
else if inventory_small == 0:
    status = "OUT OF STOCK"
else:
    status = "NEED TO PURCHASE"
```

**Example**:
```
Product: Test Tubes
- Required: 450 units (4.5 boxes)
- Inventory: 180 units (1.8 boxes)
- Conversion: 100 units/box

Calculation:
- Inventory small unit = 1.8 × 100 = 180 units ✅
- Shortage = max(0, 450 - 180) = 270 units
- Purchase = ⌈270 ÷ 100⌉ = 3 boxes
- Status = "NEED TO PURCHASE"
```

**Comparison of Methods**:
```
Correct Method (compare small units):
450 units - 180 units = 270 units → 3 boxes ✅

Wrong Method (compare large units):
4.5 boxes - 1.8 boxes = 2.7 boxes → 3 boxes
(Same result but wrong logic! Fails in other cases)

Example where wrong method fails:
Required: 125 units (1.25 boxes)
Inventory: 50 units (0.5 boxes)

Correct: 125 - 50 = 75 units → ⌈75÷100⌉ = 1 box ✅
Wrong: 1.25 - 0.5 = 0.75 boxes → ⌈0.75⌉ = 1 box
(Same result by chance!)

But if:
Required: 125 units (1.25 boxes)
Inventory: 30 units (0.3 boxes)

Correct: 125 - 30 = 95 units → ⌈95÷100⌉ = 1 box ✅
Wrong: 1.25 - 0.3 = 0.95 boxes → ⌈0.95⌉ = 1 box
(Still same! But mathematically flawed approach)

The correct method is ALWAYS accurate, regardless of numbers.
```

---

## 📋 SERVICE PACKAGE DEFINITIONS

### **Package Types**

| Package Name | Coverage | Typical Items Count |
|--------------|----------|---------------------|
| **Gold Package (Gói vàng)** | Full comprehensive testing | ~25 VTTH items, ~21 chemicals |
| **Bronze Package (Gói đồng)** | Standard essential tests | ~15 VTTH items, ~12 chemicals |
| **Silver Package (Gói bạc)** | Minimal required tests | ~10 VTTH items, ~8 chemicals |

### **Package Characteristics**

**Gold Package (Gói vàng)**:
- Complete supply list
- All chemicals including specialty tests
- Full QC/Calibration requirements
- Suitable for: Comprehensive health screening

**Bronze Package (Gói đồng)**:
- Essential supplies only
- Core chemicals (no specialty tests)
- Standard QC/Calibration
- Suitable for: Routine health checkups

**Silver Package (Gói bạc)**:
- Minimal supplies
- Basic chemicals only
- Reduced QC/Calibration
- Suitable for: Specific targeted tests

### **How Packages Work**

Each supply/chemical in the master data has markings:
- Column "Gold Package": "x" if included, empty if not
- Column "Basic Package": "x" if included, empty if not
- Column "Silver Package": "x" if included, empty if not

When calculating for a package:
1. Filter items where the package column has "x"
2. Calculate based on filtered list only

---

## 📊 REPORT REQUIREMENTS

### **Report 1: VTTH Calculation Results**

**Format**: Summary table

| Column | Description | Example |
|--------|-------------|---------|
| #      | Sequential number | 1, 2, 3... |
| Product Name | Standardized name | Lammen 22x22 |
| Consumption (small unit) | Total needed | 150 pieces |
| Purchase (large unit) | Quantity to buy (ROUNDUP) | 2 boxes |
| Unit | Large unit name | Box |

**Context Info**:
- Number of customers
- Service package selected
- Total items count

---

### **Report 2: Chemical Calculation Results**

**Format**: Detailed breakdown table

| Column | Description | Example |
|--------|-------------|---------|
| #      | Sequential number | 1, 2, 3... |
| Chemical Name | Standardized name | GLUCOSE GLU 440 |
| Customer Tests | Tests for customers | 300 |
| QC Tests | Quality control tests | 2 |
| Calibration Tests | Calibration tests | 4 |
| Total Tests | Sum of all tests | 306 |
| Containers (small) | Containers needed | 4 vials |
| Purchase (large) | Quantity to buy (ROUNDUP) | 1 box |
| Unit | Large unit name | Box |

**Context Info**:
- Number of customers
- Service package selected
- QC/CALIB supplements included (YES/NO)
- Total chemicals count

---

### **Report 3: Inventory Comparison**

**Format**: Two-part report

**Part A - ITEMS NEEDING PURCHASE**:

| Column | Description | Display Format |
|--------|-------------|----------------|
| #      | Sequential number | 1, 2, 3... |
| Product Name | Standardized name | Plain text |
| Required (small) | Amount needed | 200 pieces |
| Inventory (small) | Current stock | 120 pieces |
| Shortage (small) | Difference | 80 pieces |
| Purchase (large) | Order quantity | 1 box |
| Status | Classification | NEED TO PURCHASE / OUT OF STOCK |

**Part B - ITEMS WITH SUFFICIENT STOCK**:

| Column | Description | Display Format |
|--------|-------------|----------------|
| #      | Sequential number | 1, 2, 3... |
| Product Name | Standardized name | Plain text |
| Required (small) | Amount needed | 100 pieces |
| Inventory (small) | Current stock | 250 pieces |
| Status | Classification | SUFFICIENT STOCK |

**Summary Statistics**:
- Total items checked
- Items needing purchase (count)
- Items with sufficient stock (count)
- Items out of stock (count)

---

### **Report 4: Purchase Order Document**

**Format**: Structured document

**Header Section**:
- Order number (with timestamp)
- Order date
- Requesting department
- Department code
- Service context (customers + package)

**Line Items Section**:

| Column | Description | Example |
|--------|-------------|---------|
| # | Line number | 1, 2, 3... |
| Item Name | Product name | Lammen 22x22 |
| Unit | Large unit | Box |
| Quantity | Purchase amount (ROUNDUP) | 2 |
| Purpose | Usage context | For 300 customers - Gold Package |

**Footer Section**:
- Total items count
- Approval signature line
- Date prepared
- Notes/special instructions

---

## 🔌 INTEGRATION REQUIREMENTS

### **1. Central Master Database**

**Connection Type**: Google Sheets (cloud-based spreadsheet)

**Data Access**:
- **Read**: Supply specifications, chemical specifications, QC/Calibration info, service package mappings
- **Frequency**: Real-time query per calculation request

**Sheets Structure**:
- "VTTH" sheet: Supply master data
- "Hoa Chat Chi Tiet" sheet: Chemical master data (for filtering)
- "Hoa Chat" sheet: QC/Calibration lookup data

**Data Fields Needed**:
- Product names (standardized)
- Consumption rates / test counts
- Unit conversion ratios
- Service package associations
- QC/Calibration requirements

---

### **2. Inventory Management System**

**Connection Type**: File upload (Excel or CSV)

**Data Exchange**:
- **Read**: Current inventory levels
- **Frequency**: Per inventory comparison request

**File Format Requirements**:
- Must contain: Product Name, Quantity, Unit
- Product names must match master data (or be normalizable)
- Quantity can be decimal (e.g., 1.5 boxes)

**Data Quality Needs**:
- Consistent product naming
- Valid numeric quantities
- Clear unit identification

---

### **3. Purchase Order Tracking System**

**Connection Type**: Google Sheets (cloud-based spreadsheet)

**Data Exchange**:
- **Write**: New purchase orders (as new sheets)
- **Write**: Purchase order metadata (summary info)
- **Write**: Purchase order line items (detailed list)
- **Frequency**: Upon purchase order creation

**Sheets Structure**:
- Individual purchase order sheets (copied from template)
- "Phiếu Mua Hàng" sheet: Metadata tracking
- "Chi Tiết Phiếu Mua Hàng" sheet: Line items tracking

**Purpose**:
- Historical tracking
- Audit trail
- Approval workflow
- Purchase pattern analysis

---

## 📑 GOOGLE SHEETS DATABASE STRUCTURE

### **Spreadsheet Overview**

**Spreadsheet ID**: `1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800`

**Authentication**: Service account JSON key at `D:\Compass_Coding\COMPASS_DESKTOP_AGENT\company-agents\Config\service-account-key.json`

---

### **Sheet 1: "VTTH" (Medical Supplies Master Data)**

**Purpose**: Master data for medical supplies (Vật Tư Tiêu Hao) with consumption rates and service package associations

**Total Columns**: 18

**Column Structure**:

| Column # | Column Name | Data Type | Description | Example |
|----------|-------------|-----------|-------------|---------|
| 0 | STT | Integer | Sequential number | 1, 2, 3... |
| 1 | Vật tư tiêu hao | String | Supply name | "Lammen 22x22" |
| 2 | Giá | Number | Price per unit | 150000 |
| 3 | Đơn vị tính | String | Large unit | "Hộp" (Box) |
| 4 | Số lượng vật tư trong 1 Đơn vị tính | Number | **Conversion ratio** (small units per large unit) | 100 |
| 5 | Quy cách | String | Specifications | "100 pieces/box" |
| 6 | Đơn giá (1 đơn vị) | Number | Unit price | 1500 |
| 7 | B2B-Gói đồng-Số lượng VTTH sử dụng | Number | Consumption rate for Bronze package | 0.5 |
| 8 | B2B-Gói đồng-Thành tiền (1 đơn vị) | Number | Cost for Bronze package | 750 |
| 9 | B2B-Gói vàng-Số lượng VTTH sử dụng | Number | Consumption rate for Gold package | 1.0 |
| 10 | B2B-Gói vàng-Thành tiền (1 đơn vị) | Number | Cost for Gold package | 1500 |
| 11 | B2B-Gói bạc-Số lượng VTTH sử dụng | Number | Consumption rate for Silver package | 0.3 |
| 12 | B2B-Gói bạc-Thành tiền (1 đơn vị) | Number | Cost for Silver package | 450 |
| 13 | B2C-Care 360-Số lượng VTTH sử dụng | Number | Consumption rate for Care 360 | 0.8 |
| 14 | B2C-Care 360-Thành tiền (1 đơn vị) | Number | Cost for Care 360 | 1200 |
| 15 | B2C-Care Planning-Số lượng VTTH sử dụng | Number | Consumption rate for Care Planning | 0.6 |
| 16 | B2C-Care Planning-Thành tiền (1 đơn vị) | Number | Cost for Care Planning | 900 |
| 17 | Ghi chú | String | Notes | "Special handling required" |

**Key Column Mappings for Workflow 1**:
- **Column 1**: Supply name
- **Column 4**: Conversion ratio (crucial for unit conversion)
- **Column 7**: Consumption rate per customer for Bronze package
- **Column 9**: Consumption rate per customer for Gold package
- **Column 11**: Consumption rate per customer for Silver package

**Usage Notes**:
- Consumption rates in columns 7, 9, 11 represent **units per customer**
- Empty consumption rate = item not included in that package
- Column 4 (conversion ratio) is critical for ROUNDUP calculations

---

### **Sheet 2: "Hoa Chat Chi Tiet" (Chemical Details - PRIMARY FILTERING SHEET)**

**Purpose**: **PRIMARY sheet for filtering chemicals** by type and service package. Contains complete chemical list with package associations.

**Total Columns**: 15

**Column Structure**:

| Column # | Column Name | Data Type | Description | Example |
|----------|-------------|-----------|-------------|---------|
| 0 | Mã Compass | String | Compass product code | "COMP-001" |
| 1 | Mã NCC | String | Supplier code | "TM-GLU-440" |
| 2 | Loại sản phẩm | String | Product category | "Hóa chất sinh hóa" |
| 3 | Tên xét nghiệm | String | **Chemical name** | "GLUCOSE GLU 440" |
| 4 | Danh mục | String | Category | "Sinh hóa máu" |
| 5 | Loại hóa chất | String | **Chemical type** | "Chạy mẫu" (Running Samples) |
| 6 | Loại xét nghiệm | String | Test type | "Định lượng" |
| 7 | Quy cách | String | Specifications | "10 vials/box" |
| 8 | Tổng thành tiền (VNĐ/ hộp) | Number | Total price per box | 2500000 |
| 9 | Số lọ (Lọ/hộp) | Number | **Vials per box** (conversion ratio) | 10 |
| 10 | Số test (test/lọ) | Number | **Tests per vial** | 100 |
| 11 | Đơn giá (test/lọ) | Number | Price per test | 250 |
| 12 | Gói vàng | String | **Gold package marker** | "x" or empty |
| 13 | Gói đồng | String | **Bronze package marker** | "x" or empty |
| 14 | Gói bạc | String | **Silver package marker** | "x" or empty |

**Key Column Mappings for Workflow 2**:
- **Column 5**: Chemical type - **MUST = "Chạy mẫu"** to be included
- **Column 12**: Gold package (Gói vàng) - "x" means included
- **Column 13**: Bronze package (Gói đồng) - "x" means included
- **Column 14**: Silver package (Gói bạc) - "x" means included
- **Column 3**: Chemical name (for matching with QC/CALIB sheet)
- **Column 9**: Vials per box (conversion ratio)
- **Column 10**: Tests per vial (for test calculations)

**Critical Usage Notes**:
- **THIS IS THE PRIMARY SHEET FOR FILTERING CHEMICALS**
- Filter by: Column 5 = "Chạy mẫu" AND package column has "x"
- After filtering, lookup QC/CALIB from "Hoa Chat" sheet
- Do NOT filter from "Hoa Chat" sheet (missing type and package info)

---

### **Sheet 3: "Hoa Chat" (Chemical QC/CALIB Lookup - SECONDARY REFERENCE SHEET)**

**Purpose**: **LOOKUP ONLY sheet** for QC and Calibration test requirements. Do NOT use for filtering chemical list!

**Total Columns**: 39

**Key Column Structure** (only relevant columns listed):

| Column # | Column Name | Data Type | Description | Example |
|----------|-------------|-----------|-------------|---------|
| 0 | STT | Integer | Sequential number | 1, 2, 3... |
| 1 | Danh mục | String | Category | "Sinh hóa máu" |
| 2 | Loại xét nghiệm | String | Test type | "GLUCOSE" |
| 3 | Diễn giải | String | Description | "Glucose test kit" |
| 4 | Số lượng khách | Number | Customer count (for reference) | 300 |
| 5 | Mã HC NCC | String | Supplier chemical code | "TM-GLU-440" |
| 6 | Quy cách | String | Specifications | "10 vials/box" |
| 7 | Giá hóa chất (Tiến Minh) | Number | Chemical price | 2500000 |
| 8 | Số lọ (Lọ/hộp) | Number | Vials per box | 10 |
| 9 | Số test (test/lọ) | Number | Tests per vial | 100 |
| 10 | Tổng số Test | Number | Total tests | 306 |
| 11 | Đơn giá (1 mẫu) | Number | Price per test | 250 |
| 12 | QC Mã HC QC | String | QC chemical code | "ERBA-PATH" |
| 13 | Giá QC | Number | QC price | 150000 |
| 14 | Quy cách(QC) | String | QC specifications | "2 vials" |
| 15 | Số lần sử dụng QC | Number | QC usage frequency | 1 |
| 16 | Số test cho 1 lần QC | Number | **QC tests per run** | 2 |
| 17 | Đơn giá QC (1 ngày) | Number | QC daily price | 5000 |
| 18 | Đơn giá QC (1 mẫu ) | Number | QC price per test | 100 |
| 19 | Mã NCC CALIB | String | Calibration supplier code | "XL-CAL-001" |
| 20 | Đơn giá CALIB | Number | Calibration price | 200000 |
| 21 | Quy cách CALIB | String | Calibration specifications | "4*3ml" |
| 22 | Dung tích (ml) CALIB | Number | Calibration volume (ml) | 12 |
| 23 | Số lần sử dụng CALIB | Number | Calibration usage frequency | 1 |
| 24 | Số test cho 1 lần calib | Number | **Calibration tests per run** | 4 |
| 25 | Đơn giá calib (1 lần) | Number | Calibration price per run | 50000 |
| 26 | Đơn giá CALIB (1 mẫu) | Number | Calibration price per test | 200 |
| ... | ... | ... | Additional pricing columns | ... |
| 35 | Gói đồng | String | Bronze package marker | "x" or empty |
| 36 | Gói vàng | String | Gold package marker | "x" or empty |
| 37 | Gói bạc | String | Silver package marker | "x" or empty |
| 38 | Care 360 | String | Care 360 package marker | "x" or empty |

**Key Column Mappings for QC/CALIB Lookup**:
- **Column 2**: Test name (for matching with "Hoa Chat Chi Tiet")
- **Column 16**: **Number of QC tests** to add
- **Column 24**: **Number of Calibration tests** to add

**Critical Usage Notes**:
- **DO NOT FILTER FROM THIS SHEET!** (Missing "Loại hóa chất" column)
- **USE ONLY FOR LOOKUP** after filtering from "Hoa Chat Chi Tiet"
- Match chemical names between sheets to get QC/CALIB counts
- Default values if not found: QC=2, Calibration=4
- Override to 0 if chemical name contains wash/dilute keywords

---

### **Sheet 4: "Phiếu Mua Hàng" (Purchase Order Metadata)**

**Purpose**: Tracking metadata for all purchase orders created by the system

**Total Columns**: 14

**Column Structure**:

| Column # | Column Name | Data Type | Description | Example |
|----------|-------------|-----------|-------------|---------|
| 0 | Mã Phiếu | String | **Purchase order ID** | "Phiếu_20250202_143052" |
| 1 | Ngày Lập | Date | Order creation date | "02/02/2025" |
| 2 | Người Đề Nghị | String | Requester name | "Phòng Xét Nghiệm" |
| 3 | Phòng Ban | String | Department | "Phòng XN" |
| 4 | Loại Mua Hàng | String | Purchase type | "VTTH/Hóa Chất" |
| 5 | Số Khách Hàng | Number | **Customer count** | 300 |
| 6 | Gói Dịch Vụ | String | **Service package** | "B2B-Gói vàng" |
| 7 | Nội Dung Yêu Cầu | String | Request description | "Mua cho 300 khách - Gói vàng" |
| 8 | Tổng Số Loại | Number | **Total item types** | 15 |
| 9 | Tổng Số Lượng | Number | **Total quantity** (in large units) | 8 |
| 10 | Trạng Thái | String | Order status | "Đã tạo", "Đã duyệt", "Hoàn thành" |
| 11 | Ghi Chú | String | Notes | "Copy từ template" |
| 12 | File Đính Kèm | String | Attachment URL | Link to sheet |
| 13 | Chi Tiết Phiếu Mua Hàng | String | Details reference | Sheet name |

**Usage Notes**:
- Each row = one purchase order
- Mã Phiếu (Column 0) matches the sheet name created
- Used for audit trail and historical tracking
- Tổng Số Lượng uses large units (boxes) after ROUNDUP

---

### **Sheet 5: "Chi Tiết Phiếu Mua Hàng" (Purchase Order Line Items)**

**Purpose**: Detailed line items for all purchase orders

**Total Columns**: 10

**Column Structure**:

| Column # | Column Name | Data Type | Description | Example |
|----------|-------------|-----------|-------------|---------|
| 0 | Tên Sản Phẩm | String | **Product name** | "Lammen 22x22" |
| 1 | Phiếu Mua Hàng | String | **Purchase order ID** | "Phiếu_20250202_143052" |
| 2 | Số Lượng | Number | **Quantity** (large unit, ROUNDUP) | 2 |
| 3 | ĐVT | String | **Unit** (large unit) | "Hộp" (Box) |
| 4 | Quy Cách | String | Specifications | "100 pieces/box" |
| 5 | Mục Đích Sử Dụng | String | Usage purpose | "Phục vụ 300 khách - Gói vàng" |
| 6 | Đơn Giá | Number | Unit price | 150000 |
| 7 | Thành Tiền | Number | Total price | 300000 |
| 8 | Nhà Cung Cấp | String | Supplier | "Tiến Minh" |
| 9 | Ghi Chú | String | Notes | "" |

**Usage Notes**:
- Multiple rows per purchase order (one row per line item)
- Column 2 (Số Lượng) always uses large units and is ROUNDUP
- Column 3 (ĐVT) must be large unit only (Hộp, Chai, Thùng)
- Used for detailed tracking and audit

---

### **Sheet 6: "Bảng giá nhà cung cấp" (Supplier Price List)**

**Purpose**: Price comparison across multiple suppliers

**Total Columns**: 20

**Column Structure**:

| Column # | Column Name | Data Type | Description | Example |
|----------|-------------|-----------|-------------|---------|
| 0 | MÃ | String | Product code | "COMP-001" |
| 1 | TÊN - COMPASS | String | Compass product name | "Lammen 22x22" |
| 2 | ĐVT | String | Unit | "Hộp" |
| 3 | Số lượng trong 1 đơn vị tính | Number | Quantity per unit | 100 |
| 4 | QUY CÁCH | String | Specifications | "100 pieces/box" |
| 5 | TÊN - LƯU THÀNH | String | Name at Luu Thanh supplier | "Lammen slide 22x22" |
| 6 | TÊN - TRẦN BÌNH MINH | String | Name at Tran Binh Minh supplier | "Lammen 22x22mm" |
| 7 | TÊN - THỜI THANH BÌNH | String | Name at Thoi Thanh Binh supplier | "Glass slide 22x22" |
| 8 | TÊN - BKS | String | Name at BKS supplier | "Lammen 22x22" |
| 9 | TÊN - SUNRISE LABTECH | String | Name at Sunrise Labtech supplier | "Microscope slide 22x22" |
| 10 | TÊN - FUJIMAX | String | Name at Fujimax supplier | "Lammen 22mm" |
| 11 | TÊN - TIẾN MINH | String | Name at Tien Minh supplier | "Lammen 22x22" |
| 12 | TÊN - SONG BẢO | String | Name at Song Bao supplier | "Lab slide 22x22" |
| 13 | ĐƠN GIÁ (CÓ VAT) - LƯU THÀNH | Number | Price with VAT - Luu Thanh | 150000 |
| 14 | ĐƠN GIÁ (CÓ VAT) - TRẦN BÌNH MINH | Number | Price with VAT - Tran Binh Minh | 148000 |
| 15 | ĐƠN GIÁ (CÓ VAT) - THỜI THANH BÌNH | Number | Price with VAT - Thoi Thanh Binh | 152000 |
| 16 | ĐƠN GIÁ (CÓ VAT) - BKS | Number | Price with VAT - BKS | 155000 |
| 17 | ĐƠN GIÁ (CÓ VAT) - SUNRISE LABTECH | Number | Price with VAT - Sunrise Labtech | 149000 |
| 18 | ĐƠN GIÁ (CÓ VAT) - FUJIMAX | Number | Price with VAT - Fujimax | 153000 |
| 19 | ĐƠN GIÁ (CÓ VAT) - TIẾN MINH | Number | Price with VAT - Tien Minh | 147000 |
| 20 | ĐƠN GIÁ (CÓ VAT) - SONG BẢO | Number | Price with VAT - Song Bao | 151000 |

**Usage Notes**:
- Used for price comparison (optional feature)
- Can identify best supplier based on price
- Product names may vary across suppliers (columns 5-12)
- Prices include VAT (columns 13-20)

---

### **Sheet 7: "Phiếu mua hàng mẫu version 1" (Purchase Order Template)**

**Purpose**: **TEMPLATE SHEET** for generating new purchase orders

**Structure**: Pre-formatted purchase order document

**Key Sections**:
1. **Header** (Rows 1-6):
   - Order number placeholder
   - Date fields
   - Requester information
   - Department information
   - Request context

2. **Line Items Table** (Starting Row 9):
   - Column A: STT (Sequential number)
   - Column B-C: Tên hàng (Item name) - merged cells
   - Column D: Quy cách (Specifications)
   - Column E: ĐVT (Unit)
   - Column F: Số lượng (Quantity)
   - Column G: Mục đích (Purpose)

3. **Footer** (Bottom rows):
   - Approval signature lines
   - Date fields
   - Notes section

**Critical Usage Notes**:
- **MUST COPY THIS SHEET** when creating new purchase order
- **DO NOT CREATE NEW SHEET FROM SCRATCH** (loses formatting)
- After copying, rename to: `Phiếu_YYYYMMDD_HHMMSS`
- Populate header fields (rows 3-5)
- Populate line items starting from row 9
- Preserve all formatting, borders, and cell merging

---

### **Sheet Usage Summary**

| Sheet Name | Primary Use | Access Type | Key Columns |
|------------|-------------|-------------|-------------|
| **VTTH** | Calculate supplies | Read | 1 (name), 4 (conversion), 7/9/11 (consumption) |
| **Hoa Chat Chi Tiet** | **Filter chemicals** | Read | 5 (type), 12/13/14 (packages), 3 (name), 9/10 (specs) |
| **Hoa Chat** | **Lookup QC/CALIB** | Read | 2 (name), 16 (QC tests), 24 (CALIB tests) |
| **Phiếu Mua Hàng** | Track orders | Write | 0 (ID), 5/6 (context), 8/9 (totals) |
| **Chi Tiết Phiếu Mua Hàng** | Track line items | Write | 0 (product), 1 (order ID), 2/3 (qty/unit) |
| **Bảng giá nhà cung cấp** | Price comparison | Read | 1 (name), 13-20 (prices) |
| **Phiếu mua hàng mẫu version 1** | **Template** | Copy | All (preserve formatting) |

**Critical Workflow Mappings**:

**Workflow 1 (VTTH Calculation)**:
- Read from: "VTTH" sheet
- Filter by: Service package columns (7/9/11 for Basic/Gold/Silver)
- Calculate using: Column 4 (conversion ratio)

**Workflow 2 (Chemical Calculation)**:
- **Primary filter from**: "Hoa Chat Chi Tiet" (columns 5, 12/13/14)
- **Then lookup from**: "Hoa Chat" (columns 16, 24)
- Calculate using: Columns 9/10 from "Hoa Chat Chi Tiet"

**Workflow 4 (Purchase Order Creation)**:
- **Copy from**: "Phiếu mua hàng mẫu version 1"
- **Write metadata to**: "Phiếu Mua Hàng"
- **Write line items to**: "Chi Tiết Phiếu Mua Hàng"

---

## 🎯 KEY METRICS TO TRACK

### **Operational Metrics**

| Metric | Description | Purpose |
|--------|-------------|---------|
| Items per package | Count by Gold/Basic/Silver | Validate completeness |
| Average lead time | Calculation to PO generation | Monitor efficiency |
| Inventory accuracy | Match rate between required vs stock | Data quality check |
| Purchase frequency | Orders per month | Budget planning |

### **Business Metrics**

| Metric | Description | Purpose |
|--------|-------------|---------|
| Cost per customer | Total purchase cost ÷ customers | Unit economics |
| Package utilization | % usage of Gold vs Basic vs Silver | Demand patterns |
| Stock-out rate | % items with zero inventory | Supply chain health |
| Over-purchase rate | % excess after purchase | Inventory optimization |

### **Quality Metrics**

| Metric | Description | Purpose |
|--------|-------------|---------|
| Calculation accuracy | Manual verification samples | System validation |
| Unit conversion errors | Caught and prevented | Process reliability |
| PO correction rate | % orders requiring changes | Quality control |
| Matching accuracy | Inventory name matching success | Data quality |

---

## ⚠️ EDGE CASES & ERROR HANDLING

### **Data Quality Issues**

**Problem**: Product name mismatch between master data and inventory
**Solution**:
- Normalize names (lowercase, trim spaces, remove special chars)
- Fuzzy matching with threshold
- Report unmatched items for manual review

**Problem**: Missing conversion ratio (ratio = 0 or empty)
**Solution**:
- Cannot proceed with calculation
- Flag as data error
- Request master data correction

**Problem**: Negative inventory quantity
**Solution**:
- Treat as zero inventory
- Flag for investigation
- Classify as "OUT OF STOCK"

---

### **Business Logic Edge Cases**

**Problem**: Fractional inventory (e.g., 1.5 boxes)
**Solution**:
- This is EXPECTED and NORMAL
- Convert to small unit before comparison
- System handles automatically

**Problem**: Required quantity = 0 (no consumption for a customer count)
**Solution**:
- Skip item in purchase order
- Report as "Not needed"

**Problem**: Purchase quantity rounds up to very large number
**Solution**:
- Verify calculation is correct
- May indicate data error (wrong conversion ratio)
- Alert user for confirmation

---

### **Chemical-Specific Edge Cases**

**Problem**: Chemical has QC/CALIB defined but is a wash solution
**Solution**:
- Override with QC/CALIB = 0
- Use keyword detection (wash, dilute, lyse, clean)

**Problem**: No QC/CALIB data found for a chemical
**Solution**:
- Use default values (QC: 2, Calibration: 4)
- Or use 0 if wash/dilute keywords detected

**Problem**: User wants QC/CALIB supplements but none defined
**Solution**:
- Use standard supplement list:
  - ERBA PATH: 2 vials
  - ERBA NORM Level-2: 2 vials
  - XL MULTICAL 4×3ml: 2 vials
  - HDL/LDL Cal: 1 vial (if HDL/LDL present)

---

### **Purchase Order Edge Cases**

**Problem**: Zero items need purchase (all sufficient stock)
**Solution**:
- Do not create purchase order
- Notify user all items are sufficient
- Offer to view comparison report

**Problem**: Extremely large order (>100 items)
**Solution**:
- Proceed normally
- Consider splitting into multiple orders
- Alert user for review

**Problem**: Template not found or corrupted
**Solution**:
- Cannot create purchase order
- Request template recreation
- Provide template structure guide

---

## 🎨 USER EXPERIENCE GUIDELINES

### **Display Format**

**Use**:
- ✅ Clear tables with headers
- ✅ Summary statistics at top or bottom
- ✅ Both small and large units in comparison reports
- ✅ Status badges (SUFFICIENT / NEED TO PURCHASE / OUT OF STOCK)
- ✅ Emoji for visual clarity (✅ ⚠️ 🔴 📊)

**Avoid**:
- ❌ Raw code or technical details
- ❌ Overly verbose explanations
- ❌ Listing all items if >20 (show top 10 + summary)
- ❌ Small units only (confusing for purchasing)
- ❌ Missing context info (customers, package)

---

### **Workflow Prompts**

After each workflow, offer next steps:

```
✅ Calculation complete!

What would you like to do next?
1️⃣ Upload inventory file to compare
2️⃣ Calculate for different customer count
3️⃣ View detailed results
4️⃣ Generate purchase order
```

---

### **Error Messages**

Use friendly, actionable error messages:

```
❌ Cannot find "Lammen 22x22" in inventory file

Possible solutions:
- Check product name spelling in inventory file
- Ensure file includes all required products
- Product may be listed under different name

Would you like to:
1. Continue with remaining items
2. Upload corrected inventory file
```

---

## 📝 SUMMARY FOR AGENT CREATION

### **Agent Name**: `BackOffice_Kho` or `Warehouse_Purchasing_Agent`

### **Agent Description**:
"Automated purchasing assistant for medical laboratory that calculates supply and chemical requirements based on customer volume and service packages, compares with current inventory, and generates purchase orders with proper unit conversions and rounding."

### **Core Capabilities**:
1. Calculate VTTH (medical supplies) consumption
2. Calculate chemical requirements including QC/Calibration
3. Compare calculated needs with current inventory
4. Generate formatted purchase orders from template
5. Track purchase history for audit

### **Key Differentiators**:
- Handles complex unit conversions (fractional inventories)
- Automatically includes QC/Calibration requirements
- Supports multiple service packages (Gold/Basic/Silver)
- Ensures purchase quantities are always whole units (ROUNDUP)
- Maintains audit trail of all orders

### **Primary Users**:
- Laboratory purchasing staff
- Inventory managers
- Department heads (for approval)

### **Integration Points**:
- Google Sheets (master data + purchase order storage)
- Excel/CSV uploads (inventory files)

### **Success Criteria**:
- Accurate calculations (100% match with manual)
- Proper unit conversions (no fractional purchase orders)
- Complete audit trail (all orders tracked)
- Fast processing (<2 minutes per workflow)

---

## 🔐 CREDENTIALS & CONFIGURATION

### **Google Sheets Authentication**

**Service Account Key File**:
```
Path: D:\Compass_Coding\COMPASS_DESKTOP_AGENT\company-agents\Config\service-account-key.json
Type: JSON key file for Google Sheets API access
```

**Spreadsheet ID**:
```
1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800
```

**Access Level Required**:
- Read access: All data sheets (VTTH, Hoa Chat, Hoa Chat Chi Tiet, Bảng giá nhà cung cấp)
- Write access: Purchase order tracking sheets (Phiếu Mua Hàng, Chi Tiết Phiếu Mua Hàng)
- Copy access: Template sheet (Phiếu mua hàng mẫu version 1)

---

### **Configuration Settings**

**Default QC/CALIB Values**:
- Default QC test count: 2 tests
- Default Calibration test count: 4 tests
- QC/CALIB override for wash/dilute solutions: 0 tests

**QC/CALIB Supplement Definitions**:
- ERBA PATH (QC serum): 2 vials
- ERBA NORM Level-2 (QC serum): 2 vials
- XL MULTICAL 4×3ml (Calibrator): 2 vials
- HDL/LDL Cal (conditional): 1 vial

**Service Package Definitions**:
- Gold Package (Gói vàng): Column 9 in VTTH, Column 12 in Hoa Chat Chi Tiet
- Bronze Package (Gói đồng): Column 7 in VTTH, Column 13 in Hoa Chat Chi Tiet
- Silver Package (Gói bạc): Column 11 in VTTH, Column 14 in Hoa Chat Chi Tiet

**Unit Conversion Defaults**:
- Always use smallest unit for comparisons
- Always ROUNDUP when converting to large units
- Purchase orders always use large units only

---

**END OF REQUIREMENTS DOCUMENT**

This document contains all business logic, rules, and requirements needed to create the BackOffice_Kho agent using the `/create-agent` command. No technical implementation details or code are included - only pure business requirements and calculation logic.
