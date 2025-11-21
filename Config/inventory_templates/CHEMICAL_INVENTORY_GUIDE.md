# 🔬 Hướng Dẫn File Tồn Kho Hóa Chất

Guide đặc biệt cho việc quản lý tồn kho hóa chất trong hệ thống BackOffice Kho Agent.

---

## 🎯 Điểm Khác Biệt: VTTH vs Hóa Chất

### VTTH (Vật Tư Tiêu Hao)
- Đơn vị: Pieces, items (lọ, miếng, cái...)
- Tính theo: Số lượng vật phẩm
- Ví dụ: 217 lọ, 623 miếng băng

### Hóa Chất
- Đơn vị: **Tests** (số test có thể làm)
- Tính theo: Số test còn lại trong container
- Ví dụ: 500 tests từ 5 vials (100 tests/vial)

---

## 📋 Cấu Trúc File Tồn Kho Hóa Chất

### Format Cơ Bản (Giống VTTH)

| product_name | quantity |
|--------------|----------|
| GGT 110 - Erba | 500 |
| AST/GOT 330- ERBA-Chức năng gan | 200 |
| GLUCOSE 440-Đường huyết đói | 0 |

**Lưu ý**:
- Tên cột: `product_name` và `quantity` (giống VTTH)
- Đơn vị quantity: **Số TESTS** (không phải số vials/boxes)

---

## 🧪 Đơn Vị Tính Hóa Chất

### ⚠️ QUAN TRỌNG: Tồn Kho = Số Tests

Hóa chất được tính theo **số tests có thể thực hiện**, không phải số containers.

### Ví Dụ Chi Tiết

#### Case 1: GGT 110 - Erba
```
Thông tin từ Google Sheets:
- Tests per vial: 100 tests/vial
- Vials per box: 10 vials/box

Tồn kho vật lý:
- Có: 5 vials đang dùng

Cách tính quantity cho file tồn kho:
Option A (KHUYÊN DÙNG): Tính theo tests
  → 5 vials × 100 tests/vial = 500 tests
  → Nhập vào file: 500

Option B: Tính theo vials (cần chỉ định unit type)
  → Nhập vào file: 5
  → Khi so sánh: inventory_unit_type='large'
  → System convert: 5 × 100 = 500 tests
```

#### Case 2: GLUCOSE 440
```
Thông tin từ Google Sheets:
- Tests per vial: 110 tests/vial
- Vials per box: 10 vials/box

Tồn kho vật lý:
- Có: 3 vials
- Vial 1: Còn 50% (55 tests)
- Vial 2: Mới 100% (110 tests)
- Vial 3: Còn 20% (22 tests)

Tổng tests:
  → 55 + 110 + 22 = 187 tests
  → Nhập vào file: 187
```

---

## 📊 So Sánh: VTTH vs Hóa Chất

| Khía Cạnh | VTTH | Hóa Chất |
|-----------|------|----------|
| **Đơn vị tồn kho** | Items (lọ, miếng...) | Tests |
| **Đơn vị yêu cầu** | Items cần dùng | Tests cần làm |
| **Conversion** | Items → Packages | Tests → Vials → Boxes |
| **Ví dụ tồn kho** | 217 lọ | 500 tests |
| **Ví dụ yêu cầu** | 100 lọ | 306 tests |

---

## 🔄 Quy Trình Tính Toán Hóa Chất

### Workflow Đầy Đủ

```
1. Yêu Cầu Tests:
   Customer tests: 100 customers × 1 test = 100
   QC tests: 2
   Calibration tests: 4
   Total: 106 tests

2. Tồn Kho Tests:
   File inventory: 500 tests

3. So Sánh:
   500 tests > 106 tests → ✅ SUFFICIENT

4. Nếu Thiếu (ví dụ: tồn 50 tests):
   Shortage: 106 - 50 = 56 tests
   Containers needed: ROUNDUP(56 / 100) = 1 vial
   Boxes needed: ROUNDUP(1 / 10) = 1 Box
   → Cần mua: 1 Box
```

---

## 🎯 Các Trường Hợp Thực Tế

### Case 1: Hóa chất đủ hàng
```
product_name                    quantity
GGT 110 - Erba                  500      ← 5 vials còn

Yêu cầu: 102 tests (100 + 2 QC)
Tồn: 500 tests
→ Status: ✅ SUFFICIENT
```

### Case 2: Hóa chất thiếu hàng
```
product_name                    quantity
AST/GOT 330- ERBA              200      ← 2 vials còn

Yêu cầu: 306 tests (300 + 2 + 4)
Tồn: 200 tests
Thiếu: 106 tests
Cần mua: ROUNDUP(106/100) = 2 vials
        = ROUNDUP(2/10) = 1 Box
→ Status: ⚠️ NEED TO PURCHASE (1 Box)
```

### Case 3: Hóa chất hết hàng
```
product_name                    quantity
GLUCOSE 440                     0        ← Hết hàng

Yêu cầu: 306 tests
Tồn: 0 tests
Thiếu: 306 tests
Cần mua: ROUNDUP(306/110) = 3 vials
        = ROUNDUP(3/10) = 1 Box
→ Status: 🔴 OUT OF STOCK (1 Box)
```

### Case 4: Hóa chất lớn (20L containers)
```
product_name                    quantity
XL WASH                         5000     ← 5000ml còn

Yêu cầu: 3060 tests
Tests per vial: 600 tests/vial
Vials per container: 1 (20L container)

Tồn: 5000ml / (20000ml/600tests) = ~150 tests
Thiếu: 3060 - 150 = 2910 tests
Cần mua: ROUNDUP(2910/600) = 5 containers
→ Mua: 5 Containers (không phải boxes)
```

