# Add MCP Tool

Giúp user thêm MCP tool mới vào agent.

## Your Task

Hướng dẫn và implement thêm MCP tool mới vào agent đã có.

## Background

Mỗi agent có MCP server với tools cơ bản:
- `create_<name>_report` - Tạo báo cáo
- `list_<name>_reports` - List báo cáo

User có thể muốn thêm tools như:
- `analyze_<entity>` - Phân tích chi tiết entity
- `compare_<entities>` - So sánh nhiều entities
- `get_<metric>` - Lấy metric cụ thể
- `export_to_<format>` - Export data
- Custom tools khác

## Steps

1. **Thu thập yêu cầu:**
   - Agent nào cần thêm tool
   - Tool name & description
   - Input parameters
   - Expected output
   - Business logic

2. **Implement tool trong MCP server:**
   - Add tool definition trong `list_tools()`
   - Implement handler method
   - Add to `call_tool()` dispatcher

3. **Test tool:**
   - Test qua MCP
   - Verify output
   - Handle errors

## Template

### 1. Add Tool Definition

**File: `mcp_servers/<name>_agent_server.py`**

```python
@self.server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        # Existing tools...

        # NEW TOOL
        types.Tool(
            name="tool_name",
            description="Tool description in Vietnamese",
            inputSchema={
                "type": "object",
                "properties": {
                    "param1": {
                        "type": "string",
                        "description": "Parameter description"
                    },
                    "param2": {
                        "type": "number",
                        "description": "Another parameter"
                    }
                },
                "required": ["param1"]
            }
        )
    ]
```

### 2. Implement Handler

```python
async def _tool_name(self, args: dict) -> list[types.TextContent]:
    """
    Handler for new tool

    Args:
        args: Tool arguments

    Returns:
        Tool response
    """
    try:
        # Extract parameters
        param1 = args.get("param1")
        param2 = args.get("param2", default_value)

        # Validate
        if not param1:
            return [types.TextContent(
                type="text",
                text="[ERROR] param1 is required"
            )]

        # Business logic
        result = self.agent.some_method(param1, param2)

        # Format response
        if result['success']:
            response = f"""[SUCCESS] Tool executed!

Result: {result['data']}
"""
        else:
            response = f"[ERROR] {result['message']}"

        return [types.TextContent(type="text", text=response)]

    except Exception as e:
        return [types.TextContent(
            type="text",
            text=f"[ERROR] {str(e)}"
        )]
```

### 3. Add to Dispatcher

```python
@self.server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None):
    try:
        if name == "existing_tool":
            return await self._existing_tool(arguments or {})

        # ADD NEW TOOL
        elif name == "tool_name":
            return await self._tool_name(arguments or {})

        else:
            raise ValueError(f"Unknown tool: {name}")
```

## Common Tool Examples

### 1. Analyze Specific Entity

```python
types.Tool(
    name="analyze_employee",
    description="Phân tích chi tiết một nhân viên cụ thể",
    inputSchema={
        "type": "object",
        "properties": {
            "employee_id": {
                "type": "string",
                "description": "Mã nhân viên"
            },
            "month": {"type": "number"},
            "year": {"type": "number"}
        },
        "required": ["employee_id", "month", "year"]
    }
)

async def _analyze_employee(self, args: dict):
    employee_id = args.get("employee_id")
    month = int(args.get("month"))
    year = int(args.get("year"))

    # Load data
    data_file = self.agent.find_data(month, year)
    if not data_file:
        return error_response("Data not found")

    df = self.agent.load_data(data_file)

    # Filter by employee
    employee_data = df[df['employee_id'] == employee_id]

    if len(employee_data) == 0:
        return error_response(f"Employee {employee_id} not found")

    # Analyze
    analysis = {
        'name': employee_data.iloc[0]['name'],
        'department': employee_data.iloc[0]['department'],
        'salary': employee_data.iloc[0]['salary'],
        # More metrics...
    }

    response = format_employee_report(analysis)
    return [types.TextContent(type="text", text=response)]
```

### 2. Compare Entities

