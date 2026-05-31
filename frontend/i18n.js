// ============================================================
// i18n.js - 全站雙語系統（繁中 / English）
// 使用方式：在 HTML 元素加 data-i18n="key"，會被自動翻譯
// ============================================================

const TRANSLATIONS = {
  zh: {
    // 通用
    "app.name":            "InfluHub",
    "app.tagline":         "AI 驅動的台灣品牌 × 創作者合作平台",
    "common.search":       "搜尋",
    "common.cancel":       "取消",
    "common.confirm":      "確認",
    "common.save":         "儲存",
    "common.delete":       "刪除",
    "common.edit":         "編輯",
    "common.close":        "關閉",
    "common.submit":       "送出",
    "common.loading":      "載入中...",
    "common.empty":        "目前沒有資料",
    "common.darkmode":     "深色模式",
    "common.lightmode":    "亮色模式",
    "common.logout":       "登出",
    "common.welcome":      "歡迎回來",

    // Sidebar
    "nav.dashboard":       "總覽",
    "nav.search":          "找創作者",
    "nav.opportunities":   "發布商機",
    "nav.favorites":       "收藏的創作者",
    "nav.kanban":          "合作管理",
    "nav.analytics":       "成效分析",
    "nav.inbox":           "收件匣",
    "nav.marketplace":     "商機市集",
    "nav.myapps":          "我的應徵",
    "nav.profile":         "個人檔案",
    "nav.notifications":   "通知",
    "nav.settings":        "設定",

    // 登入頁
    "login.role":          "選擇您的身份",
    "login.brand":         "我是商家",
    "login.influencer":    "我是創作者",
    "login.name":          "名稱",
    "login.namePlaceholder": "例：清大咖啡廳",
    "login.enter":         "進入平台",
    "login.demo":          "清華大學專題作品",

    // Dashboard
    "dash.welcome":        "歡迎回來",
    "dash.subtitle":       "這是您的合作概況",
    "dash.startBtn":       "+ 開始尋找網紅",
    "dash.kpi.active":     "進行中合作",
    "dash.kpi.invited":    "已邀約總數",
    "dash.kpi.done":       "已完成合作",
    "dash.kpi.creators":   "合作創作者數",
    "dash.recent":         "最近的合作",
    "dash.empty":          "還沒有合作紀錄",
    "dash.startLink":      "立即開始尋找創作者 →",

    // 商機
    "opp.publish":         "發布商機",
    "opp.publishSub":      "發布合作活動，讓符合條件的創作者主動應徵",
    "opp.newBtn":          "+ 發布新商機",
    "opp.title":           "活動標題",
    "opp.titleEn":         "英文標題 (選填)",
    "opp.desc":            "活動說明",
    "opp.category":        "類別關鍵字",
    "opp.tags":            "創作者標籤需求",
    "opp.platforms":       "平台需求",
    "opp.region":          "地區",
    "opp.budgetRange":     "預算區間 (NTD)",
    "opp.budgetMin":       "最低",
    "opp.budgetMax":       "最高",
    "opp.minFollowers":    "最低粉絲數",
    "opp.provideSample":   "可寄送樣品",
    "opp.offerCommission": "提供分潤",
    "opp.deadline":        "截止日期",
    "opp.publishBtn":      "發布商機",
    "opp.applicantCount":  "位應徵者",
    "opp.viewApps":        "查看應徵",
    "opp.close":           "關閉",
    "opp.reopen":          "重開",
    "opp.statusOpen":      "🟢 開放中",
    "opp.statusClosed":    "已關閉",

    // 市集 (Marketplace)
    "market.title":        "商機市集",
    "market.subtitle":     "瀏覽商家發布的合作活動，找到合適的就主動應徵",
    "market.filterCat":    "類別關鍵字",
    "market.filterBudget": "最低報酬",
    "market.filterApply":  "套用篩選",
    "market.apply":        "應徵",
    "market.alreadyApplied": "已有 ${n} 位應徵",

    // 應徵
    "apply.title":         "應徵這則商機",
    "apply.yourName":      "您的名稱",
    "apply.pitch":         "給商家的訊息（自我介紹、合作意願）",
    "apply.pitchPh":       "嗨～我是一位專注於日常彩妝分享的創作者...",
    "apply.rate":          "期望報酬 (NTD)",
    "apply.deliveryDays":  "預計交付天數",
    "apply.platform":      "預計合作平台",
    "apply.submit":        "送出應徵 →",

    // 我的應徵
    "myapps.title":        "我的應徵",
    "myapps.subtitle":     "追蹤所有送出的應徵申請與審核狀態",
    "myapps.total":        "總應徵數",
    "myapps.pending":      "審核中",
    "myapps.accepted":     "已錄取",
    "myapps.rejected":     "已婉拒",
    "myapps.empty":        "還沒有送出任何應徵",
    "myapps.goMarket":     "去商機市集逛逛 →",
    "myapps.withdraw":     "撤回",

    // 應徵狀態
    "status.pending":         "⏳ 待審核",
    "status.reviewing":       "🔍 審核中",
    "status.need_docs":       "📋 需補件",
    "status.accepted":        "✅ 已錄取",
    "status.rejected":        "❌ 已婉拒",
    "status.payment_pending": "💰 付款中",
    "status.paid":            "💵 已付款",
    "status.completed":       "🏁 已完成",

    // 找網紅
    "search.title":        "找創作者",
    "search.subtitle":     "由 C 引擎運算 · 加入在地化、平台、樣品分潤等 6 項權重",
    "search.cat":          "產品類別 / 關鍵字",
    "search.minF":         "最低粉絲數",
    "search.maxF":         "最高粉絲數",
    "search.topN":         "推薦人數",
    "search.platform":     "平台偏好",
    "search.platformAny":  "不限平台",
    "search.needSamples":  "限「可寄樣品」",
    "search.needComm":     "限「接受分潤」",
    "search.run":          "開始搜尋",
    "search.found":        "找到 {n} 位匹配的創作者",
    "search.cost":         "C 引擎耗時 {ms}ms",
    "search.sendInvite":   "✉️ 發送 AI 邀約",
    "card.followers":      "粉絲",
    "card.engagement":     "互動率",
    "card.category":       "類別",
    "card.weeklyPosts":    "每週貼文",
  },

  en: {
    "app.name":            "InfluHub",
    "app.tagline":         "AI-Powered Taiwan Brand × Creator Platform",
    "common.search":       "Search",
    "common.cancel":       "Cancel",
    "common.confirm":      "Confirm",
    "common.save":         "Save",
    "common.delete":       "Delete",
    "common.edit":         "Edit",
    "common.close":        "Close",
    "common.submit":       "Submit",
    "common.loading":      "Loading...",
    "common.empty":        "No data",
    "common.darkmode":     "Dark mode",
    "common.lightmode":    "Light mode",
    "common.logout":       "Logout",
    "common.welcome":      "Welcome back",

    "nav.dashboard":       "Overview",
    "nav.search":          "Find Creators",
    "nav.opportunities":   "Post Campaign",
    "nav.favorites":       "Saved Creators",
    "nav.kanban":          "Campaigns",
    "nav.analytics":       "Analytics",
    "nav.inbox":           "Inbox",
    "nav.marketplace":     "Opportunities",
    "nav.myapps":          "My Applications",
    "nav.profile":         "Profile",
    "nav.notifications":   "Notifications",
    "nav.settings":        "Settings",

    "login.role":          "Choose your role",
    "login.brand":         "I'm a Brand",
    "login.influencer":    "I'm a Creator",
    "login.name":          "Name",
    "login.namePlaceholder": "e.g. NTHU Cafe",
    "login.enter":         "Enter Platform",
    "login.demo":          "NTHU Capstone Project",

    "dash.welcome":        "Welcome back",
    "dash.subtitle":       "Here's your collaboration overview",
    "dash.startBtn":       "+ Find Creators",
    "dash.kpi.active":     "Active",
    "dash.kpi.invited":    "Invited",
    "dash.kpi.done":       "Completed",
    "dash.kpi.creators":   "Creators",
    "dash.recent":         "Recent collaborations",
    "dash.empty":          "No collaborations yet",
    "dash.startLink":      "Start finding creators →",

    "opp.publish":         "Post Campaigns",
    "opp.publishSub":      "Publish campaigns and let qualified creators apply",
    "opp.newBtn":          "+ New Campaign",
    "opp.title":           "Campaign Title",
    "opp.titleEn":         "English Title (optional)",
    "opp.desc":            "Description",
    "opp.category":        "Category Keywords",
    "opp.tags":            "Creator Tags",
    "opp.platforms":       "Platforms",
    "opp.region":          "Region",
    "opp.budgetRange":     "Budget Range (NTD)",
    "opp.budgetMin":       "Min",
    "opp.budgetMax":       "Max",
    "opp.minFollowers":    "Min Followers",
    "opp.provideSample":   "Will ship samples",
    "opp.offerCommission": "Offer commission",
    "opp.deadline":        "Deadline",
    "opp.publishBtn":      "Publish",
    "opp.applicantCount":  "applicants",
    "opp.viewApps":        "View Apps",
    "opp.close":           "Close",
    "opp.reopen":          "Reopen",
    "opp.statusOpen":      "🟢 Open",
    "opp.statusClosed":    "Closed",

    "market.title":        "Marketplace",
    "market.subtitle":     "Browse open campaigns and apply to ones you like",
    "market.filterCat":    "Category Keyword",
    "market.filterBudget": "Min Budget",
    "market.filterApply":  "Apply Filter",
    "market.apply":        "Apply",
    "market.alreadyApplied": "${n} applicants",

    "apply.title":         "Apply to Campaign",
    "apply.yourName":      "Your Name",
    "apply.pitch":         "Message to brand (intro, motivation)",
    "apply.pitchPh":       "Hi! I'm a creator focusing on daily makeup sharing...",
    "apply.rate":          "Proposed Rate (NTD)",
    "apply.deliveryDays":  "Delivery (days)",
    "apply.platform":      "Platform",
    "apply.submit":        "Submit Application →",

    "myapps.title":        "My Applications",
    "myapps.subtitle":     "Track all your submitted applications",
    "myapps.total":        "Total",
    "myapps.pending":      "Pending",
    "myapps.accepted":     "Accepted",
    "myapps.rejected":     "Rejected",
    "myapps.empty":        "No applications yet",
    "myapps.goMarket":     "Browse marketplace →",
    "myapps.withdraw":     "Withdraw",

    "status.pending":         "⏳ Pending",
    "status.reviewing":       "🔍 Reviewing",
    "status.need_docs":       "📋 Need Docs",
    "status.accepted":        "✅ Accepted",
    "status.rejected":        "❌ Rejected",
    "status.payment_pending": "💰 Payment Pending",
    "status.paid":            "💵 Paid",
    "status.completed":       "🏁 Completed",

    "search.title":        "Find Creators",
    "search.subtitle":     "Powered by C engine · 6 weighted factors incl. local bonus & platform match",
    "search.cat":          "Category / Keywords",
    "search.minF":         "Min Followers",
    "search.maxF":         "Max Followers",
    "search.topN":         "Top N",
    "search.platform":     "Platform",
    "search.platformAny":  "Any Platform",
    "search.needSamples":  "Accepts samples only",
    "search.needComm":     "Accepts commission only",
    "search.run":          "Search",
    "search.found":        "Found {n} matching creators",
    "search.cost":         "C engine took {ms}ms",
    "search.sendInvite":   "✉️ Send AI Pitch",
    "card.followers":      "Followers",
    "card.engagement":     "Engagement",
    "card.category":       "Category",
    "card.weeklyPosts":    "Posts/wk",
  },
};

