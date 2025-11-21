# 🚀 Hướng Dẫn Cài Đặt BackOffice Kho Agent

**Phiên bản:** 2.0.0
**Cập nhật:** 2025-11-21
**Dành cho:** Người dùng mới clone repository

---

## 📖 Mục Lục

1. [Giới Thiệu](#giới-thiệu)
2. [Yêu Cầu Hệ Thống](#yêu-cầu-hệ-thống)
3. [Các Bước Cài Đặt](#các-bước-cài-đặt)
4. [Cấu Trúc Dự Án](#cấu-trúc-dự-án)
5. [Google Cloud Setup](#google-cloud-setup)
6. [Google Sheets Configuration](#google-sheets-configuration)
7. [Claude Desktop Configuration](#claude-desktop-configuration)
8. [Testing & Verification](#testing--verification)
9. [Troubleshooting](#troubleshooting)
10. [FAQ](#faq)

---

## 🎯 Giới Thiệu

**BackOffice Kho Agent** là hệ thống tự động hóa quản lý tồn kho và tạo phiếu mua hàng cho phòng xét nghiệm y tế. Agent tích hợp với Claude Desktop thông qua giao thức MCP (Model Context Protocol).

### Chức năng chính:

- ✅ Tính toán VTTH (Vật Tư Tiêu Hao) theo số khách hàng và gói dịch vụ
- ✅ Tính toán hóa chất bao gồm QC/CALIB
- ✅ So sánh với tồn kho trên Google Sheets
- ✅ Tự động tạo phiếu mua hàng
- ✅ Tích hợp hoàn toàn với Claude Desktop

### Workflow tự động:

```
User nói: "Tạo phiếu mua hàng cho 100 khách gói đồng"
         ↓
Claude Desktop gọi MCP Agent
         ↓
Agent tự động:
  1. Tính VTTH (28 items)
  2. Load inventory từ Google Sheets
  3. So sánh và tìm items cần mua
  4. Tạo phiếu mua hàng trên Google Sheets
         ↓
Trả kết quả về cho user với link Google Sheets
```

---

## 💻 Yêu Cầu Hệ Thống

### Phần mềm bắt buộc:

| Phần mềm | Phiên bản | Mục đích |
|----------|-----------|----------|
| **Python** | 3.10 trở lên | Runtime cho agent |
| **Git** | Latest | Clone repository |
| **Claude Desktop** | Latest | Giao diện tương tác |
| **Google Cloud Project** | N/A | Google Sheets API |

### Tài khoản cần có:

- ✅ Google Cloud account (có thể free tier)
- ✅ Claude Desktop account
- ✅ Google Sheets access

### Kiến thức tối thiểu:

- Biết dùng command line cơ bản
- Biết tạo/chỉnh sửa file JSON
- Hiểu cơ bản về Google Sheets

---

## 📦 Các Bước Cài Đặt

### BƯỚC 1: Clone Repository

```bash
# Clone repository
git clone <repository-url>
cd company-agents

# Kiểm tra cấu trúc
ls -la
```

**Kết quả mong đợi:**
```
agents/
mcp_servers/
Config/
tests/
requirements.txt
README.md
...
```

---

### BƯỚC 2: Setup Python Virtual Environment

#### Windows:
```bash
# Tạo virtual environment
python -m venv venv

# Activate
venv\Scripts\activate

# Verify
python --version  # Phải >= 3.10
```

#### Linux/Mac:
```bash
# Tạo virtual environment
python3 -m venv venv

# Activate
source venv/bin/activate

# Verify
python --version  # Phải >= 3.10
```

**✅ Thành công khi:** Thấy `(venv)` ở đầu command prompt

---

### BƯỚC 3: Cài Đặt Dependencies

```bash
# Cài tất cả packages
pip install -r requirements.txt

# Cài thêm Google Sheets packages (quan trọng!)
pip install gspread google-auth google-auth-oauthlib

# Verify installation
pip list | grep gspread
pip list | grep google-auth
```

**Packages chính:**
- `pandas` - Xử lý data
- `gspread` - Google Sheets API
- `google-auth` - Google authentication
- `mcp` - MCP protocol
- `pyyaml` - Config files
- `openpyxl` - Excel files

**⚠️ Lưu ý:** Nếu gặp lỗi installation, thử:
```bash
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

---

### BƯỚC 4: Google Cloud & Service Account Setup

#### 4.1. Tạo Google Cloud Project

1. Truy cập: https://console.cloud.google.com
2. Click **"New Project"**
3. Đặt tên: `BackOffice-Kho-Agent` (hoặc tên tùy ý)
4. Click **"Create"**

#### 4.2. Enable Google Sheets API

1. Chọn project vừa tạo
2. Menu **"APIs & Services"** → **"Library"**
3. Tìm **"Google Sheets API"**
4. Click **"Enable"**

#### 4.3. Tạo Service Account

1. Menu **"APIs & Services"** → **"Credentials"**
2. Click **"Create Credentials"** → **"Service Account"**
3. Điền thông tin:
   - **Service account name:** `backoffice-kho-agent`
   - **Service account ID:** (auto-generate)
   - **Description:** "Agent for warehouse management"
4. Click **"Create and Continue"**
5. **Role:** Chọn **"Editor"** (hoặc "Viewer" nếu chỉ đọc)
6. Click **"Done"**

#### 4.4. Download Service Account Key

1. Vào **"Service Accounts"** tab
2. Click vào service account vừa tạo
3. Tab **"Keys"** → **"Add Key"** → **"Create new key"**
4. Chọn **"JSON"**
5. Click **"Create"** → File JSON sẽ được download

#### 4.5. Setup Service Account Key

```bash
# Tạo thư mục Config (nếu chưa có)
mkdir -p Config

# Copy file JSON vào Config/
# Đổi tên file thành: service-account-key.json
cp ~/Downloads/backoffice-kho-agent-*.json Config/service-account-key.json

# Verify
ls -la Config/service-account-key.json
```

**⚠️ BẢO MẬT:**
- **KHÔNG** commit file này lên Git
- File `.gitignore` đã loại trừ `Config/service-account-key.json`
- Giữ file này an toàn

#### 4.6. Lấy Service Account Email

```bash
# Mở file JSON và tìm email
cat Config/service-account-key.json | grep "client_email"
```

**Ví dụ email:**
```
backoffice-kho-agent@your-project.iam.gserviceaccount.com
```

**Lưu lại email này** - sẽ dùng ở bước tiếp theo!

---

### BƯỚC 5: Google Sheets Configuration

#### 5.1. Tạo hoặc Copy Spreadsheet

**Option A: Sử dụng spreadsheet mẫu**

Nếu có spreadsheet mẫu với ID: `1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800`

1. Mở link: https://docs.google.com/spreadsheets/d/1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800
2. **File** → **Make a copy**
3. Đổi tên: `BackOffice Kho - <Tên công ty>`
4. Lưu lại **Spreadsheet ID** từ URL

**Option B: Tạo spreadsheet mới**

1. Tạo Google Sheets mới
2. Tạo 7 sheets với tên chính xác:
   - `VTTH`
   - `Hoa Chat Chi Tiet`
   - `Hoa Chat`
   - `Inventory`
   - `Phiếu Mua Hàng`
   - `Chi Tiết Phiếu Mua Hàng`
   - `Phiếu mua hàng mẫu version 1`

#### 5.2. Share Spreadsheet với Service Account

1. Mở Google Sheets
2. Click **"Share"** (góc trên bên phải)
3. Paste **service account email** (từ bước 4.6)
4. Chọn quyền: **"Editor"**
5. **QUAN TRỌNG:** Bỏ tick **"Notify people"** (không cần gửi email)
6. Click **"Share"**

**✅ Thành công khi:** Service account email xuất hiện trong danh sách "People with access"

#### 5.3. Setup Inventory Sheet

**Format bắt buộc của sheet "Inventory":**

| product_name | quantity | unit | last_updated | notes |
|--------------|----------|------|--------------|-------|
| Lọ đựng nước tiểu | 217 | 101 lọ / túi | 2025-11-18 | |
| Băng cá nhân | 623 | 103 cái / bịch | 2025-11-18 | |

**Cột bắt buộc:**
- `product_name` (Text) - Tên sản phẩm
- `quantity` (Number) - Số lượng tồn kho

**Cột tùy chọn:**
- `unit` - Đơn vị/quy cách
- `last_updated` - Ngày cập nhật
- `notes` - Ghi chú

**Chạy script import (nếu có file Excel tồn kho):**
```bash
# Đảm bảo có file tonkho_clean.xlsx
python setup_inventory_sheet.py
```

---

### BƯỚC 6: Cập Nhật Configuration

#### 6.1. Setup .env file (tùy chọn)

```bash
# Copy example
cp .env.example .env

# Chỉnh sửa nếu cần
nano .env  # hoặc dùng text editor
```

**Nội dung .env cơ bản:**
```bash
# Data directories
DATA_DIR=./data
REPORTS_DIR=./reports

# Logging
LOG_LEVEL=INFO
```

#### 6.2. Update config.yaml

**File:** `agents/backoffice_kho_agent/config.yaml`

**Cập nhật các giá trị sau:**

```yaml
# Google Sheets Configuration
google_sheets:
  spreadsheet_id: "YOUR_SPREADSHEET_ID_HERE"  # ← Thay bằng ID của bạn
  service_account_key: "ABSOLUTE_PATH_TO_service-account-key.json"  # ← Đường dẫn tuyệt đối!

  sheets:
    vtth: "VTTH"
    chemical_details: "Hoa Chat Chi Tiet"
    qc_calib: "Hoa Chat"
    inventory: "Inventory"  # ← Sheet tồn kho
    purchase_orders: "Phiếu Mua Hàng"
    po_line_items: "Chi Tiết Phiếu Mua Hàng"
    po_template: "Phiếu mua hàng mẫu version 1"
```

**Ví dụ đường dẫn tuyệt đối:**

**Windows:**
```yaml
service_account_key: "D:\\Projects\\company-agents\\Config\\service-account-key.json"
```

**Linux/Mac:**
```yaml
service_account_key: "/home/user/projects/company-agents/Config/service-account-key.json"
```

**⚠️ Lưu ý:**
- Windows: Dùng `\\` hoặc `/` (KHÔNG dùng `\` đơn)
- Phải là **đường dẫn tuyệt đối** (full path từ root)

---

### BƯỚC 7: Test Agent

#### 7.1. Test khởi tạo Agent

```bash
python -c "from agents.backoffice_kho_agent import BackOfficeKhoAgent; agent = BackOfficeKhoAgent(); print('✅ Agent initialized successfully')"
```

**✅ Thành công:** In ra "✅ Agent initialized successfully"

**❌ Lỗi thường gặp:**
```
ModuleNotFoundError: No module named 'gspread'
→ Chạy: pip install gspread google-auth
```

#### 7.2. Test kết nối Google Sheets

```bash
python -c "
from agents.backoffice_kho_agent import BackOfficeKhoAgent
agent = BackOfficeKhoAgent()
inv = agent._load_inventory_from_sheets()
print(f'✅ Loaded {len(inv)} items from inventory')
"
```

**✅ Thành công:** In ra số lượng items trong inventory

**❌ Lỗi thường gặp:**
```
gspread.exceptions.APIError: [403] Permission denied
→ Kiểm tra lại: đã share spreadsheet với service account chưa?

WorksheetNotFound: Inventory
→ Tạo sheet "Inventory" trong Google Sheets
```

#### 7.3. Test tính VTTH

```bash
python -c "
from agents.backoffice_kho_agent import BackOfficeKhoAgent
agent = BackOfficeKhoAgent()
result = agent.calculate_vtth_requirements(100, 'basic')
print(f'✅ VTTH calculated: {len(result[\"items\"])} items')
print(f'Package: {result[\"context\"][\"package_name\"]}')
"
```

**✅ Thành công:** In ra số lượng VTTH items (thường là 28)

#### 7.4. Test full workflow

```bash
python test_backoffice_kho_manual.py
```

**✅ Thành công:** Chạy qua tất cả workflows không lỗi

---

### BƯỚC 8: Configure Claude Desktop

#### 8.1. Tìm file config của Claude Desktop

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

**Đường dẫn đầy đủ thường là:**
```
C:\Users\<YOUR_USERNAME>\AppData\Roaming\Claude\claude_desktop_config.json
```

**Mac:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Linux:**
```
~/.config/Claude/claude_desktop_config.json
```

#### 8.2. Mở file config

**Windows:**
```bash
# Mở bằng Notepad
notepad %APPDATA%\Claude\claude_desktop_config.json

# Hoặc VS Code
code %APPDATA%\Claude\claude_desktop_config.json
```

**Mac/Linux:**
```bash
# Mở bằng text editor
nano ~/Library/Application\ Support/Claude/claude_desktop_config.json

# Hoặc VS Code
code ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

#### 8.3. Thêm MCP Server config

**Nếu file rỗng hoặc chỉ có `{}`:**

```json
{
  "mcpServers": {
    "backoffice-kho": {
      "command": "D:\\Projects\\company-agents\\venv\\Scripts\\python.exe",
      "args": [
        "D:\\Projects\\company-agents\\mcp_servers\\backoffice_kho_agent_server.py"
      ],
      "env": {
        "PYTHONPATH": "D:\\Projects\\company-agents",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

**Nếu file đã có mcpServers khác:**

```json
{
  "mcpServers": {
    "existing-server": {
      ...
    },
    "backoffice-kho": {
      "command": "D:\\Projects\\company-agents\\venv\\Scripts\\python.exe",
      "args": [
        "D:\\Projects\\company-agents\\mcp_servers\\backoffice_kho_agent_server.py"
      ],
      "env": {
        "PYTHONPATH": "D:\\Projects\\company-agents",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

#### 8.4. Cập nhật đường dẫn

**⚠️ QUAN TRỌNG:** Thay đổi các đường dẫn sau theo máy của bạn:

1. **`command`** - Đường dẫn đến Python trong venv

   **Windows:**
   ```
   D:\\Projects\\company-agents\\venv\\Scripts\\python.exe
   ```

   **Mac/Linux:**
   ```
   /home/user/projects/company-agents/venv/bin/python
   ```

2. **`args[0]`** - Đường dẫn đến MCP server script

   **Windows:**
   ```
   D:\\Projects\\company-agents\\mcp_servers\\backoffice_kho_agent_server.py
   ```

   **Mac/Linux:**
   ```
   /home/user/projects/company-agents/mcp_servers/backoffice_kho_agent_server.py
   ```

3. **`env.PYTHONPATH`** - Đường dẫn đến root của project

   **Windows:**
   ```
   D:\\Projects\\company-agents
   ```

   **Mac/Linux:**
   ```
   /home/user/projects/company-agents
   ```

**Cách lấy đường dẫn tuyệt đối:**

**Windows:**
```bash
# Vào thư mục project
cd D:\Projects\company-agents

# In đường dẫn
cd
# Output: D:\Projects\company-agents

# Đường dẫn Python
venv\Scripts\python.exe -c "import sys; print(sys.executable)"
# Output: D:\Projects\company-agents\venv\Scripts\python.exe
```

**Mac/Linux:**
```bash
# Vào thư mục project
cd ~/projects/company-agents

# In đường dẫn
pwd
# Output: /home/user/projects/company-agents

# Đường dẫn Python
venv/bin/python -c "import sys; print(sys.executable)"
# Output: /home/user/projects/company-agents/venv/bin/python
```

#### 8.5. Validate JSON

**Kiểm tra syntax JSON:**
```bash
# Windows
python -m json.tool %APPDATA%\Claude\claude_desktop_config.json

# Mac/Linux
python -m json.tool ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**✅ Thành công:** Không có lỗi syntax

**❌ Lỗi syntax:** Sửa lại dấu ngoặc, dấu phẩy

#### 8.6. Restart Claude Desktop

**⚠️ QUAN TRỌNG:** Phải restart Claude Desktop để load config mới

**Windows:**
1. Right-click Claude Desktop icon trong system tray
2. Chọn "Quit"
3. Mở lại Claude Desktop

**Mac:**
1. Cmd+Q để quit hoàn toàn
2. Mở lại Claude Desktop

**Kiểm tra logs (nếu có lỗi):**

**Windows:**
```
%APPDATA%\Claude\logs\
```

**Mac:**
```
~/Library/Logs/Claude/
```

---

### BƯỚC 9: Test với Claude Desktop

#### 9.1. Mở Claude Desktop

**Kiểm tra MCP server đã load:**

Gõ slash `/` trong chat box → Xem có tool **"backoffice-kho"** không

#### 9.2. Test workflows

**Test 1: Tính VTTH**
```
Tính VTTH cho 100 khách gói đồng
```

**Kết quả mong đợi:**
```
✅ Đã tính VTTH cho 100 khách hàng - Bronze Package (Gói đồng)
Tổng số items: 28
...
```

**Test 2: Tạo phiếu mua hàng (ONE-STEP)**
```
Tạo phiếu mua hàng cho 100 khách gói đồng
```

**Kết quả mong đợi:**
```
✅ Purchase Order Created Successfully

Purchase Order ID: Phiếu_20251121_HHMMSS
Date: 21/11/2025
...
🔗 View Purchase Order: https://docs.google.com/spreadsheets/d/...
```

**Test 3: List purchase orders**
```
Liệt kê 5 phiếu mua hàng gần nhất
```

**Kết quả mong đợi:**
```
📋 Recent Purchase Orders (5 most recent)
...
```

---

## 📁 Cấu Trúc Dự Án

```
company-agents/
│
├── agents/
│   ├── __init__.py
│   ├── backoffice_kho_agent/
│   │   ├── __init__.py
│   │   ├── agent.py              # Core agent logic (900+ lines)
│   │   ├── tools.py              # Helper functions
│   │   ├── config.yaml           # Configuration file
│   │   └── README.md             # Agent documentation
│   │
│   └── sales_agent/              # Sales agent (khác)
│
├── mcp_servers/
│   └── backoffice_kho_agent_server.py  # MCP server cho Claude Desktop
│
├── Config/
│   ├── service-account-key.json  # ⚠️ Google credentials (không commit)
│   └── inventory_templates/      # File mẫu tồn kho
│
├── tests/
│   └── unit/
│       └── test_backoffice_kho_agent.py
│
├── test_backoffice_kho_manual.py      # Test manual workflows
├── test_inventory_comparison.py       # Test inventory comparison
├── test_generate_purchase_order.py    # Test PO generation
├── test_unit_field.py                 # Test unit field capture
├── setup_inventory_sheet.py           # Setup Google Sheets inventory
│
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── .gitignore                     # Git ignore rules
│
├── README.md                      # Tổng quan dự án
├── SETUP_GUIDE.md                 # ← File này
├── BACKOFFICE_KHO_QUICKSTART.md  # Quick start guide
├── CLAUDE_DESKTOP_USAGE_GUIDE.md # Claude Desktop usage
│
└── SIMPLIFICATION_COMPLETE.md     # Version 2.0 changes
```

---

## ☁️ Google Cloud Setup

### Chi tiết về Service Account

**Service Account là gì?**
- Là tài khoản đặc biệt cho ứng dụng (không phải user)
- Có email riêng: `xxx@xxx.iam.gserviceaccount.com`
- Dùng JSON key để authenticate (không cần password)

**Tại sao cần Service Account?**
- Agent chạy tự động, không có user login
- Bảo mật hơn: không dùng OAuth user credentials
- Dễ quản lý permissions

**Permissions cần thiết:**
- **Google Sheets API**: Read và Write
- **Role**: Editor (hoặc custom role với sheets.spreadsheets.*)

---

## 📊 Google Sheets Configuration

### Spreadsheet Structure

**7 sheets bắt buộc:**

#### 1. VTTH (Medical Supplies Master Data)
- Cột 3: Tên VTTH
- Cột 5: Đơn vị lớn (Box, Bag...)
- Cột 6: Quy đổi (số lượng đơn vị nhỏ / đơn vị lớn)
- Cột 7: Bronze Package marker ("x")
- Cột 9: Gold Package marker ("x")
- Cột 11: Silver Package marker ("x")

#### 2. Hoa Chat Chi Tiet (Chemical Details - PRIMARY)
- Cột 3: Tên hóa chất
- Cột 5: Loại hóa chất ("Chạy mẫu", "Dung dịch", "Wash"...)
- Cột 9: Vials per box
- Cột 10: Tests per vial
- Cột 13: Bronze Package marker ("x")
- Cột 12: Gold Package marker ("x")
- Cột 14: Silver Package marker ("x")

#### 3. Hoa Chat (Chemical QC/CALIB Lookup - SECONDARY)
- Cột 3: Tên hóa chất
- Cột 16: QC tests per run
- Cột 24: Calibration tests per run

#### 4. Inventory (Current Stock)
- **Tự động load bởi agent**
- Cột A: product_name
- Cột B: quantity
- Cột C: unit (quy cách)
- Cột D: last_updated
- Cột E: notes

#### 5. Phiếu Mua Hàng (PO Metadata)
- Tracking purchase orders
- Auto-populated by agent

#### 6. Chi Tiết Phiếu Mua Hàng (PO Line Items)
- Tracking line items per PO
- Auto-populated by agent

#### 7. Phiếu mua hàng mẫu version 1 (PO Template)
- Template được copy khi tạo PO mới
- Chứa formatting, formulas

---

## 💬 Claude Desktop Configuration

### Config File Location

| OS | Path |
|----|------|
| **Windows 10/11** | `C:\Users\<USERNAME>\AppData\Roaming\Claude\claude_desktop_config.json` |
| **macOS** | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| **Linux** | `~/.config/Claude/claude_desktop_config.json` |

### Config Structure

```json
{
  "mcpServers": {
    "server-name": {
      "command": "path/to/python",
      "args": ["path/to/script.py"],
      "env": {
        "ENV_VAR": "value"
      }
    }
  }
}
```

### Environment Variables

- **PYTHONPATH**: Root của project (để import modules)
- **PYTHONIOENCODING**: `utf-8` (để xử lý tiếng Việt)
- **PYTHONUTF8**: `1` (Python 3.7+ UTF-8 mode)

---

## 🧪 Testing & Verification

### Test Scripts

#### 1. test_backoffice_kho_manual.py
**Mục đích:** Test tất cả workflows

```bash
python test_backoffice_kho_manual.py
```

**Test:**
- Agent initialization
- VTTH calculation
- Inventory loading
- Inventory comparison
- Purchase order generation

#### 2. test_inventory_comparison.py
**Mục đích:** Test so sánh inventory

```bash
python test_inventory_comparison.py
```

**Test:**
- Unit conversion
- Fuzzy matching
- Shortage calculation

#### 3. test_generate_purchase_order.py
**Mục đích:** Test tạo phiếu mua hàng

```bash
python test_generate_purchase_order.py
```

**Test:**
- Google Sheets write
- PO formatting
- Column alignment

#### 4. Unit Tests với pytest

```bash
# Chạy tất cả unit tests
pytest tests/unit/ -v

# Chạy với coverage
pytest tests/unit/ --cov=agents.backoffice_kho_agent --cov-report=html

# Xem coverage report
open htmlcov/index.html  # Mac/Linux
start htmlcov/index.html  # Windows
```

### Verification Checklist

- [ ] Agent khởi tạo không lỗi
- [ ] Load được inventory từ Google Sheets
- [ ] Tính VTTH cho 3 gói dịch vụ (gold, basic, silver)
- [ ] Tính hóa chất với QC/CALIB
- [ ] So sánh inventory thành công
- [ ] Tạo phiếu mua hàng trên Google Sheets
- [ ] Claude Desktop nhận diện được agent
- [ ] Workflows chạy qua Claude Desktop

---

## 🔧 Troubleshooting

### Lỗi thường gặp

#### 1. ModuleNotFoundError: No module named 'gspread'

**Nguyên nhân:** Chưa cài gspread

**Giải pháp:**
```bash
pip install gspread google-auth google-auth-oauthlib
```

---

#### 2. gspread.exceptions.APIError: [403] Permission denied

**Nguyên nhân:** Spreadsheet chưa được share với service account

**Giải pháp:**
1. Mở Google Sheets
2. Click **Share**
3. Thêm service account email
4. Chọn quyền **Editor**
5. Bỏ tick "Notify people"
6. Click **Share**

**Kiểm tra service account email:**
```bash
cat Config/service-account-key.json | grep "client_email"
```

---

#### 3. WorksheetNotFound: Inventory

**Nguyên nhân:** Sheet "Inventory" không tồn tại

**Giải pháp:**
```bash
# Option 1: Chạy setup script
python setup_inventory_sheet.py

# Option 2: Tạo thủ công
# Mở Google Sheets → Tạo sheet mới tên "Inventory"
# Thêm headers: product_name, quantity, unit, last_updated, notes
```

---

#### 4. FileNotFoundError: service-account-key.json

**Nguyên nhân:** File không tồn tại hoặc đường dẫn sai

**Giải pháp:**
```bash
# Kiểm tra file tồn tại
ls Config/service-account-key.json

# Kiểm tra đường dẫn trong config.yaml
cat agents/backoffice_kho_agent/config.yaml | grep service_account_key

# Sửa thành đường dẫn tuyệt đối
# Windows: D:\\Projects\\company-agents\\Config\\service-account-key.json
# Linux/Mac: /home/user/projects/company-agents/Config/service-account-key.json
```

---

#### 5. Claude Desktop không thấy agent

**Nguyên nhân:** Config sai hoặc chưa restart

**Giải pháp:**

1. **Kiểm tra config file:**
```bash
# Windows
python -m json.tool %APPDATA%\Claude\claude_desktop_config.json

# Mac
python -m json.tool ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

2. **Kiểm tra đường dẫn:**
- Phải là đường dẫn tuyệt đối
- Windows: Dùng `\\` hoặc `/`
- File python.exe phải tồn tại

3. **Restart Claude Desktop:**
- Quit hoàn toàn (Cmd+Q hoặc right-click quit)
- Mở lại

4. **Kiểm tra logs:**
```bash
# Windows
type %APPDATA%\Claude\logs\mcp*.log

# Mac
cat ~/Library/Logs/Claude/mcp*.log
```

---

#### 6. Invalid service package

**Nguyên nhân:** Tên gói dịch vụ không đúng

**Giải pháp:**

**Valid inputs:**

| Code | Vietnamese | English |
|------|-----------|---------|
| `basic` | `gói đồng` | `bronze package` |
| `gold` | `gói vàng` | `gold package` |
| `silver` | `gói bạc` | `silver package` |

**Ví dụ:**
```
✅ "Tính VTTH cho 100 khách gói đồng"
✅ "Calculate VTTH for 100 customers, basic package"
✅ "Tạo PO cho 100 khách bronze"

❌ "Tính VTTH cho 100 khách gói cơ bản" (sai tên tiếng Việt)
❌ "Calculate VTTH for 100 customers, platinum" (không có gói platinum)
```

---

#### 7. Quota exceeded for quota metric 'Read requests'

**Nguyên nhân:** Vượt quá giới hạn Google Sheets API (60 requests/minute/user)

**Giải pháp:**
- Đợi 1-2 phút
- Giảm số lần gọi API
- Sử dụng caching nếu có thể

---

#### 8. UnicodeEncodeError: 'charmap' codec can't encode character

**Nguyên nhân:** Windows console không hỗ trợ UTF-8

**Giải pháp:**

**Option 1: Set encoding trong script**
```python
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
```

**Option 2: Set environment variable**
```bash
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
```

**Option 3: Dùng Windows Terminal**
- Modern Windows 10/11 terminal hỗ trợ UTF-8 tốt hơn

---

#### 9. Column alignment issues in PO

**Nguyên nhân:** Template structure thay đổi

**Giải pháp:**

Kiểm tra file `agents/backoffice_kho_agent/agent.py` dòng 867-878:

```python
line_items.append([
    i,                       # Column A: STT
    item['product_name'],    # Column B: Tên hàng
    '',                      # Column C: (spacing)
    item.get('unit', ''),    # Column D: Quy cách
    item['large_unit'],      # Column E: ĐVT
    item['purchase_large'],  # Column F: Số lượng
    f"Phục vụ..."           # Column G: Mục đích
])
```

Verify template columns match this structure.

---

## ❓ FAQ

### Q1: Tôi có thể dùng spreadsheet của riêng mình không?

**A:** Có! Chỉ cần:
1. Copy template hoặc tạo mới với 7 sheets đúng tên
2. Share với service account
3. Update `spreadsheet_id` trong `config.yaml`

---

### Q2: Phải dùng Windows hay có thể dùng Mac/Linux?

**A:** Hệ thống chạy được trên cả 3 platforms:
- Windows 10/11 ✅
- macOS ✅
- Linux ✅

Chỉ khác nhau về đường dẫn file và cách activate venv.

---

### Q3: Google Sheets có giới hạn gì không?

**A:** Có:
- **Read requests:** 60/minute/user
- **Write requests:** 60/minute/user
- **Cells:** 10 million cells/spreadsheet

Với sử dụng bình thường, không vấn đề gì.

---

### Q4: Có thể dùng nhiều service account không?

**A:** Có, nhưng không cần thiết. Một service account đủ cho nhiều users.

Nếu muốn tách biệt permissions, có thể:
1. Tạo service account riêng cho từng môi trường (dev, prod)
2. Update `config.yaml` cho từng environment

---

### Q5: Làm sao để backup data?

**A:** Data được lưu trên Google Sheets nên đã có backup tự động của Google.

Để backup local:
1. **File** → **Download** → **Microsoft Excel (.xlsx)**
2. Hoặc dùng Google Takeout

---

### Q6: Có thể thêm gói dịch vụ mới không?

**A:** Có!

**Bước 1:** Update `config.yaml`:
```yaml
service_packages:
  gold: {...}
  basic: {...}
  silver: {...}
  platinum:  # ← Thêm mới
    name: "Gói bạch kim"
    english_name: "Platinum Package"
    vtth_column_index: 15  # Cột mới trong VTTH sheet
    chemical_column_index: 16  # Cột mới trong Hoa Chat Chi Tiet sheet
```

**Bước 2:** Thêm cột mới trong Google Sheets:
- Sheet "VTTH": Cột 15
- Sheet "Hoa Chat Chi Tiet": Cột 16
- Đánh dấu "x" cho các items thuộc gói platinum

**Bước 3:** Test:
```
Tính VTTH cho 100 khách gói bạch kim
```

---

### Q7: Tại sao chỉ 12 hóa chất khi có nhiều hơn 12 ô "x"?

**A:** Hệ thống áp dụng 2 bộ lọc:

1. **Cột 5 (Loại) = "Chạy mẫu"** (bắt buộc)
2. **Cột gói dịch vụ = "x"**

Các hóa chất loại "Dung dịch", "Wash", "QC/CALIB" có "x" nhưng bị loại do không phải "Chạy mẫu".

Chi tiết xem phần "Logic tính hóa chất" trong [BackOffice_Kho_Requirements_v2.md](BackOffice_Kho_Requirements_v2.md).

---

### Q8: "Bao gồm QC/CALIB: Có/Không" khác nhau thế nào?

**A:**

- **QC/CALIB tests luôn được tính** cho mỗi hóa chất
- Parameter chỉ quyết định có **thêm danh sách vật tư bổ sung** hay không:
  - ERBA PATH (2 vial)
  - ERBA NORM Level-2 (2 vial)
  - XL MULTICAL 4×3ml (2 vial)
  - HDL/LDL Cal (1 vial - nếu có HDL/LDL tests)

**Số lượng hóa chất không thay đổi**, chỉ có thêm supplements list.

---

### Q9: Có thể customize PO format không?

**A:** Có!

**Option 1:** Chỉnh template trực tiếp
- Sửa sheet "Phiếu mua hàng mẫu version 1" trong Google Sheets
- Agent sẽ copy format từ template

**Option 2:** Modify code
- File: `agents/backoffice_kho_agent/agent.py`
- Method: `_populate_purchase_order()` (dòng 864-885)
- Thay đổi column mapping, formulas, etc.

---

### Q10: Làm sao để update inventory?

**A:** Có 3 cách:

**Cách 1: Trực tiếp trên Google Sheets** (Khuyến khích)
1. Mở Google Sheets
2. Vào sheet "Inventory"
3. Sửa cột `quantity`
4. Google Sheets auto-save

**Cách 2: Import từ Excel**
1. Chuẩn bị file Excel với format đúng
2. Chạy `python setup_inventory_sheet.py`
3. Script sẽ import data

**Cách 3: Qua agent** (Future feature)
- Workflow `update_inventory` (chưa implement)

---

## 📞 Hỗ Trợ

### Khi cần help:

1. **Kiểm tra logs:**
```bash
# Agent logs
cat agents/backoffice_kho_agent/logs/*.log

# Claude Desktop logs
# Windows: %APPDATA%\Claude\logs\
# Mac: ~/Library/Logs/Claude/
```

2. **Chạy tests:**
```bash
python test_backoffice_kho_manual.py
pytest tests/unit/ -v
```

3. **Verify config:**
```bash
cat agents/backoffice_kho_agent/config.yaml
cat Config/service-account-key.json | grep "client_email"
```

4. **Google Sheets access:**
- Verify spreadsheet_id
- Verify service account email có trong "Share"
- Verify 7 sheets tồn tại với tên đúng

---

## 🎉 Kết Luận

Sau khi hoàn tất setup, bạn có thể:

✅ Tương tác với agent qua Claude Desktop bằng tiếng Việt hoặc tiếng Anh
✅ Tính VTTH và hóa chất tự động
✅ So sánh với tồn kho trên Google Sheets
✅ Tạo phiếu mua hàng tự động
✅ Quản lý tồn kho dễ dàng

**Workflow đơn giản nhất:**

```
User: "Tạo phiếu mua hàng cho 100 khách gói đồng"
         ↓
Claude Desktop → MCP Agent → Google Sheets
         ↓
✅ Phiếu mua hàng được tạo tự động với link
```

**Happy coding! 🚀**

---

*Hướng dẫn này được tạo cho BackOffice Kho Agent v2.0.0*
*Ngày cập nhật: 2025-11-21*
*Liên hệ support: [Thông tin support nếu có]*
