# 📋 Hướng Dẫn Setup Sheet "Inventory" Trên Google Sheets

## 🎯 Mục Đích
Tạo sheet "Inventory" trong Google Sheets để lưu trữ dữ liệu tồn kho, giúp Agent có thể đọc dữ liệu trực tiếp mà không cần file Excel local.

---

## 🚀 Setup Nhanh (3 Phút)

### Bước 1: Mở Google Sheets

Mở spreadsheet: https://docs.google.com/spreadsheets/d/1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800

### Bước 2: Tạo Sheet Mới

1. Click vào dấu **+** ở góc dưới bên trái (hoặc right-click vào tab sheet)
2. Đặt tên sheet: `Inventory` (chính xác, có phân biệt hoa thường)
3. Enter để tạo

### Bước 3: Thêm Headers

Trong dòng đầu tiên (row 1), thêm các cột sau:

| A | B | C | D | E |
|---|---|---|---|---|
| product_name | quantity | unit | last_updated | notes |

**Quan trọng:**
- ✅ Cột A phải là `product_name` (không phải "Product Name" hay "Tên sản phẩm")
- ✅ Cột B phải là `quantity` (không phải "Quantity" hay "Số lượng")
- ⚠️ Phân biệt hoa/thường: dùng lowercase, dấu gạch dưới `_`

### Bước 4: Import Dữ Liệu

**Option A: Import Tự Động (Khuyến Nghị)**

Chạy script Python:

```bash
python import_inventory_to_sheets.py -f tonkho_clean.xlsx
```

**Option B: Copy-Paste Thủ Công**

1. Mở file `tonkho_clean.xlsx` trong Excel
2. Copy tất cả dữ liệu (không bao gồm header)
3. Paste vào sheet "Inventory" bắt đầu từ dòng 2
4. Update cột `last_updated` = today's date

### Bước 5: Kiểm Tra

Sau khi import, sheet sẽ trông như này:

```
Row 1: product_name | quantity | unit | last_updated | notes
Row 2: Lọ đựng nước tiểu | 217 | lọ | 2025-11-18 |
Row 3: Băng cá nhân | 150 | hộp | 2025-11-18 |
Row 4: Gạc tẩm cồn | 300 | hộp | 2025-11-18 |
...
```

---

## ✅ Verify Setup

Test xem agent có đọc được không:

### Test 1: Command Line

```bash
python create_purchase_order.py -c 10 -p basic
# Không cần parameter -i → sẽ tự động đọc từ Google Sheets
```

### Test 2: Claude Desktop

Nói với Claude:
```
"Tạo phiếu mua hàng cho 10 khách gói đồng"
```

Nếu thành công, bạn sẽ thấy:
```
✅ Loading inventory from Google Sheets 'Inventory' sheet
✅ Loaded inventory: 69 items
```

---

## 🔧 Troubleshooting

### Lỗi: "WorksheetNotFound: Inventory"

**Nguyên nhân:** Sheet chưa được tạo hoặc tên sai

**Giải pháp:**
1. Kiểm tra sheet có tên chính xác là `Inventory` (không phải "inventory", "INVENTORY")
2. Sheet phải nằm trong spreadsheet ID: `1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800`

### Lỗi: "Missing required columns: ['product_name', 'quantity']"

**Nguyên nhân:** Headers không đúng format

**Giải pháp:**
- Row 1 phải có: `product_name` và `quantity` (lowercase, underscore)
- Không dùng: "Product Name", "Tên sản phẩm", "Số lượng"

### Lỗi: "Inventory sheet is empty or has no data"

**Nguyên nhân:** Sheet chỉ có header, không có dữ liệu

**Giải pháp:**
- Import dữ liệu vào sheet
- Đảm bảo có ít nhất 1 dòng dữ liệu (ngoài header)

---

## 📊 Cấu Trúc Sheet Chi Tiết

### Required Columns (Bắt buộc)

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `product_name` | Text | Tên sản phẩm | "Lọ đựng nước tiểu" |
| `quantity` | Number | Số lượng tồn kho | 217 |

### Optional Columns (Tùy chọn)

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `unit` | Text | Đơn vị | "lọ", "hộp", "bịch" |
| `last_updated` | Date | Ngày cập nhật | "2025-11-18" |
| `notes` | Text | Ghi chú | "Kiểm kê tháng 11" |

---

## 🎯 Best Practices

### 1. Cập Nhật Thường Xuyên

Update tồn kho khi:
- Nhận hàng mới
- Xuất hàng
- Kiểm kê định kỳ

### 2. Validation Rules

Trong Google Sheets, có thể set:
- Data validation cho cột `quantity`: phải >= 0
- Date format cho cột `last_updated`

### 3. Permissions

Đảm bảo service account có quyền:
- ✅ Read
- ✅ Write
- ✅ Edit

---

## 🚀 Sau Khi Setup

### Claude Desktop Usage

Bây giờ có thể dùng agent rất đơn giản:

```
"Tạo phiếu mua hàng cho 100 khách gói đồng"

→ Agent tự động:
  1. Calculate VTTH
  2. Load inventory từ Google Sheets
  3. Compare
  4. Generate PO
```

**KHÔNG CẦN**:
- ❌ Upload file
- ❌ Cung cấp path
- ❌ Lo lắng về Windows/Linux paths

### Command Line Usage

```bash
# Dùng Google Sheets (default)
python create_purchase_order.py -c 100 -p basic

# Hoặc vẫn có thể dùng local file
python create_purchase_order.py -c 100 -p basic -i tonkho_clean.xlsx
```

---

## 📝 Maintenance

### Update Inventory

**Cách 1: Trực tiếp trên Google Sheets**
1. Mở sheet "Inventory"
2. Sửa số lượng
3. Update `last_updated`
4. Lưu

**Cách 2: Re-import từ Excel**
```bash
python import_inventory_to_sheets.py -f tonkho_updated.xlsx
```

### Backup

Google Sheets tự động backup, nhưng nên:
- Export định kỳ ra Excel
- Lưu trong Git (nếu muốn)

---

## ✅ Checklist

Setup hoàn chỉnh khi:

- [ ] Sheet "Inventory" đã tạo trong spreadsheet
- [ ] Headers đúng: `product_name`, `quantity`
- [ ] Dữ liệu đã import (ít nhất 1 row)
- [ ] Test với command line thành công
- [ ] Test với Claude Desktop thành công

---

## 🆘 Cần Giúp Đỡ?

Nếu gặp vấn đề, check:
1. Sheet name chính xác: `Inventory`
2. Spreadsheet ID đúng: `1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800`
3. Service account có permissions
4. Internet connection OK

---

*Setup Guide Version: 1.0*
*Last Updated: 2025-11-18*
