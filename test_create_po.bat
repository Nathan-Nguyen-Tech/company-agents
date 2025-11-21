@echo off
chcp 65001 >nul
echo ================================================================================
echo DEMO: Tạo Phiếu Mua Hàng VTTH
echo ================================================================================
echo.

echo [Ví dụ 1] Tạo phiếu cho 100 khách gói Đồng (Bronze)
echo Lệnh: python create_purchase_order.py -c 100 -p basic -i tonkho_clean.xlsx
echo.
pause

echo.
echo Đang chạy...
echo.
venv\Scripts\python.exe create_purchase_order.py -c 100 -p basic -i tonkho_clean.xlsx

echo.
echo ================================================================================
echo.
echo Các lệnh khác bạn có thể thử:
echo.
echo [Gói Vàng - 300 khách]
echo venv\Scripts\python.exe create_purchase_order.py -c 300 -p gold -i tonkho_clean.xlsx
echo.
echo [Gói Bạc - 200 khách]
echo venv\Scripts\python.exe create_purchase_order.py -c 200 -p silver -i tonkho_clean.xlsx
echo.
echo [Với người yêu cầu tùy chỉnh]
echo venv\Scripts\python.exe create_purchase_order.py -c 150 -p basic -i tonkho_clean.xlsx -r "Nguyễn Văn A" -d "Phòng Kho"
echo.
pause
