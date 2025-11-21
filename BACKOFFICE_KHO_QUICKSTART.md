# 🚀 BackOffice Kho Agent - Quick Start Guide

Hướng dẫn nhanh để bắt đầu sử dụng BackOffice Kho Agent.

---

## ✅ Files Đã Tạo

```
agents/backoffice_kho_agent/
  ├── __init__.py                    ✅ Export agent class
  ├── config.yaml                    ✅ Configuration (7 sheets, 3 packages, QC/CALIB settings)
  ├── tools.py                       ✅ Helper functions (unit conversion, Google Sheets, etc.)
  ├── agent.py                       ✅ Main agent class (4 workflows)
  └── README.md                      ✅ Full documentation

mcp_servers/
  └── backoffice_kho_agent_server.py ✅ MCP server (1 unified tool)

tests/unit/
  └── test_backoffice_kho_agent.py   ✅ Test suite
```

---

## 🎯 Quick Start (3 bước)

### Bước 1: Test Agent Locally

```bash
cd D:\Compass_Coding\COMPASS_DESKTOP_AGENT\company-agents

# Test import
python -c "from agents.backoffice_kho_agent import BackOfficeKhoAgent; print('✅ Import OK')"

# Run basic test (requires Google Sheets credentials)
python -c "
from agents.backoffice_kho_agent import BackOfficeKhoAgent
agent = BackOfficeKhoAgent()
print('✅ Agent initialized successfully')
print(f'Spreadsheet ID: {agent.spreadsheet_id}')
"
```

**Nếu gặp lỗi:**
- Kiểm tra `Config/service-account-key.json` tồn tại
- Verify Google Sheets permissions
- Check internet connection

---

### Bước 2: Test MCP Server

```bash
# Test MCP server runs
python mcp_servers/backoffice_kho_agent_server.py
```

Bạn sẽ thấy:
```
INFO - Starting BackOffice Kho Agent MCP Server...
INFO - Initialized BackOffice Kho Agent v1.0.0
```

**Ctrl+C** để dừng server khi test xong.

---

### Bước 3: Configure Claude Desktop

**1. Mở file config:**
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

**2. Thêm agent vào `mcpServers`:**

```json
{
  "mcpServers": {
    "backoffice-kho": {
      "command": "python",
      "args": [
        "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\mcp_servers\\backoffice_kho_agent_server.py"
      ]
    }
  }
}
```

**3. Restart Claude Desktop**

**4. Test với câu lệnh:**
```
Tính VTTH cho 300 khách hàng gói đồng
```

Claude sẽ gọi agent và trả về kết quả!

---

## 📋 Các Workflows Chính

### 1️⃣ Tính VTTH (Vật Tư Tiêu Hao)

**Câu lệnh:**
```
Tính VTTH cho [SỐ KHÁCH] khách hàng gói [TÊN GÓI]
```

**Ví dụ:**
```
Tính VTTH cho 300 khách hàng gói đồng
Tính VTTH cho 150 khách gói cơ bản
```

**Kết quả:**
- Danh sách vật tư cần thiết
- Số lượng tiêu thụ (đơn vị nhỏ)
- Số lượng mua (đơn vị lớn, ROUNDUP)

---

### 2️⃣ Tính Hóa Chất (với QC/CALIB)

**Câu lệnh:**
```
Tính hóa chất cho [SỐ KHÁCH] khách hàng gói [TÊN GÓI], [CÓ/KHÔNG] bổ sung QC/CALIB
```

**Ví dụ:**
```
Tính hóa chất cho 300 khách hàng gói đồng, có bổ sung QC/CALIB
Tính hóa chất cho 150 khách gói cơ bản
```

**Kết quả:**
- Danh sách hóa chất
- Phân tích test (khách hàng/QC/Calibration)
- Số lọ cần thiết
- Số hộp mua (ROUNDUP)
- Các supplement QC/CALIB (nếu có)

---

### 3️⃣ So Sánh Với Kho

**Câu lệnh:**
```
So sánh với kho hiện tại, file tại [ĐƯỜNG DẪN FILE]
```

**Ví dụ:**
```
So sánh với kho hiện tại, file tại D:/inventory.xlsx
```

**Chuẩn bị file inventory:**
- Format: Excel (.xlsx) hoặc CSV (.csv)
- Cột bắt buộc: `product_name`, `quantity`
- Ví dụ:
  ```
  product_name,quantity
  Lammen 22x22,1.5
  GLUCOSE GLU 440,2.5
  ```

