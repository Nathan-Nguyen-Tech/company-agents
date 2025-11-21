# Hướng Dẫn Tạo Phiếu Mua Hàng VTTH

## Tổng Quan

Hệ thống cung cấp **một script duy nhất** để tạo phiếu mua hàng VTTH tự động:
- **Script chính**: `create_purchase_order.py`
- **MCP Server**: `mcp_servers/backoffice_kho_agent_server.py` (để tích hợp với Claude Desktop)

## Cách 1: Sử Dụng Script Command Line (Khuyến Nghị)

### Cú Pháp Cơ Bản

```bash
python create_purchase_order.py --customers <SỐ_KHÁCH> --package <GÓI_DỊCH_VỤ> --inventory <FILE_TỒN_KHO>
```

### Tham Số

| Tham số | Viết tắt | Bắt buộc | Mô tả | Giá trị |
|---------|----------|----------|-------|---------|
| `--customers` | `-c` | ✅ | Số lượng khách hàng | Số nguyên dương |
| `--package` | `-p` | ✅ | Gói dịch vụ | `basic`, `gold`, `silver` |
| `--inventory` | `-i` | ✅ | Đường dẫn file tồn kho | File Excel/CSV |
| `--requester` | `-r` | ❌ | Người yêu cầu | Mặc định: "Phòng Xét Nghiệm" |
| `--department` | `-d` | ❌ | Phòng ban | Mặc định: "Phòng XN" |

### Gói Dịch Vụ

| Mã | Tên Gói | Mô tả |
|----|---------|-------|
| `basic` | Gói Đồng | Bronze Package |
| `gold` | Gói Vàng | Gold Package |
| `silver` | Gói Bạc | Silver Package |

### Ví Dụ Sử Dụng

#### 1. Tạo phiếu cho 100 khách gói Đồng

```bash
python create_purchase_order.py --customers 100 --package basic --inventory tonkho_clean.xlsx
```

hoặc viết tắt:

```bash
python create_purchase_order.py -c 100 -p basic -i tonkho_clean.xlsx
```

#### 2. Tạo phiếu cho 300 khách gói Vàng

```bash
python create_purchase_order.py --customers 300 --package gold --inventory tonkho_clean.xlsx
```

#### 3. Tạo phiếu cho 200 khách gói Bạc với người yêu cầu tùy chỉnh

```bash
python create_purchase_order.py \
  --customers 200 \
  --package silver \
  --inventory tonkho_clean.xlsx \
  --requester "Nguyễn Văn A" \
  --department "Phòng Hành Chính"
```

### Kết Quả

Script sẽ tự động:

1. ✅ **Tính toán VTTH** cần thiết cho số khách và gói dịch vụ
2. ✅ **So sánh với tồn kho** từ file Excel/CSV
3. ✅ **Xác định mặt hàng cần mua** (thiếu hoặc hết hàng)
4. ✅ **Tạo phiếu mua hàng** trên Google Sheets
5. ✅ **Trả về link** để xem phiếu mua hàng

### Đầu Ra Mẫu

```
================================================================================
TẠO PHIẾU MUA HÀNG VTTH - 100 Khách Gói Đồng (Bronze)
================================================================================

[1/4] Khởi tạo agent...
✅ Agent đã sẵn sàng

[2/4] Tính toán VTTH cho 100 khách, Gói Đồng (Bronze)...
✅ Hoàn thành tính toán: 28 mặt hàng

[3/4] So sánh với tồn kho (tonkho_clean.xlsx)...
✅ Hoàn thành so sánh
   Số mặt hàng cần mua: 6
   Số mặt hàng đủ: 17

📋 Chi tiết các mặt hàng cần mua:
   1. Bông gòn - Cần mua: 1 Bịch
   2. Gel siêu âm - Cần mua: 1 Can
   ...

[4/4] Tạo phiếu mua hàng...
✅ TẠO PHIẾU MUA HÀNG THÀNH CÔNG!

📄 Thông tin phiếu mua hàng:
   Mã phiếu: Phiếu_20251118_132214
   🔗 https://docs.google.com/spreadsheets/d/...
```

