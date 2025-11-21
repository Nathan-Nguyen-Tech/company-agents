# 🎯 Claude Desktop - BackOffice Kho Agent Usage Guide

Hướng dẫn sử dụng BackOffice_Kho Agent qua Claude Desktop chat interface.

---

## ✅ Setup Complete

BackOffice_Kho Agent đã được thêm vào Claude Desktop config tại:
```
C:\Users\nguye\AppData\Roaming\Claude\claude_desktop_config.json
```

**Config entry:**
```json
"backoffice-kho": {
  "command": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\venv\\Scripts\\python.exe",
  "args": [
    "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\mcp_servers\\backoffice_kho_agent_server.py"
  ],
  "env": {
    "PYTHONPATH": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents",
    "PYTHONIOENCODING": "utf-8",
    "PYTHONUTF8": "1"
  }
}
```

---

## 🚀 Getting Started

### Step 1: Restart Claude Desktop

**IMPORTANT:** Phải restart Claude Desktop để load agent mới!

1. Thoát hoàn toàn Claude Desktop (tắt cả system tray)
2. Mở lại Claude Desktop
3. Agent sẽ tự động load

---

### Step 2: Verify Agent Loaded

Trong Claude Desktop, hỏi:
```
List available tools
```

Bạn sẽ thấy:
```
✅ process_warehouse_request (BackOffice Kho Agent)
```

---

## 💬 How to Use (Natural Language)

### 1️⃣ Tính VTTH (Medical Supplies)

**Câu lệnh mẫu:**
```
Tính VTTH cho 300 khách hàng gói đồng
```

```
Tính vật tư cho 500 customers, basic package
```

```
Calculate VTTH for 150 customers, silver package
```

**Agent sẽ trả về:**
- Danh sách vật tư cần thiết
- Số lượng tiêu thụ (đơn vị nhỏ)
- Số lượng mua (đơn vị lớn, ROUNDUP)
- Tổng số items và tổng số lượng

---

### 2️⃣ Tính Hóa Chất (Chemicals with QC/CALIB)

**Câu lệnh mẫu:**
```
Tính hóa chất cho 300 khách hàng gói đồng, có bổ sung QC/CALIB
```

```
Calculate chemicals for 500 customers, gold package, include QC/CALIB supplements
```

```
Tính chemicals cho 200 KH gói cơ bản, không QC/CALIB
```

**Agent sẽ trả về:**
- Danh sách hóa chất
- Phân tích tests (customer/QC/calibration)
- Số containers cần thiết
- Số boxes mua (ROUNDUP)
- QC/CALIB supplements (nếu có)

---

### 3️⃣ So Sánh Với Kho (Inventory Comparison)

**LƯU Ý:** Phải chạy workflow 1 hoặc 2 trước!

**Câu lệnh mẫu:**
```
So sánh với kho hiện tại, file tại C:\Users\nguye\Downloads\Tong_hop_ton_kho (1).xlsx
```

```
Compare with inventory at D:\inventory.xlsx
```

**Agent sẽ:**
1. Đọc file inventory
2. So sánh với requirements đã tính
3. Phân loại:
   - ✅ SUFFICIENT STOCK
   - ⚠️ NEED TO PURCHASE
   - ❓ OUT OF STOCK

**Kết quả:**
- Items cần mua với số lượng chính xác
- Items đủ hàng
- Items không tìm thấy trong kho

---

### 4️⃣ Tạo Phiếu Mua Hàng (Generate Purchase Order)

**LƯU Ý:** Phải chạy workflow 3 trước và có items cần mua!

**Câu lệnh mẫu:**
```
Tạo phiếu mua hàng
```

```
Generate purchase order
```

```
Create PO for items needing purchase
```

**Agent sẽ:**
1. Tạo phiếu mua hàng mới trong Google Sheets
2. Copy từ template
3. Điền thông tin:
   - Header (ngày, người yêu cầu, context)
   - Line items (18-23 items thường)
4. Lưu metadata + line items vào tracking sheets

**Kết quả:**
- Purchase Order ID (e.g., Phiếu_20251107_141513)
- Link đến Google Sheets
- Tổng số items và số lượng

---

### 5️⃣ Xem Lịch Sử Phiếu Mua Hàng

**Câu lệnh mẫu:**
```
Xem 10 phiếu mua hàng gần nhất
```

```
List recent purchase orders
```

```
Show purchase order history
```

**Agent sẽ trả về:**
- Danh sách phiếu mua hàng (limit: 10)
- Thông tin: PO ID, ngày, người yêu cầu, số KH, gói dịch vụ, số items, trạng thái

---

## 🎯 Complete Workflow Examples

