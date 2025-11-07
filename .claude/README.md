# Claude Commands for Company Agents

Custom slash commands để làm việc với Company Agents system.

## 📋 Available Commands

### 🤖 `/create-agent`
**Tạo agent mới tự động**

Hướng dẫn interactive để tạo agent mới với đầy đủ:
- Agent structure (config, tools, agent.py)
- MCP Server
- Sample data generator
- Test script

**Usage:**
```
/create-agent
```

Sau đó trả lời các câu hỏi về:
- Tên agent
- Mô tả
- Columns dữ liệu
- Metrics
- Charts
- MCP tools

**Output:**
- Full agent code
- Next steps guide
- Claude Desktop config snippet

---

### 🧪 `/test-agent`
**Test agent đã tạo**

Kiểm tra agent hoạt động đúng không:
- Check file structure
- Run test script
- Verify outputs
- Debug issues

**Usage:**
```
/test-agent
```

Hoặc:
```
/test-agent sales
```

**Output:**
- Test results
- Success/failure status
- Debugging tips if needed

---

### ⚙️ `/customize-agent`
**Customize agent logic**

Hướng dẫn customize agent cho business logic riêng:

**Level 1 - Config:**
- Thêm metrics
- Đổi charts
- Sửa report sections

**Level 2 - Code:**
- Helper functions
- Custom calculations
- New visualizations

**Level 3 - Advanced:**
- Database connections
- API integrations
- Machine learning

**Usage:**
```
/customize-agent
```

Hoặc chỉ định agent và customization:
```
/customize-agent hr add-metric turnover_rate
```

**Output:**
- Code changes needed
- Implementation guide
- Testing instructions

---

### 🔧 `/add-mcp-tool`
**Thêm MCP tool mới**

Thêm tool mới vào MCP server của agent:

**Common tools:**
- `analyze_<entity>` - Chi tiết entity
- `compare_<entities>` - So sánh
- `get_<metric>` - Lấy metric
- `export_to_<format>` - Export data

**Usage:**
```
/add-mcp-tool
```

Interactive prompts để:
- Chọn agent
- Định nghĩa tool
- Implement handler
- Test

**Output:**
- MCP server code updates
- Testing guide
- Usage examples

---

## 🎯 Typical Workflow

### Creating New Agent:

```
1. /create-agent
   → Answer questions
   → Get full agent code

2. Generate sample data:
   cd data/<agent_name>
   python create_sample_data.py

3. /test-agent <agent_name>
   → Verify agent works

4. (Optional) /customize-agent
   → Add business logic

5. Configure Claude Desktop
   → Restart Claude
   → Use via chat!
```

### Enhancing Existing Agent:

```
1. /customize-agent <agent_name>
   → Add new features

2. /test-agent <agent_name>
   → Verify changes work

3. /add-mcp-tool
   → Add new MCP tools

4. Restart Claude Desktop
   → Use new features!
```

---

## 💡 Tips

### Fast Agent Creation:
```
/create-agent
```
Answer all questions in one go, get complete agent in minutes.

### Quick Testing:
```
/test-agent sales
```
Instantly verify agent works without manual testing.

### Smart Customization:
```
/customize-agent hr
```
Get guided customization options instead of manual coding.

### Easy Tool Addition:
```
/add-mcp-tool
```
Add MCP tools without learning MCP protocol details.

---

## 📚 Related Documentation

- [Agent Generator README](../AGENT_GENERATOR_README.md) - Detailed generator docs
- [Agent Creation Guide](../AGENT_CREATION_GUIDE.md) - Manual creation
- [Quick Reference](../QUICK_REFERENCE.md) - Quick commands
- [Customization Guide](../PROJECT_STRUCTURE.md#extension-points) - How to customize

---

## 🔍 Command Details

### `/create-agent` Internals

**What it does:**
1. Collects agent specifications
2. Generates config.yaml from template
3. Creates tools.py with helpers
4. Generates agent.py with 7 core methods
5. Creates MCP server wrapper
6. Generates sample data script
7. Creates test script
8. Provides setup instructions

**Based on:**
- Sales Agent template
- Best practices
- Production-ready patterns

### `/test-agent` Internals

**What it checks:**
1. File structure completeness
2. Import statements
3. Sample data existence
4. Agent initialization
5. Data loading
6. Analysis execution
7. Chart generation
8. Report creation

**Provides:**
- Clear pass/fail status
- Error diagnostics
- Fix suggestions

### `/customize-agent` Internals

**Guides through:**
1. Config-level changes (easy)
2. Helper function additions (medium)
3. Core logic modifications (advanced)
4. External integrations (expert)

**Helps with:**
- Metric calculations
- Chart customization
- Report formatting
- Data processing

### `/add-mcp-tool` Internals

**Generates:**
1. Tool definition (inputSchema)
2. Handler method implementation
3. Dispatcher registration
4. Error handling
5. Response formatting

**Ensures:**
- Consistent naming
- Proper validation
- Clear documentation
- Easy testing

---

## 🎓 Learning Path

**Beginner:**
1. Use `/create-agent` to make first agent
2. Use `/test-agent` to verify
3. Add to Claude Desktop
4. Use via chat

**Intermediate:**
1. Use `/customize-agent` for config changes
2. Add custom metrics
3. Modify chart styles
4. Test customizations

**Advanced:**
1. Use `/customize-agent` for code changes
2. Add business logic
3. Implement custom algorithms
4. Use `/add-mcp-tool` for new tools

**Expert:**
1. Database integrations
2. API connections
3. Machine learning
4. Real-time processing

---

## 🚀 Quick Start

Never used Claude commands before?

```bash
# 1. In Claude Desktop, type:
/create-agent

# 2. Answer questions (3 minutes)

# 3. Follow generated instructions

# 4. Chat to use agent:
Tạo báo cáo <agent_name> tháng 11/2024
```

That's it! You have a working agent.

---

## ❓ FAQ

**Q: Slash commands không hiện?**
A: Đảm bảo file .md trong `.claude/commands/` folder

**Q: Command chạy nhưng không ra kết quả?**
A: Check context, đảm bảo đang trong project directory

**Q: Có thể tạo custom command không?**
A: Yes! Tạo file .md mới trong `.claude/commands/`

**Q: Commands work offline?**
A: Commands cần Claude Desktop running

---

## 🎉 Summary

Với 4 slash commands này, bạn có thể:

✅ Tạo agent mới trong 3 phút (`/create-agent`)
✅ Test agent tự động (`/test-agent`)
✅ Customize dễ dàng (`/customize-agent`)
✅ Thêm MCP tools nhanh (`/add-mcp-tool`)

**No manual coding needed** - Commands handle everything!

---

**Created**: 2024-11-07
**Version**: 1.0.0
