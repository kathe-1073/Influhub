// ============================================================
// script.js v2 - 共用工具 + 深色模式 + Toast + Icon
// ============================================================

// 自動偵測環境：本機開發用 127.0.0.1:5000，雲端部署用相對路徑
const API = (location.hostname === "127.0.0.1" || location.hostname === "localhost")
  ? "http://127.0.0.1:5000/api"
  : "/api";

// ---- 使用者狀態 ----
function setUser(role, name) {
  sessionStorage.setItem("role", role);
  sessionStorage.setItem("name", name);
}
function getUser() {
  return {
    role: sessionStorage.getItem("role") || "",
    name: sessionStorage.getItem("name") || "",
  };
}
function logout() {
  sessionStorage.clear();
  location.href = "index.html";
}

// ---- API 呼叫 ----
async function apiPost(path, body) {
  const res = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return res.json();
}
async function apiGet(path) {
  const res = await fetch(API + path);
  return res.json();
}
async function apiPut(path, body) {
  const res = await fetch(API + path, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return res.json();
}
async function apiDelete(path) {
  const res = await fetch(API + path, { method: "DELETE" });
  return res.json();
}

// ---- 格式化 ----
function fmtNumber(n) {
  if (n >= 1000000) return (n / 1000000).toFixed(1) + "M";
  if (n >= 1000)    return (n / 1000).toFixed(1) + "K";
  return n.toString();
}
function scoreClass(score) {
  if (score >= 70) return "score-high";
  if (score >= 50) return "score-mid";
  return "score-low";
}
function initials(name) {
  if (!name) return "?";
  return name.charAt(0).toUpperCase();
}

// ---- 深色模式 ----
function initTheme() {
  const saved = localStorage.getItem("theme");
  const prefers = window.matchMedia("(prefers-color-scheme: dark)").matches;
  const theme = saved || (prefers ? "dark" : "light");
  document.documentElement.setAttribute("data-theme", theme);
  updateThemeIcon();
}
function toggleTheme() {
  const cur = document.documentElement.getAttribute("data-theme");
  const next = cur === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem("theme", next);
  updateThemeIcon();
}
function updateThemeIcon() {
  const isDark = document.documentElement.getAttribute("data-theme") === "dark";
  const el = document.getElementById("themeIcon");
  if (el) el.innerHTML = isDark ? ICONS.sun : ICONS.moon;
  const txt = document.getElementById("themeText");
  if (txt) txt.textContent = isDark ? "亮色模式" : "深色模式";
}

// ---- 站內通知 (Notifications) ----
async function loadNotifications() {
  const name = getUser().name;
  if (!name) return [];
  return await apiGet("/notifications?recipient=" + encodeURIComponent(name));
}

async function markNotifRead(id) {
  await apiPost("/notifications/read", { id });
}
async function markAllNotifRead() {
  const name = getUser().name;
  if (!name) return;
  await apiPost("/notifications/read", { recipient: name, all: true });
}
function timeAgo(iso) {
  if (!iso) return "";
  const t = new Date(iso.replace(" ", "T") + "Z");
  const diff = (Date.now() - t.getTime()) / 1000;
  if (diff < 60)        return Math.floor(diff) + " 秒前";
  if (diff < 3600)      return Math.floor(diff / 60) + " 分鐘前";
  if (diff < 86400)     return Math.floor(diff / 3600) + " 小時前";
  if (diff < 86400 * 7) return Math.floor(diff / 86400) + " 天前";
  return iso.substring(0, 10);
}

async function renderBellDropdown() {
  const list = await loadNotifications();
  const body = document.getElementById("notifBody");
  const badge = document.getElementById("bellBadge");
  if (!body) return;

  const unread = list.filter(n => !n.is_read).length;
  if (badge) {
    badge.textContent = unread;
    badge.style.display = unread > 0 ? "flex" : "none";
  }

  if (list.length === 0) {
    body.innerHTML = `<div class="notif-empty">目前還沒有通知</div>`;
    return;
  }
  body.innerHTML = list.map(n => `
    <div class="notif-item ${n.is_read ? '' : 'unread'}" data-id="${n.id}" data-link="${n.link || ''}">
      <div class="notif-title">${n.title}</div>
      <div class="notif-msg">${n.message || ""}</div>
      <div class="notif-time">${timeAgo(n.created_at)}</div>
    </div>
  `).join("");

  body.querySelectorAll(".notif-item").forEach(el => {
    el.addEventListener("click", async () => {
      await markNotifRead(el.dataset.id);
      if (el.dataset.link) location.href = el.dataset.link;
      else renderBellDropdown();
    });
  });
}

// ---- Toast 通知（取代醜醜的 alert） ----
function toast(msg, type = "success") {
  let container = document.querySelector(".toast-container");
  if (!container) {
    container = document.createElement("div");
    container.className = "toast-container";
    document.body.appendChild(container);
  }
  const t = document.createElement("div");
  t.className = `toast ${type}`;
  t.textContent = msg;
  container.appendChild(t);
  setTimeout(() => {
    t.style.opacity = "0";
    t.style.transform = "translateX(120%)";
    t.style.transition = "0.3s";
    setTimeout(() => t.remove(), 300);
  }, 2800);
}

// ---- SVG icon 集合 ----
const ICONS = {
  home:      `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>`,
  search:    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>`,
  kanban:    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 7v10M16 7v10"/></svg>`,
  chart:     `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>`,
  inbox:     `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/></svg>`,
  logout:    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>`,
  moon:      `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>`,
  sun:       `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>`,
  briefcase: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>`,
  star:      `<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>`,
  megaphone: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/></svg>`,
  store:     `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m2 7 1.5-4.5h17L22 7"/><path d="M2 7v13a1 1 0 0 0 1 1h18a1 1 0 0 0 1-1V7"/><path d="M2 7h20"/><path d="M16 11a4 4 0 0 1-8 0"/></svg>`,
  send:      `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>`,
  bell:      `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/></svg>`,
  user:      `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>`,
  heart:     `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>`,
  heartFill: `<svg viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>`,
};

// ---- Logo HTML ----
const LOGO_HTML = `
  <div class="logo-icon">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
      <path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/>
      <circle cx="12" cy="12" r="3"/>
    </svg>
  </div>
  <span class="logo-text">InfluHub</span>
`;

// ---- 載入 Sidebar HTML ----
function renderSidebar(activePage) {
  const isInfluencer = getUser().role === "influencer";

  const brandNav = `
    <a href="dashboard.html"     data-page="dashboard">${ICONS.home}<span data-i18n="nav.dashboard">總覽</span></a>
    <a href="search.html"        data-page="search">${ICONS.search}<span data-i18n="nav.search">找創作者</span></a>
    <a href="opportunities.html" data-page="opportunities">${ICONS.megaphone}<span data-i18n="nav.opportunities">發布商機</span></a>
    <a href="favorites.html"     data-page="favorites">${ICONS.heart}<span data-i18n="nav.favorites">收藏的創作者</span></a>
    <a href="kanban.html"        data-page="kanban">${ICONS.kanban}<span data-i18n="nav.kanban">合作管理</span></a>
    <a href="analytics.html"     data-page="analytics">${ICONS.chart}<span data-i18n="nav.analytics">成效分析</span></a>
  `;
  const influencerNav = `
    <a href="creator-dashboard.html" data-page="creator-dashboard">${ICONS.home}<span data-i18n="nav.dashboard">總覽</span></a>
    <a href="influencer.html"    data-page="influencer">${ICONS.inbox}<span data-i18n="nav.inbox">收件匣</span></a>
    <a href="marketplace.html"   data-page="marketplace">${ICONS.store}<span data-i18n="nav.marketplace">商機市集</span></a>
    <a href="my-apps.html"       data-page="my-apps">${ICONS.send}<span data-i18n="nav.myapps">我的應徵</span></a>
    <a href="creator-profile.html" data-page="creator-profile">${ICONS.user}<span data-i18n="nav.profile">個人檔案</span></a>
  `;

  const html = `
    <div class="logo">${LOGO_HTML}</div>
    <nav>${isInfluencer ? influencerNav : brandNav}</nav>
    <div class="sidebar-footer">
      <button class="theme-toggle" id="langToggleBtn">
        <span style="display:flex;align-items:center;gap:6px;">
          🌐 <span id="langText">${getLang() === "zh" ? "English" : "繁中"}</span>
        </span>
      </button>
      <button class="theme-toggle" id="themeToggleBtn">
        <span style="display:flex;align-items:center;gap:6px;">
          <span id="themeIcon">${ICONS.moon}</span>
          <span id="themeText" data-i18n="common.darkmode">深色模式</span>
        </span>
        <span style="opacity:0.5;font-size:10px;">⌘D</span>
      </button>
      <a href="#" id="logoutLink" class="logout-btn">
        ${ICONS.logout}<span data-i18n="common.logout">登出</span>
      </a>
    </div>
  `;

  const sb = document.querySelector(".sidebar");
  if (sb) {
    sb.innerHTML = html;

    // 高亮目前頁面
    const links = sb.querySelectorAll("nav a");
    links.forEach(a => {
      if (a.dataset.page === activePage) a.classList.add("active");
    });

    // 綁定事件
    document.getElementById("themeToggleBtn").addEventListener("click", toggleTheme);
    document.getElementById("langToggleBtn").addEventListener("click", toggleLang);
    document.getElementById("logoutLink").addEventListener("click", e => {
      e.preventDefault();
      logout();
    });

    updateThemeIcon();
    applyI18n();  // 重新翻譯側邊欄
  }

  // 自動注入通知鈴鐺到 main-header
  injectBell();
}

// ---- 注入通知鈴鐺到頁面 ----
function injectBell() {
  const header = document.querySelector(".main-header");
  if (!header || header.querySelector(".bell-btn")) return;

  // 確保 main-header 有 flex 結構
  const right = document.createElement("div");
  right.style.cssText = "position:relative;display:flex;align-items:center;gap:10px;margin-left:auto;";
  right.innerHTML = `
    <button class="bell-btn" id="bellBtn" title="${t("nav.notifications") || '通知'}">
      ${ICONS.bell}
      <span class="bell-badge" id="bellBadge" style="display:none;">0</span>
    </button>
    <div class="notif-dropdown" id="notifDropdown">
      <div class="notif-dropdown-header">
        <span>${getLang() === "zh" ? "通知" : "Notifications"}</span>
        <button class="mini-btn" id="markAllReadBtn">${getLang() === "zh" ? "全部已讀" : "Mark all read"}</button>
      </div>
      <div class="notif-dropdown-body" id="notifBody">
        <div class="notif-empty">載入中...</div>
      </div>
    </div>
  `;
  // 把鈴鐺放在 main-header 的最右邊（如果原本有按鈕，鈴鐺放在其前面）
  const existingBtn = header.querySelector("a.btn, button.btn");
  if (existingBtn) {
    header.insertBefore(right, existingBtn);
    right.style.marginLeft = "auto";
    right.style.marginRight = "12px";
  } else {
    header.appendChild(right);
  }

  // 事件
  document.getElementById("bellBtn").addEventListener("click", e => {
    e.stopPropagation();
    const dd = document.getElementById("notifDropdown");
    dd.classList.toggle("show");
    if (dd.classList.contains("show")) renderBellDropdown();
  });
  document.addEventListener("click", e => {
    const dd = document.getElementById("notifDropdown");
    if (dd && !right.contains(e.target)) dd.classList.remove("show");
  });
  document.getElementById("markAllReadBtn").addEventListener("click", async e => {
    e.stopPropagation();
    await markAllNotifRead();
    renderBellDropdown();
    toast(getLang() === "zh" ? "全部標為已讀" : "Marked all as read");
  });

  // 初始載入 badge 數字
  renderBellDropdown();
}

// ---- 收藏功能 (Favorites) ----
async function loadFavorites(brand) {
  return await apiGet("/favorites?brand=" + encodeURIComponent(brand));
}
async function addFavorite(brand, influencerId, influencerName) {
  return await apiPost("/favorites", {
    brand_name: brand, influencer_id: influencerId, influencer_name: influencerName,
  });
}
async function removeFavorite(favId) {
  return await apiDelete("/favorites/" + favId);
}

// ---- 初始化 ----
document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  // 快捷鍵 ⌘D / Ctrl+D 切換主題
  document.addEventListener("keydown", e => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "d") {
      e.preventDefault();
      toggleTheme();
    }
  });
});
