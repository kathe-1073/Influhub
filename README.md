# 網紅行銷平台 (Influencer Marketing Platform)

清華大學專題作品 — 蔡竺臻、林珈卉、陳意琁

## 系統架構

```
[瀏覽器 HTML/CSS/JS]
        ↓
[Flask 後端 Python]  ←→  [OpenAI / Gemini API]
        ↓ subprocess
[C 匹配引擎 matcher.exe]
        ↓
[influencers.csv 資料庫]
```

## 資料夾結構

```
platform app/
├── README.md                ← 你正在看的這個
├── data/
│   └── influencers.csv      ← 30+ 筆網紅資料
├── c_engine/
│   ├── matcher.c            ← ★ C 核心匹配引擎
│   ├── analytics.c          ← ROI 計算引擎
│   └── (編譯後產生 matcher.exe)
├── backend/
│   ├── app.py               ← Flask 主程式
│   ├── ai_writer.py         ← AI 邀約信生成
│   └── requirements.txt     ← Python 套件清單
└── frontend/
    ├── index.html           ← 登入頁
    ├── dashboard.html       ← 商家首頁
    ├── search.html          ← 找網紅 (核心頁)
    ├── kanban.html          ← 合作管理看板
    ├── analytics.html       ← 成效分析
    ├── influencer.html      ← 網紅端
    ├── style.css
    └── script.js
```

## 執行步驟（給零基礎的你）

### 第一步：安裝必要工具

1. **Python 3.10+** — 從 https://www.python.org/downloads/ 下載安裝（記得勾選「Add Python to PATH」）
2. **C 編譯器** — Windows 推薦下載 MinGW (https://www.mingw-w64.org/)，安裝後在系統環境變數 PATH 加入 `C:\MinGW\bin`
3. **VS Code**（編輯器）— 從 https://code.visualstudio.com/ 下載

### 第二步：編譯 C 匹配引擎

打開命令提示字元（cmd），cd 到專案資料夾：

```bash
cd "C:\Users\rinat\OneDrive\文件\Claude\Projects\platform app\c_engine"
gcc matcher.c -o matcher.exe
gcc analytics.c -o analytics.exe
```

### 第三步：安裝 Python 套件

```bash
cd "C:\Users\rinat\OneDrive\文件\Claude\Projects\platform app\backend"
pip install -r requirements.txt
```

### 第四步：(可選) 設定 OpenAI API Key

若想啟用 AI 邀約信生成，建立 `backend/.env`：
```
OPENAI_API_KEY=sk-你的key
```
省略也沒關係，系統會自動使用內建模板。

### 平台通知機制

本平台採用**站內訊息（in-platform notifications）**，所有事件（新商機、新應徵、狀態變更）會：
- 自動寫入資料庫的 `notifications` 表
- 對應用戶下次登入時，從側邊欄旁的鈴鐺 🔔 看到通知（含未讀紅點）
- 點通知會跳轉到相關頁面

無需額外設定 LINE / Email API。

### 第五步：啟動伺服器

```bash
cd "C:\Users\rinat\OneDrive\文件\Claude\Projects\platform app\backend"
python app.py
```

看到 `Running on http://127.0.0.1:5000` 就成功了。

### 第六步：打開瀏覽器

瀏覽器網址列輸入：`http://127.0.0.1:5000`

## 與 AI 合作的開發紀錄建議

每個檔案修改時建議記錄：
- 你問了 AI 什麼問題
- AI 給的回答
- 你做了什麼調整
- 遇到什麼錯誤、怎麼解決

這份記錄就是你期末報告 Implementation 章節的核心內容。

## 五個核心模組對應檔案

| 模組 | 檔案 | 程式語言 |
|------|------|----------|
| 1. 資料蒐集 | `data/influencers.csv` | CSV |
| 2. AI 媒合 | `c_engine/matcher.c` ★ | **C** |
| 3. AI 文字生成 | `backend/ai_writer.py` | Python |
| 4. 流程管理 | `backend/app.py` + `frontend/kanban.html` | Python + JS |
| 5. 成效分析 | `c_engine/analytics.c` + `frontend/analytics.html` | C + JS |