---

## 📝 File Mẫu

### Template Đã Tạo

**File**: `Config/inventory_templates/inventory_chemicals_template.xlsx`

Chứa 12 hóa chất mẫu cho Gói đồng với các status khác nhau:
- ✅ Đủ hàng: GGT, UREA, CREATININE
- ⚠️ Thiếu: AST/GOT, ALT/GPT
- 🔴 Hết: GLUCOSE

---

## 🔬 Đặc Điểm Hóa Chất

### 1. QC/Calibration Tests

Hóa chất cần tính thêm:
- **QC tests**: Kiểm soát chất lượng (mặc định: 2 tests)
- **Calibration tests**: Hiệu chuẩn (mặc định: 4 tests)

```python
total_tests = customer_tests + qc_tests + calibration_tests
```

### 2. Skip QC/CALIB

Một số hóa chất không cần QC/CALIB:
- Dung dịch wash
- Dung dịch pha loãng (diluit)
- Dung dịch lyse
- Dung dịch dye

```
XL WASH → QC=0, CALIB=0
Diluit-Sys → QC=0, CALIB=0
```

### 3. Large Volume Chemicals (20L)

Hóa chất dạng thùng lớn:
- XL WASH
- Diluit solutions
- Lyse solutions

→ Purchase unit: **Container** (không phải Box)

---

## 💡 Best Practices

### DO ✅

1. **Tính chính xác số tests còn lại**
   ```
   3 vials × 100 tests/vial = 300 tests
   ```

2. **Cập nhật thường xuyên**
   - Sau mỗi đợt làm test
   - Khi mở vial mới

3. **Ghi chú vial đang dùng**
   - Nếu có cột notes, ghi: "2 vials full, 1 vial 50%"

### DON'T ❌

1. **Đừng nhập số vials/boxes**
   ```
   ❌ Sai: quantity = 5 (vials)
   ✅ Đúng: quantity = 500 (tests)
   ```

2. **Đừng quên QC/CALIB**
   - Hệ thống tự động tính
   - Không cần tự thêm vào

3. **Đừng làm tròn xuống**
   - System dùng ROUNDUP
   - Luôn làm tròn lên

---

## 🔄 Convert File Tồn Kho Hóa Chất

### Từ Format "Số Vials" → "Số Tests"

```python
import pandas as pd

# Đọc file có số vials
df = pd.read_excel('inventory_vials.xlsx')

# Mapping: chemical name → tests per vial
tests_per_vial = {
    'GGT 110 - Erba': 100,
    'AST/GOT 330- ERBA-Chức năng gan': 100,
    'GLUCOSE 440-Đường huyết đói': 110,
    # ... thêm các hóa chất khác
}

# Convert vials → tests
df['quantity_tests'] = df.apply(
    lambda row: row['quantity_vials'] * tests_per_vial.get(row['product_name'], 0),
    axis=1
)

# Save
df[['product_name', 'quantity_tests']].to_excel('inventory_tests.xlsx', index=False)
```

---

## 📖 Code Example

### Tính Toán và So Sánh Hóa Chất

```python
from agents.backoffice_kho_agent import BackOfficeKhoAgent

agent = BackOfficeKhoAgent()

# 1. Tính yêu cầu hóa chất
chem_result = agent.calculate_chemical_requirements(
    num_customers=100,
    service_package='basic',  # Gói đồng
    include_qc_calib_supplements=True
)

print(f"Cần {chem_result['summary']['total_chemicals']} loại hóa chất")
print(f"Tổng {chem_result['summary']['total_customer_tests']} tests")

# 2. So sánh với tồn kho
comparison = agent.compare_with_inventory(
    required_items=chem_result['items'],
    inventory_file_path='Config/inventory_templates/inventory_chemicals_template.xlsx',
    inventory_unit_type='small'  # quantity = số tests
)

# 3. Kết quả
print(f"Cần mua: {comparison['summary']['items_need_purchase']} hóa chất")
for item in comparison['need_purchase']:
    print(f"  - {item['product_name']}: {item['purchase_large']} {item['large_unit']}")
```

---

## 🆘 Troubleshooting

### Vấn đề: Kết quả không khớp

**Nguyên nhân**: Nhầm đơn vị (vials vs tests)

**Giải pháp**:
```python
# Nếu file có số vials, chỉ định:
comparison = agent.compare_with_inventory(
    ...,
    inventory_unit_type='large'  # quantity = số vials
)
```

### Vấn đề: Nhiều chemicals UNMATCHED

**Nguyên nhân**: Tên không khớp

**Giải pháp**:
- Copy chính xác tên từ Google Sheets "Hoa Chat Chi Tiet"
- Hoặc dựa vào fuzzy matching (85%)

---

## 📊 Summary: VTTH vs Chemical Inventory

| | VTTH | Chemical |
|---|------|----------|
| **File Template** | `inventory_standard_format.xlsx` | `inventory_chemicals_template.xlsx` |
| **Quantity Unit** | Items (lọ, miếng) | Tests |
| **Conversion** | Simple (1:1 to packages) | Complex (tests→vials→boxes) |
| **QC/CALIB** | No | Yes (automatic) |
| **Large Volume** | No | Yes (20L containers) |

---

**Next Steps**:
1. Use template: `inventory_chemicals_template.xlsx`
2. Update with your actual test counts
3. Compare with requirements
4. Generate purchase order

*Cập nhật: 2025-01-18*
