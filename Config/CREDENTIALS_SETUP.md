# Google Cloud Service Account Setup

## Overview
This agent requires Google Cloud Service Account credentials to access Google Sheets.

## Steps to Setup

### 1. Create Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Google Sheets API and Google Drive API

### 2. Create Service Account
1. Navigate to **IAM & Admin** > **Service Accounts**
2. Click **Create Service Account**
3. Fill in details:
   - Name: `backoffice-kho-agent`
   - Description: `Service account for BackOffice Kho Agent`
4. Click **Create and Continue**
5. Grant role: **Editor** (or custom role with Sheets access)
6. Click **Done**

### 3. Generate Credentials Key
1. Click on the created service account
2. Go to **Keys** tab
3. Click **Add Key** > **Create New Key**
4. Select **JSON** format
5. Click **Create** - the JSON file will download

### 4. Install Credentials
1. Rename the downloaded file to `service-account-key.json`
2. Copy it to `Config/` directory:
   ```bash
   cp ~/Downloads/your-project-*.json Config/service-account-key.json
   ```

### 5. Share Google Sheets with Service Account
1. Open your Google Sheet for inventory
2. Click **Share**
3. Add the service account email (found in the JSON file):
   - Email format: `backoffice-kho-agent@your-project.iam.gserviceaccount.com`
4. Grant **Editor** access
5. Click **Send**

## Security Notes
- ⚠️ **NEVER commit `service-account-key.json` to Git**
- The file is already in `.gitignore`
- Keep credentials secure and private
- Rotate credentials regularly
- Use environment-specific credentials for production

## Troubleshooting

### Permission Denied Error
- Ensure service account email is added to Google Sheet with Editor access
- Check that APIs are enabled in Google Cloud Console

### File Not Found Error
- Verify `service-account-key.json` exists in `Config/` directory
- Check file name is exact (case-sensitive)

### Authentication Failed
- Verify JSON file is valid and not corrupted
- Regenerate credentials if needed
