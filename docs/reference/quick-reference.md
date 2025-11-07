# 📋 Quick Reference Card

## 🚀 Tạo Agent Mới (3 Lệnh)

```bash
# 1. Chạy generator
python agent_generator.py

# 2. Tạo sample data
cd data/<agent_name>
python create_sample_data.py

# 3. Test
cd ../..
python test_<agent_name>_agent.py
```

✅ Done! Agent sẵn sàng.

---

## 🎯 Ví Dụ: Tạo HR Agent

```bash
# Run generator
python agent_generator.py
```

**Trả lời:**
```
1. Tên: HR
2. Mô tả: Phân tích nhân sự
3. File: employees
4. Cột: employee_id,name,department,salary,hire_date
5. Metrics: total_employees,average_salary
6. Charts: 2
   - bar, "Nhân Viên Theo Phòng Ban"
   - pie, "Phân Bố Chức Vụ"
7. Extra tools: (Enter)
```

**Kết quả:**
```
✅ agents/hr_agent/ (config, tools, agent)
✅ mcp_servers/hr_agent_server.py
✅ data/hr/create_sample_data.py
✅ test_hr_agent.py
```

---

## 📁 Cấu Trúc Được Tạo

```
agents/
└── <name>_agent/
    ├── config.yaml     # Cấu hình
    ├── tools.py        # Helper functions
    ├── agent.py        # Core logic (7 methods)
    └── __init__.py

mcp_servers/
└── <name>_agent_server.py  # MCP Server

data/
└── <name>/
    └── create_sample_data.py

test_<name>_agent.py
```

---

## ⚙️ Customize Agent

### 1. Quick Config (config.yaml)
```yaml
# Thay đổi:
- Metrics to calculate
- Chart titles/types
- Report sections
```

### 2. Add Logic (agent.py)
```python
def analyze_data(self, df, month, year):
    # CUSTOMIZE HERE
    # Thêm business logic của bạn
    pass
```

### 3. Custom Charts (agent.py)
```python
def create_visualizations(self, analysis, ...):
    # CUSTOMIZE HERE
    # Thêm/sửa charts
    pass
```

---

## 🔧 Claude Desktop Config

**Thêm agent mới:**

```json
{
  "mcpServers": {
    "sales-agent": { ... },

    "<name>-agent": {
      "command": "D:\\...\\venv\\Scripts\\python.exe",
      "args": ["D:\\...\\mcp_servers\\<name>_agent_server.py"],
      "env": {
        "PYTHONPATH": "D:\\...\\company-agents",
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

**Đường dẫn mẫu:**
```
D:\\Compass_Coding\\COMPASS_DESKTOP_AGENT\\company-agents
```

---

## 💬 Chat Commands

### Tạo báo cáo:
```
Tạo báo cáo <agent_name> tháng 11 năm 2024
```

### Xem báo cáo:
```
Cho tôi xem danh sách báo cáo <agent_name>
```

### Examples:
```
Tạo báo cáo sales tháng 10/2024
Tạo báo cáo HR tháng 11/2024
Tạo báo cáo finance tháng 12/2024
```

---

## 🐛 Troubleshooting

| Vấn đề | Giải pháp |
|--------|-----------|
| No data file found | Chạy `create_sample_data.py` |
| Module not found | Check PYTHONPATH trong config |
| MCP won't start | Test local: `python test_xxx_agent.py` |
| Charts missing | Verify chart paths are relative |
| Encoding error | Add PYTHONIOENCODING=utf-8 to env |

---

## 📊 Agent Ideas

**Business:**
- Sales, HR, Finance, Marketing
- Customer Service, Inventory

**Operations:**
- Production, Quality, Logistics
- Procurement, Maintenance

**Analytics:**
- Web Analytics, Social Media
- Email Campaigns, A/B Tests

---

## ✅ Workflow

```
1. Generate Agent
   ↓
2. Create Sample Data
   ↓
3. Test Locally
   ↓
4. Customize (if needed)
   ↓
5. Add to Claude Desktop
   ↓
6. Restart Claude
   ↓
7. Chat & Use!
```

---

## 🎯 Quick Commands

```bash
# Activate env
venv\Scripts\activate

# Generate new agent
python agent_generator.py

# Test agent
python test_<name>_agent.py

# Create sample data
cd data/<name> && python create_sample_data.py

# Run MCP server (manual test)
python mcp_servers/<name>_agent_server.py
```

---

## 📚 Documentation

- **Full Guide**: [AGENT_CREATION_GUIDE.md](AGENT_CREATION_GUIDE.md)
- **Generator README**: [AGENT_GENERATOR_README.md](AGENT_GENERATOR_README.md)
- **Project Docs**: [README.md](README.md)
- **Quick Start**: [QUICKSTART.md](QUICKSTART.md)

---

## 🎓 Learning Path

1. **Beginner**: Use generated agent as-is
2. **Intermediate**: Customize config.yaml & tools.py
3. **Advanced**: Rewrite analyze_data() & charts
4. **Expert**: Add ML, DB connections, APIs

---

**Need Help?** Check Sales Agent for full example!
