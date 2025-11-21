# ✅ Test Checklist - Claude Desktop

**Purpose:** Verify that Claude Desktop can create purchase orders without file paths
**Date:** 2025-11-18
**Status:** Ready to test

---

## 🚀 Pre-Test Setup

### 1. Verify Google Sheets
- [x] Sheet "Inventory" exists
- [x] 69 products imported
- [x] Data validated
- [x] Link: https://docs.google.com/spreadsheets/d/1y18Hm-QYHzt5PrdiisPKxmWQidVNEBaG2NthP5Fc800

### 2. Verify MCP Server
- [x] Code updated (inventory_file_path optional)
- [x] Documentation updated
- [x] Examples added
- [x] Tests passed

### 3. Restart Claude Desktop
- [ ] **TODO: Close Claude Desktop completely**
- [ ] **TODO: Restart Claude Desktop**
- [ ] **TODO: Wait for MCP servers to load**

---

## 🧪 Test Cases

### Test 1: Simple Purchase Order (Vietnamese)

**Input:**
```
Tạo phiếu mua hàng cho 10 khách gói đồng
```

**Expected Behavior:**
1. ✅ Claude calculates VTTH for 10 customers, basic package
2. ✅ Claude loads inventory from Google Sheets automatically
3. ✅ Claude compares requirements with inventory
4. ✅ Claude identifies items needing purchase
5. ✅ Claude generates purchase order
6. ✅ Claude provides PO ID and link

**Expected Output:**
```
✅ Calculating VTTH for 10 customers, bronze package...
✅ Loading inventory from Google Sheets 'Inventory'...
✅ Comparing requirements with inventory...
✅ Found X items needing purchase
✅ Generating purchase order...
✅ Done! PO ID: Phiếu_20251118_XXXXXX

View PO: https://docs.google.com/spreadsheets/d/...
```

**Verification:**
- [ ] No file path requested
- [ ] No errors
- [ ] PO created in Google Sheets
- [ ] PO ID provided
- [ ] Link works

---

### Test 2: Simple Purchase Order (English)

**Input:**
```
Create purchase order for 100 customers, bronze package
```

**Expected Behavior:**
Same as Test 1, but for 100 customers

**Verification:**
- [ ] Claude understands English
- [ ] No file path requested
- [ ] PO created successfully

---

### Test 3: Different Package (Gold)

**Input:**
```
Tạo phiếu mua hàng cho 300 khách gói vàng
```

**Expected Behavior:**
- Calculates VTTH for gold package
- More items than bronze package
- PO created successfully

**Verification:**
- [ ] Gold package recognized
- [ ] Different items calculated
- [ ] PO created

---

### Test 4: Different Package (Silver)

**Input:**
```
Tạo PO cho 200 khách gói bạc
```

**Expected Behavior:**
- Calculates VTTH for silver package
- PO created successfully

**Verification:**
- [ ] Silver package recognized
- [ ] PO created

---

### Test 5: Step-by-Step Workflow

**Step 1:**
```
Calculate VTTH for 50 customers, bronze package
```

**Expected:** Shows list of 28 items with quantities

**Step 2:**
```
Compare with inventory
```

**Expected:**
- Loads from Google Sheets automatically
- Shows items needing purchase
- Shows items with sufficient stock

**Step 3:**
```
Generate purchase order
```

**Expected:**
- Creates PO for items needing purchase
- Provides PO ID and link

**Verification:**
- [ ] Step-by-step workflow works
- [ ] Each step successful
- [ ] No file path requested at any step

---

### Test 6: Mixed Language

**Input:**
```
Tạo PO for 50 customers, basic package
```

**Expected Behavior:**
- Claude understands mixed Vietnamese/English
- PO created successfully

**Verification:**
- [ ] Mixed language works
- [ ] No confusion

---

### Test 7: Inventory Check Only

**Input:**
```
What items do we need to buy for 100 customers, bronze package?
```

**Expected Behavior:**
- Calculates VTTH
- Compares with inventory
- Lists items needing purchase
- Does NOT create PO (user only asked for info)

**Verification:**
- [ ] Info provided
- [ ] No PO created
- [ ] Can create PO if user requests

---

## 🔍 Error Cases

### Error Test 1: Invalid Package