### Example 1: VTTH Complete Workflow

**Step-by-step chat:**

```
👤 User:
Tính VTTH cho 300 khách hàng gói đồng

🤖 Claude:
✅ Đã tính VTTH cho 300 khách hàng gói đồng
- Tổng items: 28
- Tổng số lượng mua: 191 units

[Table showing all items...]

👤 User:
So sánh với kho tại C:\Users\nguye\Downloads\Tong_hop_ton_kho (1).xlsx

🤖 Claude:
✅ Đã so sánh với kho
- Items cần mua: 18
- Items đủ hàng: 5
- Items không tìm thấy: 5

[Table showing items needing purchase...]

👤 User:
Tạo phiếu mua hàng

🤖 Claude:
✅ Đã tạo phiếu mua hàng!
- PO ID: Phiếu_20251107_141513
- Tổng items: 18
- Tổng số lượng: 89 units

Link: https://docs.google.com/spreadsheets/d/...
```

---

### Example 2: Chemical Complete Workflow

```
👤 User:
Tính hóa chất cho 300 khách gói đồng, có QC/CALIB

🤖 Claude:
✅ Đã tính hóa chất cho 300 khách hàng
- Tổng chemicals: 20
- Customer tests: 6,000
- QC tests: 32
- Calibration tests: 68
- Supplements: 4 items

[Table showing all chemicals...]

QC/CALIB Supplements:
- ERBA PATH: 2 vials
- ERBA NORM Level-2: 2 vials
- XL MULTICAL 4×3ml: 2 vials
- HDL/LDL Cal: 1 vial

👤 User:
So sánh với kho tại D:\chemical_inventory.xlsx

🤖 Claude:
✅ Đã so sánh
- Chemicals cần mua: 15
- Chemicals đủ: 2
- Không tìm thấy: 3

[Comparison details...]

👤 User:
Tạo phiếu mua hàng chemicals

🤖 Claude:
✅ Đã tạo phiếu mua hóa chất!
- PO ID: Phiếu_20251107_142443
- Items: 23 (15 shortage + 4 supplements + 4 out-of-stock)
- Total: 26 units

Link: [Google Sheets URL]
```

---

## 📋 MCP Tool Reference

Agent có **1 unified tool** với 5 workflows:

### Tool: `process_warehouse_request`

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `workflow` | string | ✅ Yes | Workflow type: `calculate_vtth`, `calculate_chemicals`, `compare_inventory`, `generate_po`, `list_po` |
| `num_customers` | int | For calc | Number of customers |
| `service_package` | string | For calc | Package: `gold`, `basic`, `silver` |
| `include_qc_calib_supplements` | bool | For chemicals | Include QC/CALIB supplements |
| `inventory_file_path` | string | For compare | Path to inventory Excel/CSV |
| `required_items_json` | string | For compare | JSON of required items |
| `items_to_purchase_json` | string | For PO | JSON of items to purchase |
| `requester_name` | string | For PO | Requester name |
| `department` | string | For PO | Department |
| `limit` | int | For list | Max orders to list |

---

## 🔧 Advanced Usage Tips

### 1. Chaining Workflows

**Good Practice:**
```
1. Tính VTTH cho 300 KH gói đồng
2. So sánh với kho tại [path]
3. Tạo phiếu mua hàng
```

Agent sẽ tự động pass data giữa các bước.

---

### 2. Inventory File Format

**Required columns:**
- `product_name` (hoặc `Tên hàng`)
- `quantity` (hoặc `Số lượng`)

**Supported formats:**
- Excel: `.xlsx`, `.xls`
- CSV: `.csv`

**Important:**
- Số lượng có thể là số thập phân (1.5, 2.3)
- Agent tự động detect và xử lý đơn vị

---

### 3. Unit Type Specification

Mặc định, agent giả định inventory file dùng **đơn vị nhỏ** (small units):
```
Lọ đựng nước tiểu: 217 lọ
```

Nếu inventory dùng **đơn vị lớn** (large units), cần nói rõ:
```
So sánh với kho tại [path], inventory dùng đơn vị lớn
```

---

### 4. Service Package Names

Agent hiểu cả tiếng Việt và tiếng Anh:

| Vietnamese | English | Code |
|------------|---------|------|
| Gói vàng | Gold Package | `gold` |
| Gói đồng | Bronze Package | `basic` |
| Gói bạc | Silver Package | `silver` |

---

### 5. Error Handling

Nếu có lỗi, agent sẽ báo rõ ràng:

```
❌ Cannot find inventory file at [path]
❌ Invalid service package: [name]
❌ No items need purchase - cannot create PO
❌ Template not found in Google Sheets
```

---

## ⚠️ Common Issues

