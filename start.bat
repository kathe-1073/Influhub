@echo off
REM ============================================================
REM start.bat - Windows 一鍵啟動腳本
REM ============================================================
echo =========================================
echo   InfluHub 網紅行銷平台 - 啟動中
echo =========================================
echo.

REM 切到專案目錄
cd /d "%~dp0"

REM 1. 編譯 C 引擎（如果還沒編譯）
if not exist "c_engine\matcher.exe" (
    echo [1/3] 編譯 C 匹配引擎...
    cd c_engine
    gcc matcher.c -o matcher.exe
    gcc analytics.c -o analytics.exe
    cd ..
) else (
    echo [1/3] C 引擎已存在，略過編譯
)

REM 2. 安裝 Python 套件
echo [2/3] 檢查 Python 套件...
pip install -q -r backend\requirements.txt

REM 3. 啟動 Flask
echo [3/3] 啟動伺服器...
echo.
echo 請在瀏覽器開啟：http://127.0.0.1:5000
echo （按 Ctrl+C 可關閉伺服器）
echo.
cd backend
python app.py
pause
