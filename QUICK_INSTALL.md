# ⚡ Quick Install Guide - BackOffice Kho Agent

**Cài đặt trong 5 phút!** 🚀

---

## 📦 Tải về

**Option 1: Clone từ Git**
```bash
git clone <repository-url>
cd company-agents
```

**Option 2: Download ZIP**
1. Download file ZIP từ repository
2. Giải nén vào thư mục bất kỳ
3. Mở terminal trong thư mục đó

---

## 🚀 Cài Đặt Tự Động

### Windows

```bash
# Bước 1: Chạy installer
setup.bat

# Bước 2: Đặt service account key vào Config/
# (copy file service-account-key.json vào thư mục Config/)

# Bước 3: Config Claude Desktop
setup_claude_desktop.bat

# Bước 4: Restart Claude Desktop và sử dụng!
```

### Mac / Linux

```bash
# Bước 1: Chạy installer
chmod +x setup.sh
./setup.sh

# Bước 2: Đặt service account key vào Config/
# (copy file service-account-key.json vào thư mục Config/)

# Bước 3: Config Claude Desktop
chmod +x setup_claude_desktop.sh
./setup_claude_desktop.sh

# Bước 4: Restart Claude Desktop và sử dụng!
```

---

## 📋 Chi Tiết Từng Bước

### BƯỚC 1: Chạy Installer Tự Động

**Installer sẽ tự động:**
- ✅ Kiểm tra Python version (cần >= 3.10)
- ✅ Tạo virtual environment
- ✅ Cài đặt tất cả dependencies
- ✅ Verify installation

**Windows:**
```bash
setup.bat
```

**Mac/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

**Thời gian:** ~2-3 phút

---

### BƯỚC 2: Setup Service Account Key

#### 2.1. Tạo Google Cloud Service Account

**📖 Chi tiết:** Xem [Config/CREDENTIALS_SETUP.md](Config/CREDENTIALS_SETUP.md)

**Nhanh nhất:** Dùng link nhanh
1. Truy cập: https://console.cloud.google.com/iam-admin/serviceaccounts
2. Click **"Create Service Account"**
3. Name: `backoffice-kho-agent`
4. Role: **Editor**
5. Click **"Done"**
6. Click vào service account → **Keys** tab
7. **Add Key** → **Create new key** → **JSON**
8. Download file JSON

**Template:** Xem file mẫu tại [Config/service-account-key.json.template](Config/service-account-key.json.template)

#### 2.2. Đặt file vào đúng vị trí

**Windows:**
```bash
# Copy file JSON vào Config/
copy C:\Users\<Username>\Downloads\xxx.json Config\service-account-key.json
```

**Mac/Linux:**
```bash
# Copy file JSON vào Config/
cp ~/Downloads/xxx.json Config/service-account-key.json
```

#### 2.3. Share Google Sheets

1. Mở file JSON và copy **"client_email"**
```bash
# Windows
findstr "client_email" Config\service-account-key.json

# Mac/Linux
grep "client_email" Config/service-account-key.json
```

2. Mở Google Sheets của bạn
3. Click **Share**
4. Paste service account email
5. Chọn **Editor**
6. Bỏ tick "Notify people"
7. Click **Share**

---

### BƯỚC 3: Config Claude Desktop Tự Động

**Script sẽ tự động:**
- ✅ Detect Python path
- ✅ Detect MCP server path
- ✅ Tạo hoặc update Claude Desktop config
- ✅ Backup config cũ (nếu có)

**Windows:**
```bash
setup_claude_desktop.bat
```

**Mac/Linux:**
```bash
chmod +x setup_claude_desktop.sh
./setup_claude_desktop.sh
```

**Config file location:**
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **Mac:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Linux:** `~/.config/Claude/claude_desktop_config.json`

---

### BƯỚC 4: Restart Claude Desktop

**Windows:**
1. Right-click Claude Desktop icon (system tray)
2. Click **"Quit"**
3. Re-open Claude Desktop

**Mac:**
1. Press **Cmd+Q**
2. Re-open Claude Desktop

**Linux:**
1. Close Claude Desktop
2. Re-open from application launcher

---

## ✅ Kiểm Tra Cài Đặt

### Test 1: Agent initialized

Trong Claude Desktop, gõ:
```
Tính VTTH cho 100 khách gói đồng
```

**Kết quả mong đợi:**
```
✅ Đã tính VTTH cho 100 khách hàng - Bronze Package (Gói đồng)
Tổng số items: 28
...
```

### Test 2: Tạo phiếu mua hàng

```
Tạo phiếu mua hàng cho 100 khách gói đồng
```

**Kết quả mong đợi:**
```
✅ Purchase Order Created Successfully
Purchase Order ID: Phiếu_20251121_HHMMSS
...
🔗 View Purchase Order: https://docs.google.com/spreadsheets/d/...
```

---

## 🔧 Configuration (Tùy Chọn)

### Update Spreadsheet ID

**File:** `agents/backoffice_kho_agent/config.yaml`

```yaml
google_sheets:
  spreadsheet_id: "YOUR_SPREADSHEET_ID_HERE"  # ← Change this
```

**Lấy Spreadsheet ID:**
- Mở Google Sheets
- Copy ID từ URL: `https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit`

