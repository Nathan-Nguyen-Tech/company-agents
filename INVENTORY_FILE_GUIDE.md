# 📦 Hướng Dẫn File Tồn Kho - Inventory File Guide

Quick reference cho việc tạo và sử dụng file tồn kho trong hệ thống BackOffice Kho Agent.

---

## 🚀 Quick Start

### 1. Sử dụng File Mẫu Có Sẵn

```bash
# File mẫu nằm tại:
Config/inventory_templates/
├── inventory_standard_format.xlsx  ⭐ (File chuẩn - 69 sản phẩm)
├── inventory_empty_template.xlsx   (Template trống)
├── inventory_full_example.xlsx     (Ví dụ đầy đủ - 13 sản phẩm)
└── README.md                       (Tài liệu chi tiết)
```

### 2. Cấu Trúc Tối Thiểu

File Excel hoặc CSV với 2 cột:

| product_name | quantity |
|--------------|----------|
| Lọ đựng nước tiểu | 217 |
| Băng cá nhân | 623 |
| Gạc tẩm cồn | 600 |

**Lưu ý**: Tên cột phải chính xác: `product_name` và `quantity`

---

## ⚡ Cách Dùng Nhanh

### Python Code

```python
from agents.backoffice_kho_agent import BackOfficeKhoAgent

agent = BackOfficeKhoAgent()

# 1. Tính yêu cầu cho 100 khách - Gói đồng
vtth = agent.calculate_vtth_requirements(100, 'basic')

# 2. So sánh với tồn kho
result = agent.compare_with_inventory(
    required_items=vtth['items'],
    inventory_file_path='path/to/your/inventory.xlsx',
    inventory_unit_type='small'  # hoặc 'large'
)

# 3. Xem kết quả
print(f"Cần mua: {result['summary']['items_need_purchase']} sản phẩm")
```

### Via MCP Tool (Claude Desktop)

```
Tính VTTH cho 100 khách gói đồng, so sánh với tồn kho: /path/to/inventory.xlsx
```

---

## 📋 Quy Tắc Quan Trọng

### ✅ Đúng

```
product_name                  quantity
Băng cá nhân                  623      ← 623 MIẾNG (small unit)
Lọ đựng nước tiểu            217      ← 217 LỌ (small unit)
```

### ❌ Sai

```
Tên sản phẩm                  Số lượng  ← Tên cột sai!
Băng cá nhân                  6.1       ← 6.1 HỘP (large unit, sai!)
```

---

## 🎯 Đơn Vị Tính

**Mặc định**: Tồn kho = **Đơn vị NHỎ** (small unit)

| Sản phẩm | Small Unit | Large Unit | Conversion |
|----------|------------|------------|------------|
| Băng cá nhân | 623 miếng | 6.1 hộp | 102 miếng/hộp |
| Lọ tiểu | 217 lọ | 2.17 bịch | 100 lọ/bịch |
| Gạc | 600 miếng | 6 hộp | 100 miếng/hộp |

**Nếu file tồn kho dùng large unit**: Thêm parameter `inventory_unit_type='large'`

---

## 🔍 Khớp Tên Sản Phẩm

Hệ thống tự động:
- Chuẩn hóa tên (lowercase, trim, remove special chars)
- Fuzzy matching (85% similarity threshold)

**Ví dụ khớp được**:
- `Găng tay y tế không Bột _Size M` ≈ `Găng tay y tế không bột Size M` ✅
- `Lọ  đựng   nước tiểu` ≈ `Lọ đựng nước tiểu` ✅

---

## 📊 Kết Quả So Sánh

Sau khi so sánh, hệ thống phân loại:

| Status | Ý Nghĩa | Icon |
|--------|---------|------|
| SUFFICIENT | Tồn kho đủ | ✅ |
| NEED TO PURCHASE | Cần mua thêm | ⚠️ |
| OUT OF STOCK | Hết hàng (quantity = 0) | 🔴 |
| UNMATCHED | Không tìm thấy trong file | ❓ |

---

## 💡 Các Trường Hợp Đặc Biệt

### Case 1: Số lượng âm
```
Băng cá nhân    -50
```
→ Tự động chuyển thành 0, ghi log warning

### Case 2: Không tìm thấy sản phẩm
```
Yêu cầu: "Kim lấy máu 22G"
File tồn kho: (không có)
```
→ Status: UNMATCHED ❓, liệt kê trong báo cáo

### Case 3: Tên sản phẩm trống
```
product_name    quantity
                100         ← Bỏ qua
NULL            200         ← Bỏ qua
Băng cá nhân    300         ← OK
```

---

## 📁 File Mẫu

### Tải File Mẫu

1. **Standard Format** (Khuyên dùng)
   ```
   Config/inventory_templates/inventory_standard_format.xlsx
   ```
   - 69 sản phẩm thực tế
   - Đơn vị small unit
   - Format chuẩn

2. **Empty Template**
   ```
   Config/inventory_templates/inventory_empty_template.xlsx
   ```
   - Template trống để bắt đầu
   - 6 dòng mẫu

3. **Full Example**
   ```
   Config/inventory_templates/inventory_full_example.xlsx
   ```
   - 13 sản phẩm với các case khác nhau
   - Để test và học cách dùng

---

## 🔧 Chuyển Đổi File Tồn Kho Hiện Có

Nếu bạn có file tồn kho với format khác:

```python
import pandas as pd

# Đọc file của bạn
df = pd.read_excel('tonkho_goc.xlsx', header=3)  # Điều chỉnh header row

# Chọn và đổi tên cột
df_clean = df[['Tên hàng', 'Số lượng']].copy()
df_clean.columns = ['product_name', 'quantity']

# Loại bỏ dòng trống
df_clean = df_clean.dropna(subset=['product_name'])

# Lưu file chuẩn
df_clean.to_excel('inventory_standard.xlsx', index=False)
```

---

## 📖 Tài Liệu Chi Tiết

Xem thêm: [Config/inventory_templates/README.md](Config/inventory_templates/README.md)

---

## 🆘 Troubleshooting

### Lỗi: "Missing required columns"
→ Kiểm tra tên cột: phải là `product_name` và `quantity` (lowercase)

### Lỗi: Nhiều sản phẩm UNMATCHED
→ Kiểm tra tên sản phẩm trong file có khớp với Google Sheets không

### Kết quả không đúng
→ Kiểm tra đơn vị: file tồn kho phải dùng small unit (hoặc chỉ định `inventory_unit_type='large'`)

---

**Quick Links**:
- 📁 [File Mẫu](Config/inventory_templates/)
- 📚 [Documentation](BackOffice_Kho_Requirements_v2.md)
- ⚙️ [Config](agents/backoffice_kho_agent/config.yaml)

*Cập nhật: 2025-01-18*