**Input:**
```
Tạo phiếu mua hàng cho 100 khách gói đồng đỏ
```

**Expected:**
```
❌ Invalid service package. Valid options: gold, basic, silver
```

**Verification:**
- [ ] Clear error message
- [ ] Suggests valid options

---

### Error Test 2: Missing Information

**Input:**
```
Tạo phiếu mua hàng
```

**Expected:**
```
Please provide: number of customers and package type
```

**Verification:**
- [ ] Claude asks for missing info
- [ ] Helps user provide correct format

---

## 📊 Performance Tests

### Test 1: Response Time

**Measure time for:**
```
"Tạo phiếu mua hàng cho 100 khách gói đồng"
```

**Expected:** 6-10 seconds total

**Actual:** _______ seconds

**Verification:**
- [ ] < 15 seconds (acceptable)
- [ ] < 10 seconds (good)
- [ ] < 7 seconds (excellent)

---

### Test 2: Large Order

**Input:**
```
Tạo phiếu mua hàng cho 1000 khách gói vàng
```

**Expected Behavior:**
- Still works
- May take slightly longer
- All items calculated correctly

**Verification:**
- [ ] Handles large numbers
- [ ] No errors
- [ ] Reasonable performance

---

## ✅ Success Criteria

Test is successful when:

- [ ] **Basic Test:** Can create PO with simple Vietnamese request
- [ ] **English Test:** Can create PO with English request
- [ ] **No File Path:** Never asks for file path
- [ ] **Google Sheets:** Uses Google Sheets inventory automatically
- [ ] **All Packages:** Works with bronze, gold, silver
- [ ] **Step-by-Step:** Can do workflow step by step
- [ ] **Error Handling:** Provides clear errors for invalid inputs
- [ ] **Performance:** Completes in < 15 seconds
- [ ] **PO Verification:** PO actually created in Google Sheets
- [ ] **Link Works:** PO link opens correct sheet

---

## 🐛 Issue Tracking

If any test fails, document here:

### Issue 1:
**Test:** _______________
**Input:** _______________
**Expected:** _______________
**Actual:** _______________
**Error Message:** _______________
**Severity:** Critical / High / Medium / Low

### Issue 2:
(Add more as needed)

---

## 📝 Test Results Summary

**Date Tested:** _______________
**Tester:** _______________
**Claude Desktop Version:** _______________

**Results:**
- Tests Passed: _____ / _____
- Tests Failed: _____ / _____
- Tests Skipped: _____ / _____

**Overall Status:** ⬜ Pass / ⬜ Fail / ⬜ Partial

**Notes:**
_______________________________________________
_______________________________________________
_______________________________________________

---

## 🎯 Next Steps After Testing

### If All Tests Pass ✅:
1. Update status to "Production Ready"
2. Notify users of new capability
3. Update main documentation
4. Monitor usage patterns
5. Gather user feedback

### If Tests Fail ❌:
1. Document issues clearly
2. Prioritize by severity
3. Fix critical issues first
4. Re-test after fixes
5. Update documentation if needed

---

## 💡 Tips for Testing

1. **Clear conversation:** Start fresh conversation for each major test
2. **Copy exact phrases:** Use test inputs exactly as written
3. **Wait for completion:** Let Claude finish before next request
4. **Verify in Sheets:** Actually open Google Sheets to verify PO
5. **Take screenshots:** Capture evidence of success/failure
6. **Note timing:** Use stopwatch for performance tests
7. **Test edge cases:** Try unusual inputs
8. **Test natural language:** Try variations of requests

---

## 📞 Support

**If you encounter issues:**

1. Check MCP server logs:
   - Location: `C:\Users\nguye\AppData\Roaming\Claude\logs\`
   - Look for: Errors, warnings, inventory loading messages

2. Check Google Sheets:
   - Verify "Inventory" sheet exists
   - Verify data is present
   - Verify permissions

3. Restart Claude Desktop:
   - Close completely
   - Wait 10 seconds
   - Restart

4. Review documentation:
   - `CLAUDE_DESKTOP_QUICK_GUIDE.md`
   - `MCP_SERVER_UPDATE_SUMMARY.md`

---

*Test Checklist Version: 1.0*
*Created: 2025-11-18*
*Ready for: Claude Desktop Testing*
