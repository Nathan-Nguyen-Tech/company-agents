# Test Agent

Giúp user test agent đã tạo.

## Your Task

1. **Hỏi agent cần test:**
   - Tên agent (sales, hr, finance, v.v.)
   - Hoặc auto-detect từ context

2. **Kiểm tra cấu trúc:**
   - Agent folder exists: `agents/<name>_agent/`
   - Required files: config.yaml, tools.py, agent.py, __init__.py
   - MCP server: `mcp_servers/<name>_agent_server.py`
   - Test script: `tests/unit/test_<name>_agent.py`

3. **Run tests:**
   - Check if sample data exists
   - Run test script: `python examples/quick_test.py` hoặc `pytest tests/unit/test_<name>_agent.py`
   - Verify output

4. **Report results:**
   - ✅ Files exist
   - ✅ Test passed/failed
   - Sample output
   - Next steps

## Commands to Run

```bash
# Check structure
ls agents/<name>_agent/

# Check data
ls data/<name>/

# Run test
python examples/quick_test.py
# hoặc test specific agent:
pytest tests/unit/test_<name>_agent.py
```

## Expected Output

```
Testing <Name> Agent...

[OK] <Name> Agent initialized
   Data directory: ./data/<name>
   Output directory: ./reports

[START] <Name> Report Generation
   Period: MM/YYYY

[OK] Found data file: <file>
[OK] Loaded file: X rows
[INFO] Detected columns: [...]
[OK] Data cleaned: X valid rows
[OK] Analysis complete: X metrics
[OK] Created chart: chart_1.png
[OK] Created chart: chart_2.png
[OK] Report generated: <name>_report_MM_YYYY.md

[SUCCESS] Report Generation Complete!
```

## Troubleshooting

Nếu có lỗi:

### "No data file found"
→ Chạy: `cd data/<name> && python create_sample_data.py`

### "Module not found"
→ Check: `agents/<name>_agent/__init__.py` exists
→ Check: imports đúng

### "Encoding error"
→ Run với: `PYTHONIOENCODING=utf-8 python examples/quick_test.py`

### Charts không tạo được
→ Check: matplotlib installed
→ Check: output_dir writable

## Success Criteria

Test pass nếu:
- ✅ Agent initialized
- ✅ Data loaded
- ✅ Analysis completed
- ✅ Charts created
- ✅ Report generated
- ✅ No errors

## Next Steps After Test Pass

1. **Configure Claude Desktop:**
   ```json
   {
     "<name>-agent": {
       "command": "python",
       "args": ["path/to/mcp_servers/<name>_agent_server.py"],
       "env": {
         "PYTHONPATH": "path/to/company-agents"
       }
     }
   }
   ```

2. **Restart Claude Desktop**

3. **Test via chat:**
   ```
   Tạo báo cáo <name> tháng 11/2024
   ```

---

Hỏi user agent nào cần test và tiến hành!