// 取得當前語言
function getLang() {
  return localStorage.getItem("lang") || "zh";
}
function setLang(lang) {
  localStorage.setItem("lang", lang);
  applyI18n();
  // 更新切換按鈕文字
  const el = document.getElementById("langText");
  if (el) el.textContent = lang === "zh" ? "English" : "繁中";
}
function toggleLang() {
  setLang(getLang() === "zh" ? "en" : "zh");
}

// 翻譯函式：t("nav.dashboard") → "總覽" 或 "Overview"
function t(key, vars) {
  const dict = TRANSLATIONS[getLang()] || TRANSLATIONS.zh;
  let str = dict[key];
  if (str === undefined) str = TRANSLATIONS.zh[key] || key;
  if (vars) {
    Object.keys(vars).forEach(k => {
      str = str.replace(new RegExp(`\\{${k}\\}`, "g"), vars[k]);
    });
  }
  return str;
}

// 將所有 [data-i18n] 元素翻譯成當前語言
function applyI18n() {
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const key = el.getAttribute("data-i18n");
    el.textContent = t(key);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
    const key = el.getAttribute("data-i18n-placeholder");
    el.placeholder = t(key);
  });
  document.documentElement.setAttribute("lang", getLang() === "zh" ? "zh-TW" : "en");
}

// 自動初始化
document.addEventListener("DOMContentLoaded", applyI18n);
