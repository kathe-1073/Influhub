# AI 協作開發紀錄 (Implementation 章節素材)

> 此檔案記錄每次與 AI 互動的問題、AI 給的方案、組員的調整、遇到的錯誤與解法。
> 期末報告 Implementation 章節可以直接從這份紀錄整理。

---

## 第一階段：系統架構設計

**問題：** 我們是零基礎，要做一個網紅行銷平台，包含 5 個模組（資料蒐集、AI 媒合、AI 文字生成、流程管理、成效分析），需要一點 C 語言。請問該怎麼設計？

**AI 建議：**
採用三層架構 — 前端 HTML/CSS/JS 負責介面、Python Flask 後端負責流程串接與 AI 呼叫、C 語言獨立執行檔負責核心匹配運算。Python 透過 `subprocess` 呼叫 C 編譯後的執行檔，C 程式從 stdout 印出 JSON 格式結果，Python 解析後回傳前端。

**我們的調整：** 接受架構，但決定把成效分析的計算也用 C 實作，讓 C 的份量更有代表性。

---

## 第二階段：C 匹配引擎設計

**問題：** 怎麼用 C 寫一個匹配演算法？我們學過 struct、字串處理、quicksort。

**AI 建議的匹配公式：**
```
Score = 0.4 × Category相似度
      + 0.3 × Engagement Rate
      + 0.2 × Follower Fit
      + 0.1 × Posts/Week 活躍度
```

**用到的 C 概念：**
- `struct Influencer` — 封裝網紅資料
- `fopen` / `fgets` — 讀 CSV 檔
- `strtok` — 切分逗號分隔欄位
- `strstr` / `strcmp` — 關鍵字比對
- `qsort` — 標準函式庫的 quicksort
- 自訂函式 `calculate_score()`、`json_escape()` — 模組化思維

**遇到的問題與解法：**
| 問題 | 解法 |
|------|------|
| Windows 編譯沒有 gcc | 安裝 MinGW 並把 C:\MinGW\bin 加到 PATH |
| CSV 中文亂碼 | 確保 CSV 檔以 UTF-8 編碼儲存 |
| JSON 雙引號破壞輸出 | 自寫 json_escape() 函式 |
| 不同位置呼叫找不到 CSV | 嘗試多個相對路徑（../data/, ./data/, data/） |

---

## 第三階段：AI 文字生成

**問題：** 怎麼讓 ChatGPT 自動寫合作邀約信？

**AI 建議：** 使用 OpenAI 官方 Python SDK，model 選 `gpt-4o-mini`（便宜且夠用），用 system prompt 設定角色「專業文案撰寫員」，user prompt 帶入品牌、產品、語氣等參數。為避免 demo 時網路斷線或 API 失敗，加上 **fallback 模板** 機制。

**關鍵程式片段：**
```python
completion = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "你是專業的網紅行銷文案撰寫員..."},
        {"role": "user",   "content": prompt}
    ],
    temperature=0.8,
)
```

---

## 第四階段：前端設計

**問題：** 想做出像 Notion / Linear 那種專業感介面，但我們不會用框架。

**AI 建議：**
- 純 HTML + 純 CSS + 原生 JavaScript（vanilla），不引入 React/Vue
- 用 CSS Grid 做響應式版面
- 自訂 CSS variables（`--primary`, `--bg` 等）統一風格
- 表格、卡片、Modal、Kanban 都自己刻

**最有 demo 效果的頁面：**
1. 找網紅頁面（卡片+匹配分數徽章）
2. 合作管理 Kanban（拖拉改變狀態）
3. 成效分析（Chart.js 圖表）

---

## 第五階段：整合測試

**情境一：搜尋 "beauty"**
- 輸入：category=beauty, min=5000, max=50000
- C 引擎回傳：小美的美妝日記（98 分）、女孩護膚日記（85 分）...
- 結果符合預期 ✓

**情境二：搜尋 "coffee"**
- 輸入：category=coffee, min=3000, max=30000
- 結果：手沖咖啡師、咖啡控Anna、咖啡店巡禮 排前三
- 符合直覺 ✓

**情境三：成效分析**
- 5 個合作活動，總成本 $19,000、總營收 $50,000
- ROI = 163.16% ✓

---

## 心得

| AI 工具 | 用途 | 評估 |
|---------|------|------|
| Claude / ChatGPT | 系統架構建議、程式碼撰寫、除錯 | ★★★★★ |
| Gemini | 第二意見、優化匹配演算法 | ★★★★ |
| GitHub Copilot | 即時 autocomplete | ★★★ |

**最大收穫：**
1. AI 大幅降低入門門檻 — 我們從不會寫 C 到能讀懂、改動 200 行 C 程式
2. AI 不會幫你做需求設計 — 必須自己想清楚要什麼，AI 才能幫上忙
3. 整合永遠是最難的部分 — 單一檔案 AI 寫得很好，但跨語言串接還是要人類除錯
