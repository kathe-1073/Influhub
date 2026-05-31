# 把 InfluHub 公開到網路上（給零基礎的你）

只要跟著做，**15 分鐘**之內就能拿到一個 `https://influhub-xxxx.onrender.com` 的網址。

---

## 重點觀念（先看一下）

你的網站在電腦上跑時，網址是 `http://127.0.0.1:5000`，這是**只有你看得到的本機網址**。
要讓別人看到，必須把程式放到「24 小時開機的雲端電腦」上跑，雲端電腦會給你一個**公開網址**。

我們選擇 **Render.com**：
- **免費**（不用刷卡）
- 連 GitHub 就會自動部署
- 支援 Python + C 編譯
- ⚠️ 缺點：**15 分鐘沒人用會自動睡眠**，下次打開要等 30 秒喚醒

---

## 第一步：註冊兩個帳號（5 分鐘）

1. **GitHub** — 程式碼放這裡：<https://github.com/join>
2. **Render** — 雲端主機：<https://render.com>（建議「Sign in with GitHub」，後面比較方便）

---

## 第二步：安裝 GitHub Desktop（最簡單）

不需要學 git 指令！下載這個圖形介面工具：

<https://desktop.github.com>

裝好後用 GitHub 帳號登入。

---

## 第三步：把專案上傳到 GitHub

1. 打開 GitHub Desktop
2. 左上角 **File → Add Local Repository**
3. 選你的 `platform app` 資料夾
4. 它會說「這不是 git 資料夾，要建立一個嗎？」→ 點 **Create a repository**
5. Name 填 `influhub`，Description 填 `AI Influencer Marketing Platform`
6. 點 **Create Repository**
7. 中央會看到一堆變更檔案列表 → 左下方 Summary 填 `Initial commit` → 點 **Commit to main**
8. 上方點 **Publish repository**
9. ⚠️ **記得把「Keep this code private」的勾勾拿掉**（Render 免費版要 public）
10. 點 **Publish Repository**

到 <https://github.com/你的帳號> 應該能看到 `influhub` repo 出現了。

---

## 第四步：到 Render 連結 GitHub

1. 到 <https://dashboard.render.com>
2. 右上角 **New +** → **Blueprint**
3. 第一次會要你授權 GitHub → 點 **Connect GitHub** → 授權
4. 選擇 `influhub` repo → 點 **Connect**
5. Render 會自動讀到我幫你寫好的 `render.yaml`，顯示要建立一個叫 `influhub` 的 Web Service
6. 點 **Apply** （不需要付費，會走免費方案）

---

## 第五步：等 5 分鐘（這時 Render 在自動編譯）

點進剛建立的 `influhub` 服務，會看到 **Logs** 在跑：

```
==> Cloning from GitHub...
==> Running build command './build.sh'...
===> 安裝 Python 套件
===> 編譯 C 引擎 (Linux)
===> 編譯完成
==> Starting service with 'cd backend && gunicorn ...'
==> Your service is live 🎉
```

看到 `Your service is live` 就成功了！

頁面右上角會顯示你的網址，例如：

```
https://influhub-a1b2.onrender.com
```

點下去就能看到登入畫面。把這個網址貼給朋友就行了。

---

## 第六步（選用）：填 OpenAI API Key

如果你有 OpenAI Key，要讓雲端版本也能用 AI 生成邀約信：

1. Render 服務頁面 → 左側選單 **Environment**
2. 點 **Add Environment Variable**
3. Key 填 `OPENAI_API_KEY`，Value 填 `sk-...`
4. 點 **Save Changes**，服務會自動重啟

沒填也沒關係，會用內建模板。

---

## 之後修改怎麼辦？

每次改完程式，只要：

1. 打開 GitHub Desktop
2. 左下角 Summary 填這次的修改說明（例如「修正分數計算」）
3. 點 **Commit to main**
4. 上方點 **Push origin**

Render 會自動偵測到變更，**5 分鐘內自動重新部署**，網址不變。

---

## 常見問題

**Q：免費版會睡眠是什麼意思？**
A：15 分鐘沒人造訪，服務會自動關機省資源。下次有人打開網址時，要等 30~50 秒喚醒，喚醒後就正常。給朋友看時提醒一下「第一下會比較慢」。

**Q：資料會不會不見？**
A：免費版的 SQLite 會在每次重新部署時清空（只保留示範資料）。如果要永久保存，要升級付費方案或外接 PostgreSQL。對學校 demo 來說目前夠用。

**Q：可以用自己的網址嗎？**
A：可以，付費 7 美元/月可以綁自己的 domain。免費就用 `xxx.onrender.com`。

**Q：履歷可以放這個連結嗎？**
A：可以！但要在履歷註明「免費雲端，首次開啟需 30 秒」。或者準備一個影片備份，避免面試官打開時剛好在睡眠。

---

## 替代方案（如果 Render 出問題）

| 平台 | 免費額度 | 難度 | 備註 |
|------|----------|------|------|
| **Render** ⭐ | 750 hr/月 | 簡單 | 本文選擇 |
| **Railway** | $5 試用 | 中等 | 試用完就要付費 |
| **PythonAnywhere** | 永久免費 | 較複雜 | C 編譯麻煩，但不會睡眠 |
| **Fly.io** | 3 台 VM | 較難 | 要學 CLI 指令 |