### Update Service Account Path (Nếu cần)

**File:** `agents/backoffice_kho_agent/config.yaml`

```yaml
google_sheets:
  service_account_key: "ABSOLUTE_PATH_TO_KEY.json"  # ← Đường dẫn tuyệt đối
```

**Windows example:**
```yaml
service_account_key: "D:\\Projects\\company-agents\\Config\\service-account-key.json"
```

**Mac/Linux example:**
```yaml
service_account_key: "/home/user/projects/company-agents/Config/service-account-key.json"
```

---

## 🐛 Troubleshooting

### ❌ "Python not found"

**Giải pháp:**
1. Cài Python 3.10+ từ https://python.org
2. Thêm Python vào PATH
3. Restart terminal
4. Chạy lại setup

---

### ❌ "Permission denied" khi chạy .sh

**Giải pháp:**
```bash
chmod +x setup.sh setup_claude_desktop.sh
./setup.sh
```

---

### ❌ "Service account email not found"

**Giải pháp:**
```bash
# Kiểm tra file tồn tại
ls Config/service-account-key.json

# Xem email trong file
cat Config/service-account-key.json | grep "client_email"
```

---

### ❌ "WorksheetNotFound: Inventory"

**Giải pháp:**
```bash
# Chạy script setup inventory
python setup_inventory_sheet.py

# Hoặc tạo thủ công trong Google Sheets
# Tạo sheet mới tên "Inventory"
# Thêm headers: product_name, quantity, unit, last_updated, notes
```

---

### ❌ Claude Desktop không nhận diện agent

**Giải pháp:**

**1. Kiểm tra config:**
```bash
# Windows
type %APPDATA%\Claude\claude_desktop_config.json

# Mac/Linux
cat ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**2. Validate JSON:**
```bash
# Windows
python -m json.tool %APPDATA%\Claude\claude_desktop_config.json

# Mac/Linux
python -m json.tool ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**3. Check logs:**
```bash
# Windows
dir %APPDATA%\Claude\logs\

# Mac
ls ~/Library/Logs/Claude/
```

**4. Restart lại:**
- Quit hoàn toàn Claude Desktop (Cmd+Q hoặc right-click Quit)
- Đợi 5 giây
- Mở lại

---

## 📊 Cấu Trúc Google Sheets

**Cần 7 sheets:**

1. **VTTH** - Medical supplies master data
2. **Hoa Chat Chi Tiet** - Chemical details (PRIMARY filtering)
3. **Hoa Chat** - Chemical QC/CALIB lookup (SECONDARY)
4. **Inventory** - Current stock (auto-loaded by agent)
5. **Phiếu Mua Hàng** - PO metadata
6. **Chi Tiết Phiếu Mua Hàng** - PO line items
7. **Phiếu mua hàng mẫu version 1** - PO template

**Sheet "Inventory" format:**

| product_name | quantity | unit | last_updated | notes |
|--------------|----------|------|--------------|-------|
| Lọ đựng nước tiểu | 217 | 101 lọ / túi | 2025-11-18 | |
| Băng cá nhân | 623 | 103 cái / bịch | 2025-11-18 | |

---

## 💡 Tips

### Sử dụng với Claude Desktop

**Tiếng Việt:**
```
Tạo phiếu mua hàng cho 100 khách gói đồng
Tính hóa chất cho 300 khách gói vàng
List 10 phiếu mua hàng gần nhất
```

**Tiếng Anh:**
```
Create purchase order for 100 customers, bronze package
Calculate chemicals for 300 customers, gold package
List 10 recent purchase orders
```

### Service Packages

| Code | Vietnamese | English |
|------|-----------|---------|
| `basic` | Gói đồng | Bronze Package |
| `gold` | Gói vàng | Gold Package |
| `silver` | Gói bạc | Silver Package |

---

## 📚 Tài Liệu Đầy Đủ

Xem [SETUP_GUIDE.md](SETUP_GUIDE.md) cho:
- Hướng dẫn chi tiết từng bước
- Google Cloud setup đầy đủ
- Troubleshooting 10+ lỗi
- FAQ 10 câu hỏi
- Configuration options

---

## ⏱️ Tổng Thời Gian Cài Đặt

- **Bước 1 (Installer):** ~2-3 phút
- **Bước 2 (Service Account):** ~5-10 phút (lần đầu)
- **Bước 3 (Claude Desktop Config):** ~1 phút
- **Bước 4 (Restart):** ~30 giây

**Tổng:** ~10-15 phút (lần đầu tiên)

**Lần sau:** Chỉ cần copy Config/ và chạy setup lại (~3 phút)

---

## 🎉 Hoàn Tất!

Bây giờ bạn có thể:

✅ Tương tác với agent qua Claude Desktop
✅ Tính VTTH tự động
✅ Tính hóa chất với QC/CALIB
✅ So sánh tồn kho
✅ Tạo phiếu mua hàng tự động

**Chỉ cần nói với Claude Desktop:**

> "Tạo phiếu mua hàng cho 100 khách gói đồng"

**Và agent sẽ làm tất cả! 🚀**

---

*Quick Install Guide v2.0.0*
*Cập nhật: 2025-11-21*
