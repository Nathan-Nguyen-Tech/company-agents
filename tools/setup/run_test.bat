@echo off
REM Set UTF-8 encoding for Python
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

REM Run the test
venv\Scripts\python.exe test_simple.py

pause