**Kết quả:**
- **Cần mua**: Danh sách thiếu hàng + số lượng cần mua
- **Đủ hàng**: Danh sách đã đủ
- **Không tìm thấy**: Sản phẩm không có trong file kho

---

### 4️⃣ Tạo Phiếu Mua Hàng

**Câu lệnh:**
```
Tạo phiếu mua hàng
```

**Điều kiện:**
- Phải có danh sách "cần mua" từ Workflow 3
- Agent sẽ tự động lấy context (số khách, gói dịch vụ)

**Kết quả:**
- Phiếu mua hàng mới trong Google Sheets
- Metadata tracking
- Line items chi tiết
- Link để mở Google Sheets

---

### 5️⃣ Xem Lịch Sử Phiếu Mua Hàng

**Câu lệnh:**
```
Xem 10 phiếu mua hàng gần nhất
Liệt kê phiếu mua hàng
```

**Kết quả:**
- Danh sách phiếu mua hàng
- Ngày tạo, người đề nghị
- Số khách, gói dịch vụ
- Trạng thái

---

## 🧪 Testing Workflows

### Test Python Trực Tiếp

```python
from agents.backoffice_kho_agent import BackOfficeKhoAgent

# Initialize
agent = BackOfficeKhoAgent()

# Test Workflow 1: VTTH
print("Testing VTTH calculation...")
vtth_result = agent.calculate_vtth_requirements(300, "gold")
print(f"✅ Found {vtth_result['summary']['total_items']} items")

# Test Workflow 2: Chemicals
print("\nTesting chemical calculation...")
chem_result = agent.calculate_chemical_requirements(300, "gold", True)
print(f"✅ Found {chem_result['summary']['total_chemicals']} chemicals")
print(f"✅ Supplements: {chem_result['summary']['supplements_included']}")

# Test Workflow 5: List POs
print("\nTesting list purchase orders...")
po_list = agent.list_purchase_orders(5)
print(f"✅ Found {po_list['total']} purchase orders")
```

### Test Unit Tests

```bash
# Run all tests
pytest tests/unit/test_backoffice_kho_agent.py -v

# Run mock tests only (no Google Sheets required)
pytest tests/unit/test_backoffice_kho_agent.py::TestWithoutGoogleSheets -v
```

---

## 🔧 Troubleshooting

### Lỗi: "Cannot initialize agent"

**Nguyên nhân:**
- Service account key không tồn tại
- Không có quyền truy cập Google Sheets

**Giải pháp:**
```bash
# Check file exists
ls Config/service-account-key.json

# Verify spreadsheet ID in config.yaml
grep spreadsheet_id agents/backoffice_kho_agent/config.yaml
```

---

### Lỗi: "Product not found in inventory"

**Nguyên nhân:**
- Tên sản phẩm không khớp
- File inventory thiếu cột

**Giải pháp:**
- Agent tự động fuzzy match (similarity > 85%)
- Kiểm tra file có cột: `product_name`, `quantity`
- Normalize tên sản phẩm (lowercase, remove special chars)

---

### Lỗi: "Invalid conversion ratio"

**Nguyên nhân:**
- Master data thiếu conversion ratio
- Giá trị = 0 hoặc âm

**Giải pháp:**
- Kiểm tra Google Sheets
- Sheet "VTTH" cột 4: Số lượng vật tư trong 1 Đơn vị tính
- Sheet "Hoa Chat Chi Tiet" cột 9: Số lọ (Lọ/hộp)
- Đảm bảo giá trị > 0

---

## 📊 Google Sheets Structure

Agent đọc từ 7 sheets:

| Sheet Name | Purpose | Access |
|------------|---------|--------|
| **VTTH** | Medical supplies master data | Read |
| **Hoa Chat Chi Tiet** | Chemical details (PRIMARY filter) | Read |
| **Hoa Chat** | Chemical QC/CALIB (SECONDARY lookup) | Read |
| **Phiếu Mua Hàng** | Purchase order metadata | Write |
| **Chi Tiết Phiếu Mua Hàng** | Line items tracking | Write |
| **Bảng giá nhà cung cấp** | Supplier prices | Read |
| **Phiếu mua hàng mẫu version 1** | PO template | Copy |