```python
types.Tool(
    name="compare_departments",
    description="So sánh hiệu suất giữa các phòng ban",
    inputSchema={
        "type": "object",
        "properties": {
            "departments": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List phòng ban cần so sánh"
            },
            "month": {"type": "number"},
            "year": {"type": "number"}
        },
        "required": ["departments", "month", "year"]
    }
)

async def _compare_departments(self, args: dict):
    departments = args.get("departments", [])
    month = int(args.get("month"))
    year = int(args.get("year"))

    # Load & analyze
    result = self.agent.run(month, year)
    analysis = result['analysis']

    # Compare
    comparison = {}
    for dept in departments:
        dept_data = analysis['data'][
            analysis['data']['department'] == dept
        ]
        comparison[dept] = {
            'count': len(dept_data),
            'avg_salary': dept_data['salary'].mean(),
            # More metrics...
        }

    response = format_comparison(comparison)
    return [types.TextContent(type="text", text=response)]
```

### 3. Get Specific Metric

```python
types.Tool(
    name="get_metric",
    description="Lấy một metric cụ thể",
    inputSchema={
        "type": "object",
        "properties": {
            "metric_name": {
                "type": "string",
                "enum": ["total_revenue", "average_salary", "headcount"],
                "description": "Tên metric"
            },
            "month": {"type": "number"},
            "year": {"type": "number"}
        },
        "required": ["metric_name", "month", "year"]
    }
)

async def _get_metric(self, args: dict):
    metric_name = args.get("metric_name")
    month = int(args.get("month"))
    year = int(args.get("year"))

    # Quick analysis (no full report)
    result = self.agent.run(month, year)

    if result['success']:
        metric_value = result['analysis'].get(metric_name)
        response = f"{metric_name}: {metric_value}"
    else:
        response = f"[ERROR] {result['message']}"

    return [types.TextContent(type="text", text=response)]
```

### 4. Export Data

```python
types.Tool(
    name="export_to_excel",
    description="Export dữ liệu phân tích ra Excel",
    inputSchema={
        "type": "object",
        "properties": {
            "month": {"type": "number"},
            "year": {"type": "number"},
            "output_path": {
                "type": "string",
                "description": "Đường dẫn file output (optional)"
            }
        },
        "required": ["month", "year"]
    }
)

async def _export_to_excel(self, args: dict):
    month = int(args.get("month"))
    year = int(args.get("year"))
    output_path = args.get("output_path") or f"export_{month}_{year}.xlsx"

    # Get data
    result = self.agent.run(month, year)

    if result['success']:
        df = result['analysis']['data']

        # Export
        df.to_excel(output_path, index=False)

        response = f"[SUCCESS] Exported to {output_path}"
    else:
        response = f"[ERROR] {result['message']}"

    return [types.TextContent(type="text", text=response)]
```

## Example Session

```
User: /add-mcp-tool

You: Tool nào bạn muốn thêm vào agent nào?

User: Tôi muốn thêm tool "analyze_product" vào Sales Agent
      để phân tích chi tiết một sản phẩm

You: Tuyệt! Tool này cần parameters gì?

User: product_name, month, year

You: Output mong muốn?

User: Thống kê về sản phẩm: doanh thu, số lượng bán,
      top khách hàng, xu hướng theo ngày

You: Tôi sẽ implement tool này:

[Create tool definition]
[Implement handler]
[Add to dispatcher]

Done! Test tool:
1. Restart MCP server
2. Chat: "Phân tích sản phẩm Laptop tháng 10/2024"
```

## Testing New Tool

### Via MCP (trong Claude Desktop):

```
Sau khi add tool và restart Claude Desktop:

Chat: "Phân tích sản phẩm Laptop tháng 10/2024"

Expected: Tool analyze_product được gọi với params:
- product_name: "Laptop"
- month: 10
- year: 2024

Response: Detailed product analysis
```

### Direct Test (không cần Claude):

```python
# test_mcp_tool.py
import asyncio
from mcp_servers.sales_agent_server import SalesAgentMCPServer

async def test():
    server = SalesAgentMCPServer()

    # Test tool
    result = await server._analyze_product({
        'product_name': 'Laptop',
        'month': 10,
        'year': 2024
    })

    print(result[0].text)

asyncio.run(test())
```

## Best Practices

1. **Clear naming:**
   - Tool name: verb_noun (analyze_product, get_metric)
   - Handler: `_tool_name` (private method)

2. **Validation:**
   - Check required params
   - Validate param types
   - Return clear errors

3. **Error handling:**
   - Try-except blocks
   - User-friendly messages
   - Don't expose internal errors

4. **Documentation:**
   - Clear description
   - Document parameters
   - Examples in docstrings

5. **Response formatting:**
   - Consistent format
   - Use Markdown
   - Include relevant data

---

Hỏi user tool gì cần thêm vào agent nào!
