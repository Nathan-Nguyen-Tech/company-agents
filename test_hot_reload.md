# Test Hot Reload - Kiểm Tra Có Cần Restart Không?

## Kịch Bản Test

### Test 1: Thay Đổi Code Agent (KHÔNG cần restart)

**Bước 1**: Mở Claude Desktop, hỏi:
```
Tính VTTH cho 10 khách gói đồng
```

**Bước 2**: Sửa code - Thêm log vào `agents/backoffice_kho_agent/agent.py`:
```python
def calculate_vtth_requirements(self, num_customers: int, service_package: str):
    print("=== HOT RELOAD TEST - VERSION 2 ===")  # Thêm dòng này
    logger.info(f"Calculating VTTH for {num_customers} customers...")
```

**Bước 3**: Trong Claude Desktop, hỏi lại:
```
Tính VTTH cho 10 khách gói đồng
```

**Kết quả mong đợi**:
- ✅ Nếu thấy "HOT RELOAD TEST - VERSION 2" → HOT RELOAD hoạt động, KHÔNG cần restart
- ❌ Nếu KHÔNG thấy → Cần restart

---

### Test 2: Thay Đổi Config (KHÔNG cần restart)

**Bước 1**: Sửa `agents/backoffice_kho_agent/config.yaml`:
```yaml
agent:
  name: "BackOffice Kho Agent TEST VERSION"  # Thêm TEST VERSION
```

**Bước 2**: Gọi lại agent trong Claude Desktop

**Kết quả mong đợi**:
- ✅ Config mới được load tự động

---

### Test 3: Thay Đổi MCP Config (PHẢI restart)

**Bước 1**: Sửa `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "backoffice-kho-NEW": {  // Đổi tên
      ...
    }
  }
}
```

**Bước 2**: Thử gọi agent mà KHÔNG restart

**Kết quả mong đợi**:
- ❌ Không tìm thấy tool
- ✅ Phải restart Claude Desktop

---

## 🎯 Kết Luận Thực Tế

### Trường Hợp Thường Gặp

| Thay Đổi | Restart? | Lý Do |
|----------|----------|-------|
| Sửa logic agent | ❌ Không | Python reload tự động |
| Thêm function mới | ❌ Không | Import lại khi gọi |
| Sửa config.yaml | ❌ Không | Đọc file mỗi lần |
| Sửa MCP server code | ⚠️ Có thể | Thử không restart trước |
| Sửa MCP config | ✅ Có | Config chỉ load lúc start |
| Thêm MCP server mới | ✅ Có | Config chỉ load lúc start |

---

## 💡 Best Practice

### Workflow Phát Triển Hiệu Quả:

1. **Sửa code nhiều lần** → Test bằng command line script
   ```bash
   python create_purchase_order.py -c 10 -p basic -i tonkho_clean.xlsx
   ```

2. **Khi code ổn** → Test với Claude Desktop (không cần restart)

3. **Chỉ restart** khi thêm/xóa MCP server

---

## 🔧 Troubleshooting

### Nếu Code Mới Không Chạy

**Option 1**: Force reload bằng cách:
1. Đóng conversation trong Claude Desktop
2. Mở conversation mới
3. Thử lại

**Option 2**: Restart Python process (không cần restart Claude Desktop):
1. Task Manager → Tìm `python.exe` process của MCP server
2. End task
3. Claude Desktop sẽ tự động restart process khi bạn gọi tool lần sau

**Option 3**: Restart Claude Desktop (chắc chắn nhất):
1. Thoát hoàn toàn (System tray)
2. Mở lại

---

## 📊 Hot Reload Mechanism

```
Claude Desktop (Running)
    ↓
MCP Server Process (Running in background)
    ↓
Import Python modules
    ↓
[You change code]
    ↓
Next request → Python re-imports → New code runs ✅
```

**Python Import Behavior**:
- First import: Load from disk
- Subsequent imports: Use cache (UNLESS module changed)
- Python checks file modification time → Auto reload if changed

---

## ⚡ Performance Tip

Nếu muốn **chắc chắn hot reload**:

Thêm vào đầu `mcp_servers/backoffice_kho_agent_server.py`:
```python
import importlib
import sys

# Force reload modules on every request
def force_reload():
    if 'agents.backoffice_kho_agent.agent' in sys.modules:
        importlib.reload(sys.modules['agents.backoffice_kho_agent.agent'])
```

Nhưng thường **KHÔNG cần** vì Python tự động handle!

---

## ✅ Khuyến Nghị

**Trong quá trình phát triển**:
- ❌ KHÔNG restart sau mỗi thay đổi code nhỏ
- ✅ Test bằng command line script trước
- ✅ Chỉ restart khi thay đổi config MCP
- ⚡ Đóng/mở lại conversation nếu cần force reload

**Tốc độ phát triển tăng 10x!** 🚀