**Critical:**
- ❗ Filter chemicals từ "Hoa Chat Chi Tiet" (có type + package)
- ❗ Lookup QC/CALIB từ "Hoa Chat" (có QC/CALIB counts)
- ❗ KHÔNG filter từ "Hoa Chat" (thiếu type và package info)

---

## 🎯 Example End-to-End Workflow

### Scenario: Mua hàng cho 300 khách gói đồng

**1. Calculate VTTH:**
```
User: Tính VTTH cho 300 khách hàng gói đồng

Agent: ✅ Kết quả tính VTTH:
- Tổng items: 25
- Tổng số lượng mua: 45 đơn vị
[Table showing all items...]
```

**2. Calculate Chemicals:**
```
User: Tính hóa chất cho 300 khách hàng gói đồng, có bổ sung QC/CALIB

Agent: ✅ Kết quả tính hóa chất:
- Tổng chemicals: 21
- Customer tests: 6,300
- QC tests: 42
- Calibration tests: 84
- Supplements: 4 items
[Table showing all chemicals...]
```

**3. Compare Inventory:**
```
User: So sánh với kho hiện tại, file tại D:/inventory_202502.xlsx

Agent: ✅ Kết quả so sánh kho:
- Items cần mua: 15
- Items đủ hàng: 31
- Tổng số lượng cần mua: 28 đơn vị
[Table showing items needing purchase...]
```

**4. Generate PO:**
```
User: Tạo phiếu mua hàng

Agent: ✅ Đã tạo phiếu mua hàng!
- PO ID: Phiếu_20250207_143052
- Tổng items: 15
- Tổng số lượng: 28
[Link to Google Sheets]
```

**5. View History:**
```
User: Xem lịch sử phiếu mua hàng

Agent: ✅ Danh sách phiếu mua hàng:
[Table showing recent POs...]
```

---

## 🎨 Customization Tips

### Thêm Service Package Mới

1. Update Google Sheets:
   - Thêm cột mới vào sheet "VTTH"
   - Thêm cột mới vào sheet "Hoa Chat Chi Tiet"
   - Đánh dấu "x" cho products thuộc package

2. Update `config.yaml`:
   ```yaml
   service_packages:
     new_package:
       name: "Gói mới"
       english_name: "New Package"
       vtth_column_index: 19  # Column index in VTTH
       chemical_column_index: 17  # Column index in Chemical Details
   ```

3. Restart agent

---

### Thay Đổi QC/CALIB Defaults

Edit `agents/backoffice_kho_agent/config.yaml`:

```yaml
qc_calibration:
  defaults:
    qc_tests: 3  # Thay từ 2 thành 3
    calibration_tests: 6  # Thay từ 4 thành 6
```

---

### Thêm QC/CALIB Supplement

Edit `agents/backoffice_kho_agent/config.yaml`:

```yaml
qc_calibration:
  supplements:
    - name: "NEW QC SERUM"
      type: "QC serum"
      quantity: 2
      unit: "vial"
```

---

## 📚 Next Steps

### Bước 1: Familiarize với Data
- Mở Google Sheets
- Xem structure của 7 sheets
- Hiểu column mappings

### Bước 2: Test Each Workflow
- Test VTTH calculation
- Test chemical calculation
- Test inventory comparison
- Test PO generation

### Bước 3: Production Use
- Prepare real inventory files
- Create purchase orders
- Track via Google Sheets
- Monitor and optimize

### Bước 4: Customize
- Adjust QC/CALIB defaults
- Add new service packages
- Modify column mappings if needed

---

## 🆘 Need Help?

**Documentation:**
- Full docs: `agents/backoffice_kho_agent/README.md`
- Requirements: `BackOffice_Kho_Requirements_v2.md`
- Config reference: `agents/backoffice_kho_agent/config.yaml`

**Testing:**
- Run unit tests: `pytest tests/unit/test_backoffice_kho_agent.py -v`
- Check logs: Agent logs all operations

**Issues:**
- Check troubleshooting section
- Verify Google Sheets structure
- Test individual workflows

---

## ✅ Success Checklist

- [ ] Agent initializes successfully
- [ ] Can read from Google Sheets
- [ ] VTTH calculation works
- [ ] Chemical calculation works
- [ ] Inventory comparison works
- [ ] Purchase order generation works
- [ ] MCP server runs without errors
- [ ] Claude Desktop integration works
- [ ] Can create PO via natural language

---

**Chúc bạn sử dụng BackOffice Kho Agent thành công! 🎉**

*Generated: 2025-02-07*
*Version: 1.0.0*