### Issue 1: Agent Not Loaded

**Symptoms:**
```
Tool not found: process_warehouse_request
```

**Solution:**
1. Restart Claude Desktop (thoát hoàn toàn)
2. Check config file có đúng format
3. Check Python path đúng

---

### Issue 2: Google Sheets Permission Error

**Symptoms:**
```
Failed to authenticate with Google Sheets
```

**Solution:**
1. Check service account key tồn tại:
   ```
   D:\Compass_Coding\COMPASS_DESKTOP_AGENT\company-agents\Config\service-account-key.json
   ```
2. Verify spreadsheet được share với service account email
3. Check internet connection

---

### Issue 3: Inventory File Not Found

**Symptoms:**
```
Cannot find inventory file
```

**Solution:**
1. Check đường dẫn đúng (dùng `\\` cho Windows)
2. Check file tồn tại
3. Check permissions đọc file
4. Try absolute path thay vì relative path

---

### Issue 4: Product Not Found in Inventory

**Symptoms:**
```
Product not found in inventory: [product_name]
```

**Solution:**
1. **Normal behavior** - agent tự động mark as OUT OF STOCK
2. Agent sẽ fuzzy match (85% similarity)
3. Items không tìm thấy vẫn được add vào PO
4. Review và update tên sản phẩm cho lần sau

---

## 📊 Data Flow

```
User Input
    ↓
Claude Desktop
    ↓
MCP Server (backoffice_kho_agent_server.py)
    ↓
BackOffice_Kho Agent
    ↓
Google Sheets API ←→ Google Sheets
    ↓
Excel File (Inventory) ←→ Local File System
    ↓
Response to User
```

---

## 🔐 Security & Privacy

### Data Storage:
- ✅ Master data: Google Sheets (cloud)
- ✅ Inventory: Local files (your computer)
- ✅ Purchase orders: Google Sheets (cloud)
- ✅ No data sent to external servers

### Authentication:
- ✅ Service account key: Local file only
- ✅ Google Sheets API: Encrypted connection
- ✅ MCP server: Runs locally

### Audit Trail:
- ✅ All purchase orders tracked in Google Sheets
- ✅ Metadata: Date, requester, context
- ✅ Line items: Detailed breakdown
- ✅ History: Complete audit trail

---

## 🎯 Quick Reference

### Workflow 1: VTTH
```
Command: "Tính VTTH cho [SỐ KH] khách hàng gói [GÓI]"
Output: Table of items with quantities
Next: Compare with inventory
```

### Workflow 2: Chemicals
```
Command: "Tính hóa chất cho [SỐ KH] KH gói [GÓI], [có/không] QC/CALIB"
Output: Chemicals + QC/CALIB breakdown + supplements
Next: Compare with inventory
```

### Workflow 3: Compare
```
Command: "So sánh với kho tại [PATH]"
Input: Previous calculation + inventory file
Output: Items needing purchase
Next: Generate PO
```

### Workflow 4: Generate PO
```
Command: "Tạo phiếu mua hàng"
Input: Items from compare
Output: PO ID + Google Sheets link
Next: Review in Google Sheets
```

### Workflow 5: List POs
```
Command: "Xem lịch sử phiếu mua hàng"
Output: Recent purchase orders
```

---

## 📚 Additional Resources

- **Full Documentation:** `agents/backoffice_kho_agent/README.md`
- **Quick Start:** `BACKOFFICE_KHO_QUICKSTART.md`
- **Requirements:** `BackOffice_Kho_Requirements_v2.md`
- **Test Scripts:**
  - `test_backoffice_kho_manual.py`
  - `test_inventory_comparison.py`
  - `test_generate_purchase_order.py`
  - `test_chemical_workflow.py`

---

## 🆘 Support

**Common Questions:**

**Q: Can I use this for other packages besides Gold/Basic/Silver?**
A: Yes! Edit `config.yaml` to add new packages.

**Q: Can I change QC/CALIB defaults?**
A: Yes! Edit `config.yaml` → `qc_calibration.defaults`

**Q: Can I add more QC/CALIB supplements?**
A: Yes! Edit `config.yaml` → `qc_calibration.supplements`

**Q: Can I use a different Google Sheets?**
A: Yes! Edit `config.yaml` → `google_sheets.spreadsheet_id`

**Q: What if my inventory uses different column names?**
A: Agent auto-detects common names. Ensure columns are: `product_name`, `quantity`

---

**🎉 Ready to Use!**

Restart Claude Desktop và bắt đầu chat:
```
Tính VTTH cho 300 khách hàng gói đồng
```

---

*Last Updated: 2025-11-07*
*Version: 1.0.0*
