# 🔧 Hướng Dẫn Config Claude Desktop

## 📍 Vị trí file config

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

Hoặc đường dẫn đầy đủ:
```
C:\Users\<your-username>\AppData\Roaming\Claude\claude_desktop_config.json
```

## ✏️ Cấu hình cho Sales Agent

### Option 1: Dùng Double Backslash `\\` (Windows style)

```json
{
  "mcpServers": {
    "sales-agent": {
      "command": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\venv\\Scripts\\python.exe",
      "args": [
        "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\mcp_servers\\sales_agent_server.py"
      ],
      "env": {
        "PYTHONPATH": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

### Option 2: Dùng Forward Slash `/` (Unix style - cũng work trên Windows)

```json
{
  "mcpServers": {
    "sales-agent": {
      "command": "D:/Compass_Coding/COMPASS_DESKTOP_AGENT/company-agents/venv/Scripts/python.exe",
      "args": [
        "D:/Compass_Coding/COMPASS_DESKTOP_AGENT/company-agents/mcp_servers/sales_agent_server.py"
      ],
      "env": {
        "PYTHONPATH": "D:/Compass_Coding/COMPASS_DESKTOP_AGENT/company-agents",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

## 🔗 Nếu đã có config khác

Nếu file `claude_desktop_config.json` của bạn đã có config cho các MCP server khác, thì **THÊM** vào thay vì ghi đè:

```json
{
  "mcpServers": {
    "existing-server-1": {
      "command": "...",
      "args": ["..."]
    },
    "existing-server-2": {
      "command": "...",
      "args": ["..."]
    },
    "sales-agent": {
      "command": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\venv\\Scripts\\python.exe",
      "args": [
        "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\mcp_servers\\sales_agent_server.py"
      ],
      "env": {
        "PYTHONPATH": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

## ✅ Sau khi config:

1. **Save file** (Ctrl+S)
2. **Đóng hoàn toàn Claude Desktop** (không chỉ minimize)
3. **Mở lại Claude Desktop**
4. **Kiểm tra**: Trong chat, gõ `/` để xem tools có xuất hiện không

## 🧪 Test MCP Server

### Cách 1: Trong Claude Desktop
Chat thử:
```
Tạo báo cáo bán hàng tháng 10 năm 2024
```

### Cách 2: Test trực tiếp (không cần Claude Desktop)
Mở Command Prompt:
```cmd
cd D:\Compass_Coding\COMPASS_DESKTOP_AGENT\company-agents
venv\Scripts\activate
python mcp_servers\sales_agent_server.py
```

Nếu chạy được (không crash) thì server OK.

## 🐛 Troubleshooting

### Lỗi: "Failed to start MCP server"
- **Nguyên nhân**: Đường dẫn sai hoặc Python không tìm thấy
- **Giải pháp**:
  - Kiểm tra đường dẫn `python.exe` có đúng không
  - Thử chạy trực tiếp trong CMD để xem lỗi gì

### Lỗi: "Module not found"
- **Nguyên nhân**: `PYTHONPATH` chưa đúng
- **Giải pháp**:
  - Đảm bảo `PYTHONPATH` trỏ đến thư mục gốc project
  - Thêm dòng `"PYTHONPATH": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents"`

### Lỗi: Encoding/Unicode errors
- **Nguyên nhân**: Windows console không dùng UTF-8
- **Giải pháp**:
  - Đã thêm `PYTHONIOENCODING` và `PYTHONUTF8` trong env
  - Nếu vẫn lỗi, set trong Windows Terminal settings

### MCP server không xuất hiện trong Claude
- **Kiểm tra**:
  1. File config có đúng JSON syntax không? (dùng JSONLint.com)
  2. Đã restart Claude Desktop chưa?
  3. Xem logs: Claude Desktop → Help → View Logs

## 📋 Copy-Paste Ready Config

**Chỉ cần copy đoạn này và paste vào `claude_desktop_config.json`:**

```json
{
  "mcpServers": {
    "sales-agent": {
      "command": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\venv\\Scripts\\python.exe",
      "args": [
        "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents\\mcp_servers\\sales_agent_server.py"
      ],
      "env": {
        "PYTHONPATH": "D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

⚠️ **Nếu file đã có config khác, đừng xóa - chỉ thêm `"sales-agent": {...}` vào trong `mcpServers`!**

## 🎯 Các Tools sẽ có sau khi config:

1. **create_sales_report** - Tạo báo cáo đầy đủ
2. **list_available_reports** - Xem báo cáo đã tạo
3. **analyze_product** - Phân tích sản phẩm cụ thể
4. **compare_months** - So sánh 2 tháng

## 💬 Ví dụ Chat Commands:

```
Tạo báo cáo bán hàng tháng 10 năm 2024
```

```
Cho tôi xem danh sách các báo cáo đã tạo
```

```
Phân tích chi tiết sản phẩm "MacBook Air M2" tháng 10/2024
```

```
So sánh doanh thu tháng 10 và tháng 11 năm 2024
```

---

**Nếu cần hỗ trợ, hãy:**
1. Copy nội dung file config hiện tại
2. Copy error message từ Claude Desktop logs
3. Gửi cho tôi để debug
