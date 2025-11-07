# 🚀 Quick Start Guide

Hướng dẫn nhanh để chạy Company Agents trong 5 phút.

## ⚡ Setup trong 5 bước

### 1️⃣ Clone/Download Project

```bash
cd company-agents
```

### 2️⃣ Run Setup Script

**Windows:**
```bash
tools\setup\setup.bat
```

**Linux/Mac:**
```bash
chmod +x tools/setup/setup.sh
tools/setup/setup.sh
```

Setup script sẽ:
- ✅ Tạo virtual environment
- ✅ Cài packages
- ✅ Tạo sample data
- ✅ Test agent

### 3️⃣ Test Agent Locally

```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# Run test
python examples/quick_test.py
```

Nếu thấy "[SUCCESS] Report Generation Complete!" → Agent hoạt động tốt!

### 4️⃣ Configure Claude Desktop

#### Windows:
Mở: `%APPDATA%\Claude\claude_desktop_config.json`

#### Mac:
Mở: `~/Library/Application Support/Claude/claude_desktop_config.json`

#### Linux:
Mở: `~/.config/Claude/claude_desktop_config.json`

**Copy config:**

```json
{
  "mcpServers": {
    "sales-agent": {
      "command": "python",
      "args": [
        "D:/Compass_Coding/COMPASS_DESKTOP_AGENT/company-agents/mcp_servers/sales_agent_server.py"
      ],
      "env": {
        "PYTHONPATH": "D:/Compass_Coding/COMPASS_DESKTOP_AGENT/company-agents"
      }
    }
  }
}
```

⚠️ **Thay đường dẫn** `D:/Compass_Coding/COMPASS_DESKTOP_AGENT/company-agents` bằng đường dẫn thực tế trên máy bạn!

**Tip:** Copy từ File Explorer (Windows) hoặc Terminal (Mac/Linux) và dùng forward slash `/` thay vì backslash `\`.

### 5️⃣ Restart Claude Desktop

Đóng và mở lại Claude Desktop để load MCP server.

## 💬 Bắt đầu chat!

Mở Claude Desktop và thử:

```
Tạo báo cáo bán hàng tháng 10 năm 2024
```

Agent sẽ:
1. 🔍 Tìm file dữ liệu
2. 📊 Phân tích dữ liệu
3. 📈 Tạo biểu đồ
4. 📄 Generate báo cáo

Kết quả được lưu trong `reports/`

## 🎯 Các câu lệnh hay dùng

```
# Tạo báo cáo
"Tạo báo cáo bán hàng tháng 11/2024"

# Xem danh sách
"Cho tôi xem các báo cáo đã tạo"

# Phân tích sản phẩm
"Phân tích sản phẩm Laptop tháng 10"

# So sánh tháng
"So sánh doanh thu tháng 10 và 11 năm 2024"
```

## 🐛 Troubleshooting nhanh

### Agent không chạy?

```bash
# Kiểm tra Python
python --version  # Cần 3.10+

# Cài lại packages
pip install -r requirements.txt

# Test lại
python examples/quick_test.py
```

### MCP không kết nối?

1. Kiểm tra đường dẫn trong config ĐÚNG
2. Đảm bảo dùng forward slash `/`
3. Restart Claude Desktop
4. Xem logs trong Claude Desktop (Help → View Logs)

### Không tìm thấy dữ liệu?

Đảm bảo file trong `data/sales/` có format:
- `sales_2024_10.xlsx`
- `sales_2024_11.xlsx`

Chạy lại để tạo sample data:
```bash
cd data/sales
python create_sample_data.py
```

## 📚 Thêm dữ liệu của bạn

### Format yêu cầu:

**Tên file:** `sales_YYYY_MM.xlsx` hoặc `.csv`

**Cột bắt buộc:**
- `date`: Ngày (YYYY-MM-DD)
- `product`: Tên sản phẩm
- `quantity`: Số lượng
- `unit_price`: Đơn giá

**Cột tùy chọn:**
- `customer_id`: Mã khách hàng
- `region`: Vùng/khu vực

### Ví dụ:

| date       | product    | quantity | unit_price | customer_id | region |
|------------|------------|----------|------------|-------------|--------|
| 2024-10-01 | Laptop     | 2        | 25000000   | C001        | North  |
| 2024-10-02 | Phone      | 1        | 10000000   | C002        | South  |

Copy file vào `data/sales/` và chạy agent!

## ✅ Success Checklist

- [ ] Setup script chạy thành công
- [ ] `python examples/quick_test.py` PASS
- [ ] Config Claude Desktop đúng đường dẫn
- [ ] Restart Claude Desktop
- [ ] Chat "Tạo báo cáo..." → Nhận kết quả
- [ ] File báo cáo trong `reports/`

Nếu tất cả ✅ → Bạn đã sẵn sàng! 🎉

## 🆘 Cần giúp đỡ?

Xem hướng dẫn chi tiết: [README.md](README.md)

---

**Happy automating! 🤖**
