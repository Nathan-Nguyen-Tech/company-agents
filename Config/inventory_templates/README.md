# 📁 Inventory Templates - Mẫu File Tồn Kho

Thư mục này chứa các file mẫu chuẩn cho việc quản lý tồn kho trong hệ thống BackOffice Kho Agent.

## 📄 Các File Mẫu

### VTTH (Vật Tư Tiêu Hao)

#### 1. `inventory_standard_format.xlsx` ⭐
**Mô tả**: File tồn kho VTTH chuẩn đã được chuyển đổi từ file gốc
- Loại: VTTH (Medical Supplies)
- Định dạng: 2 cột bắt buộc (`product_name`, `quantity`)
- Đơn vị: Small unit (lọ, miếng, cái...)
- Dữ liệu: 69 sản phẩm thực tế
- **Sử dụng**: File mẫu chính cho VTTH

#### 2. `inventory_empty_template.xlsx`
**Mô tả**: Template trống để tạo file tồn kho VTTH mới
- Định dạng: 2 cột với 6 dòng mẫu
- Dữ liệu: Ví dụ cơ bản
- **Sử dụng**: Copy và điền dữ liệu tồn kho của bạn

#### 3. `inventory_full_example.xlsx`
**Mô tả**: Ví dụ hoàn chỉnh với các trường hợp khác nhau
- Định dạng: 2 cột với 13 sản phẩm
- Dữ liệu: Mix của đủ hàng, thiếu hàng, hết hàng
- **Sử dụng**: Để test và hiểu cách so sánh hoạt động

### Hóa Chất (Chemicals)

#### 4. `inventory_chemicals_template.xlsx` 🔬
**Mô tả**: File tồn kho hóa chất mẫu
- Loại: Hóa chất (Chemicals)
- Định dạng: 2 cột (`product_name`, `quantity`)
- Đơn vị: **Tests** (số tests có thể làm, không phải số vials!)
- Dữ liệu: 12 hóa chất cho Gói đồng
- **Sử dụng**: File mẫu chính cho hóa chất

#### 5. `CHEMICAL_INVENTORY_GUIDE.md` 📖
**Mô tả**: Hướng dẫn chi tiết về tồn kho hóa chất
- Giải thích sự khác biệt VTTH vs Hóa chất
- Cách tính đơn vị tests
- QC/Calibration
- Large volume chemicals (20L)

---

## 📋 Cấu Trúc File Chuẩn

### Yêu Cầu Bắt Buộc

File phải có **2 cột** với tên chính xác:

| Cột | Kiểu Dữ Liệu | Bắt Buộc | Mô Tả |
|-----|-------------|----------|-------|
| `product_name` | String | ✅ | Tên sản phẩm (khớp với Google Sheets) |
| `quantity` | Number | ✅ | Số lượng tồn kho |

### Ví Dụ

```
product_name                                    quantity
Lọ đựng nước tiểu                              217
Băng cá nhân                                   623
Gạc tẩm cồn                                    600
```

---

## ⚙️ Quy Tắc Quan Trọng

### 1. Đơn Vị Tồn Kho

**Mặc định**: Tồn kho tính bằng **đơn vị nhỏ** (small unit)

| Sản Phẩm | ✅ Đúng | ❌ Sai |
|----------|---------|--------|
| Băng cá nhân | 623 miếng | 6.1 hộp |
| Lọ đựng nước tiểu | 217 lọ | 2.17 bịch |
| Gạc tẩm cồn | 600 miếng | 6 hộp |

**Nếu tồn kho tính bằng đơn vị lớn**: Chỉ định `inventory_unit_type="large"` khi gọi API

### 2. Khớp Tên Sản Phẩm

Hệ thống sử dụng 2 level matching:

**Level 1: Exact Match** (sau normalize)
- Lowercase
- Trim spaces
- Remove special characters

**Level 2: Fuzzy Match** (85% similarity)
- Cho phép sai khác nhỏ về chính tả
- Ví dụ: "Găng tay y tế không bột" ≈ "Găng tay y tế không Bột"

### 3. Các Trường Hợp Đặc Biệt

| Trường Hợp | Xử Lý |
|------------|-------|
| Số lượng < 0 | Tự động chuyển thành 0, ghi log warning |
| Số lượng = 0 | Status: OUT OF STOCK 🔴 |
| Tên trống/null | Bỏ qua dòng đó |
| Không tìm thấy | Status: UNMATCHED ❓ |

---

## 🔄 Cách Sử Dụng

### Bước 1: Chuẩn Bị File Tồn Kho

```python
# Option A: Sử dụng template trống
import pandas as pd
df = pd.read_excel('Config/inventory_templates/inventory_empty_template.xlsx')
# Thêm dữ liệu của bạn
df.to_excel('my_inventory.xlsx', index=False)
```

### Bước 2: So Sánh Với Yêu Cầu

```python
from agents.backoffice_kho_agent import BackOfficeKhoAgent

agent = BackOfficeKhoAgent()

# Tính yêu cầu
vtth_result = agent.calculate_vtth_requirements(
    num_customers=100,
    service_package='basic'  # Gói đồng
)

# So sánh với tồn kho
comparison = agent.compare_with_inventory(
    required_items=vtth_result['items'],
    inventory_file_path='my_inventory.xlsx',
    inventory_unit_type='small'  # Mặc định
)

# Kết quả
print(f"Cần mua: {comparison['summary']['items_need_purchase']} sản phẩm")
```

### Bước 3: Tạo Phiếu Mua Hàng (Optional)

```python
if comparison['need_purchase']:
    po_result = agent.generate_purchase_order(
        items_to_purchase=comparison['need_purchase'],
        context=vtth_result['context'],
        requester_name="Phòng Xét Nghiệm",
        department="Phòng XN"
    )
    print(f"Phiếu mua hàng: {po_result['purchase_order_id']}")
```

---

## 📊 Định Dạng File Hỗ Trợ

- ✅ Excel: `.xlsx`, `.xls`
- ✅ CSV: `.csv`
- ❌ JSON, XML không được hỗ trợ

---

## 🔗 Tham Khảo

- [Config](../config.yaml) - Cấu hình hệ thống
- [Agent Code](../../agents/backoffice_kho_agent/agent.py) - Logic so sánh
- [Requirements](../../BackOffice_Kho_Requirements_v2.md) - Tài liệu yêu cầu

---

## 📞 Hỗ Trợ

Nếu gặp vấn đề với file tồn kho:

1. Kiểm tra tên cột: `product_name`, `quantity`
2. Kiểm tra đơn vị: small unit (mặc định)
3. Xem log để tìm sản phẩm không khớp (UNMATCHED)
4. Sử dụng fuzzy matching (tự động, 85% threshold)

---

**Lưu ý**: File tồn kho phải được cập nhật thường xuyên để đảm bảo độ chính xác của báo cáo so sánh.

*Cập nhật lần cuối: 2025-01-18*