---

## Cách 2: Sử Dụng MCP Server (Với Claude Desktop)

### Cài Đặt MCP Server

1. **Cài đặt dependencies**:
```bash
pip install fastmcp gspread oauth2client pyyaml pandas openpyxl
```

2. **Cấu hình Claude Desktop** (`claude_desktop_config.json`):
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

3. **Khởi động lại Claude Desktop**

### Sử Dụng Qua Claude Desktop

Sau khi cấu hình, bạn có thể yêu cầu Claude:

```
Tạo phiếu mua hàng VTTH cho đoàn 100 khách gói đồng,
file tồn kho: tonkho_clean.xlsx
```

Claude sẽ tự động:
1. Gọi `process_warehouse_request` với workflow phù hợp
2. Tính toán VTTH
3. So sánh tồn kho
4. Tạo phiếu mua hàng
5. Trả về kết quả chi tiết

---

## Yêu Cầu File Tồn Kho

File tồn kho (Excel hoặc CSV) phải có **2 cột bắt buộc**:

| Cột | Tên | Mô tả |
|-----|-----|-------|
| 1 | `product_name` | Tên sản phẩm |
| 2 | `quantity` | Số lượng tồn kho |

### Ví Dụ File Tồn Kho

**tonkho_clean.xlsx**:

| product_name | quantity |
|--------------|----------|
| Bông gòn | 2 |
| Gel siêu âm | 1 |
| Găng tay y tế không Bột _Size L | 50 |
| ... | ... |

---

## Quy Trình Xử Lý

```mermaid
graph TD
    A[Nhập: Số khách + Gói dịch vụ] --> B[Tính toán VTTH]
    B --> C[Đọc file tồn kho]
    C --> D[So sánh: Cần vs Tồn]
    D --> E{Có thiếu hàng?}
    E -->|Có| F[Tạo phiếu mua hàng]
    E -->|Không| G[Thông báo đủ hàng]
    F --> H[Lưu Google Sheets]
    H --> I[Trả về link phiếu]
```

---

## Câu Hỏi Thường Gặp

### 1. Làm sao biết tên chính xác của sản phẩm trong tồn kho?

Script sử dụng **fuzzy matching** (độ tương đồng 85%) để tự động khớp tên sản phẩm. Tuy nhiên, nếu muốn chính xác, hãy:
- Chuẩn hóa tên sản phẩm trong file tồn kho
- Loại bỏ ký tự đặc biệt không cần thiết
- Sử dụng tên tiếng Việt có dấu đầy đủ

### 2. File tồn kho có thể là Google Sheets không?

Hiện tại chỉ hỗ trợ file local (Excel/CSV). Để sử dụng Google Sheets:
1. Tải Google Sheets về dạng Excel
2. Hoặc sửa agent để đọc trực tiếp từ Google Sheets

### 3. Phiếu mua hàng được lưu ở đâu?

Phiếu mua hàng được lưu trên **Google Sheets** với:
- Sheet mới tạo với tên: `Phiếu_YYYYMMDD_HHMMSS`
- Metadata sheet: `Phiếu Mua Hàng`
- Chi tiết sheet: `Chi Tiết Phiếu Mua Hàng`

### 4. Có thể tùy chỉnh template phiếu mua hàng không?

Có! Template được lưu trong sheet: `Phiếu mua hàng mẫu version 1`
Bạn có thể chỉnh sửa template này để thay đổi format phiếu.

### 5. Script có hỗ trợ tính Hóa Chất không?

Có! Nhưng cần sử dụng workflow khác. Xem file `test_chemical_workflow.py` để biết cách tính Hóa Chất với QC/CALIB.

---

## Liên Hệ & Hỗ Trợ

- **File config**: `agents/backoffice_kho_agent/config.yaml`
- **Source code**: `agents/backoffice_kho_agent/agent.py`
- **Tools**: `agents/backoffice_kho_agent/tools.py`

Để báo lỗi hoặc đề xuất tính năng mới, vui lòng tạo issue trong repository.
