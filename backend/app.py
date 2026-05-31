"""
============================================================
app.py v2 - Flask 後端 (台灣本地化版)

職責：
1. 提供前端網頁靜態檔案
2. /api/match  → 呼叫 C 匹配引擎 (v2 加平台、樣品、分潤需求)
3. /api/generate_invite → 呼叫 ai_writer 生成邀約信
4. /api/opportunities / applications → 商機 + 應徵管理
5. /api/campaigns → 合作管理
6. /api/analytics → C 分析引擎
7. LINE 通知串接 (line_notifier.py)

啟動：python app.py
網址：http://127.0.0.1:5000
============================================================
"""

import os
import json
import sqlite3
import subprocess
import platform as sysplatform
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from ai_writer import generate_invitation

# ---------- 路徑設定 ----------
BASE_DIR     = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR     = BASE_DIR / "data"
C_ENGINE_DIR = BASE_DIR / "c_engine"
DB_PATH      = BASE_DIR / "backend" / "platform.db"

IS_WINDOWS = sysplatform.system() == "Windows"
MATCHER_BIN   = C_ENGINE_DIR / ("matcher.exe"   if IS_WINDOWS else "matcher")
ANALYTICS_BIN = C_ENGINE_DIR / ("analytics.exe" if IS_WINDOWS else "analytics")

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
CORS(app)


# ---------- 資料庫初始化 ----------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand_name TEXT NOT NULL,
            influencer_id INTEGER NOT NULL,
            influencer_name TEXT NOT NULL,
            product TEXT,
            invitation TEXT,
            status TEXT DEFAULT 'invited',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # v2 商機表 ── 加入平台需求、地區、樣品、分潤、英文標題、預算區間
    cur.execute("""
        CREATE TABLE IF NOT EXISTS opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand_name TEXT NOT NULL,
            title TEXT NOT NULL,
            title_en TEXT DEFAULT '',
            description TEXT,
            category TEXT,
            tags TEXT DEFAULT '',
            platforms TEXT DEFAULT '',
            region TEXT DEFAULT '',
            budget_min INTEGER DEFAULT 0,
            budget_max INTEGER DEFAULT 0,
            min_followers INTEGER DEFAULT 0,
            provides_sample INTEGER DEFAULT 0,
            offers_commission INTEGER DEFAULT 0,
            deadline TEXT,
            status TEXT DEFAULT 'open',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # v2 應徵表 ── 加入交付天數、語氣、平台、補件訊息
    cur.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opportunity_id INTEGER NOT NULL,
            influencer_name TEXT NOT NULL,
            pitch TEXT,
            proposed_rate INTEGER DEFAULT 0,
            delivery_days INTEGER DEFAULT 7,
            platform TEXT DEFAULT '',
            status TEXT DEFAULT 'pending',
            review_note TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(opportunity_id) REFERENCES opportunities(id)
        )
    """)

    # 站內訊息 (取代外部通知)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT NOT NULL,
            recipient_role TEXT NOT NULL,
            type TEXT,
            title TEXT,
            message TEXT,
            link TEXT,
            is_read INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 商家收藏的創作者
    cur.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand_name TEXT NOT NULL,
            influencer_id INTEGER NOT NULL,
            influencer_name TEXT NOT NULL,
            note TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(brand_name, influencer_id)
        )
    """)

    # 創作者個人檔案
    cur.execute("""
        CREATE TABLE IF NOT EXISTS creator_profiles (
            name TEXT PRIMARY KEY,
            bio TEXT DEFAULT '',
            channels TEXT DEFAULT '',
            rate_min INTEGER DEFAULT 0,
            rate_max INTEGER DEFAULT 0,
            audience TEXT DEFAULT '',
            portfolio TEXT DEFAULT '',
            available INTEGER DEFAULT 1,
            invoice_capable INTEGER DEFAULT 0,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 為了向下相容，若舊表沒有新欄位，自動 ALTER TABLE 補上
    def safe_add(table, col, ddl):
        try:
            cur.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")
        except sqlite3.OperationalError:
            pass

    safe_add("opportunities", "title_en", "TEXT DEFAULT ''")
    safe_add("opportunities", "tags", "TEXT DEFAULT ''")
    safe_add("opportunities", "platforms", "TEXT DEFAULT ''")
    safe_add("opportunities", "region", "TEXT DEFAULT ''")
    safe_add("opportunities", "budget_min", "INTEGER DEFAULT 0")
    safe_add("opportunities", "budget_max", "INTEGER DEFAULT 0")
    safe_add("opportunities", "provides_sample", "INTEGER DEFAULT 0")
    safe_add("opportunities", "offers_commission", "INTEGER DEFAULT 0")
    safe_add("applications", "delivery_days", "INTEGER DEFAULT 7")
    safe_add("applications", "platform", "TEXT DEFAULT ''")
    safe_add("applications", "review_note", "TEXT DEFAULT ''")
    safe_add("applications", "invoice_issued", "INTEGER DEFAULT 0")

    conn.commit()
    conn.close()


# ---------- 建立通知的小工具 ----------
def push_notification(recipient, recipient_role, ntype, title, message, link=""):
    """寫入一筆站內訊息"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO notifications
              (recipient, recipient_role, type, title, message, link)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (recipient, recipient_role, ntype, title, message, link))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[notify error] {e}")


# ============================================================
# 路由：靜態檔案
# ============================================================
@app.route("/")
def index():
    return send_from_directory(str(FRONTEND_DIR), "index.html")


@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(str(FRONTEND_DIR), path)


# ============================================================
# 路由：API
# ============================================================
@app.route("/api/match", methods=["POST"])
def api_match():
    """v2 - 多支援 platform / need_samples / need_commission / registered_only 參數"""
    d = request.json or {}
    category        = d.get("category", "")
    min_followers   = int(d.get("min_followers", 0))
    max_followers   = int(d.get("max_followers", 1000000))
    top_n           = int(d.get("top_n", 10))
    platform        = d.get("platform", "")
    need_samples    = int(d.get("need_samples", 0))
    need_commission = int(d.get("need_commission", 0))
    registered_only = int(d.get("registered_only", 0))

    if not MATCHER_BIN.exists():
        return jsonify({
            "error": f"matcher 尚未編譯，請先執行 'gcc matcher.c -o matcher.exe' (預期路徑: {MATCHER_BIN})"
        }), 500

    # 若要求僅顯示已註冊者，先撈出已註冊名單
    registered_set = set()
    if registered_only:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT name FROM creator_profiles")
        registered_set = set(r[0] for r in cur.fetchall())
        # 應徵過商機的也視為平台活躍用戶
        cur.execute("SELECT DISTINCT influencer_name FROM applications")
        registered_set.update(r[0] for r in cur.fetchall())
        # 收過合作邀約的也算
        cur.execute("SELECT DISTINCT influencer_name FROM campaigns")
        registered_set.update(r[0] for r in cur.fetchall())
        conn.close()

    try:
        # 撈較多筆給 C，後面 Python 端再過濾
        c_top_n = top_n if not registered_only else 50
        result = subprocess.run(
            [str(MATCHER_BIN), category, str(min_followers), str(max_followers),
             str(c_top_n), platform, str(need_samples), str(need_commission)],
            cwd=str(C_ENGINE_DIR),
            capture_output=True, text=True, timeout=10,
            encoding="utf-8"
        )
        if result.returncode != 0:
            return jsonify({"error": "C engine error", "stderr": result.stderr}), 500
        results = json.loads(result.stdout)

        # 在每張卡片標記是否為已註冊
        # （即使沒篩選也標記，讓前端可以顯示徽章）
        all_registered = registered_set if registered_only else None
        if all_registered is None:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT name FROM creator_profiles")
            all_registered = set(r[0] for r in cur.fetchall())
            cur.execute("SELECT DISTINCT influencer_name FROM applications")
            all_registered.update(r[0] for r in cur.fetchall())
            cur.execute("SELECT DISTINCT influencer_name FROM campaigns")
            all_registered.update(r[0] for r in cur.fetchall())
            conn.close()

        for r in results:
            r["is_registered"] = 1 if r.get("name") in all_registered else 0

        # 若要求僅顯示已註冊
        if registered_only:
            results = [r for r in results if r["is_registered"]]

        return jsonify(results[:top_n])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/platform_stats", methods=["GET"])
def api_platform_stats():
    """商家 Dashboard 用 — 平台註冊概況"""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM creator_profiles")
    registered = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM creator_profiles WHERE available=1")
    available = cur.fetchone()[0]
    cur.execute("SELECT COUNT(DISTINCT influencer_name) FROM applications")
    active = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM opportunities WHERE status='open'")
    open_opps = cur.fetchone()[0]

    conn.close()
    return jsonify({
        "registered_creators": registered,
        "available_creators":  available,
        "active_creators":     active,
        "open_opportunities":  open_opps,
    })


@app.route("/api/generate_invite", methods=["POST"])
def api_generate_invite():
    d = request.json or {}
    invitation = generate_invitation(
        brand_name      = d.get("brand_name", "我的品牌"),
        product         = d.get("product", "我們的產品"),
        tone            = d.get("tone", "friendly"),
        budget          = d.get("budget", "面議"),
        influencer_name = d.get("influencer_name", "您"),
    )
    return jsonify({"invitation": invitation})


@app.route("/api/campaigns", methods=["GET", "POST"])
def api_campaigns():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if request.method == "POST":
        d = request.json or {}
        cur.execute("""
            INSERT INTO campaigns
              (brand_name, influencer_id, influencer_name, product, invitation, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (d.get("brand_name", "我的品牌"),
              d.get("influencer_id", 0),
              d.get("influencer_name", ""),
              d.get("product", ""),
              d.get("invitation", ""),
              d.get("status", "invited")))
        conn.commit()
        new_id = cur.lastrowid
        conn.close()
        return jsonify({"success": True, "id": new_id})

    cur.execute("SELECT * FROM campaigns ORDER BY created_at DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)


@app.route("/api/campaigns/<int:cid>", methods=["PUT", "DELETE"])
def api_campaign_update(cid):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    if request.method == "DELETE":
        cur.execute("DELETE FROM campaigns WHERE id=?", (cid,))
        conn.commit()
        conn.close()
        return jsonify({"success": True})
    d = request.json or {}
    new_status = d.get("status")
    if new_status:
        cur.execute("UPDATE campaigns SET status=? WHERE id=?", (new_status, cid))
        conn.commit()
    conn.close()
    return jsonify({"success": True})


@app.route("/api/analytics", methods=["GET"])
def api_analytics():
    if not ANALYTICS_BIN.exists():
        return jsonify({"error": "analytics 尚未編譯"}), 500
    csv_path = DATA_DIR / "campaigns.csv"
    try:
        result = subprocess.run(
            [str(ANALYTICS_BIN), str(csv_path)],
            capture_output=True, text=True, timeout=10, encoding="utf-8"
        )
        if result.returncode != 0:
            return jsonify({"error": result.stderr}), 500
        return jsonify(json.loads(result.stdout))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# 商機 (Opportunities) v2
# ============================================================
@app.route("/api/opportunities", methods=["GET", "POST"])
def api_opportunities():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if request.method == "POST":
        d = request.json or {}
        opp_data = {
            "brand_name":         d.get("brand_name", "我的品牌"),
            "title":              d.get("title", ""),
            "title_en":           d.get("title_en", ""),
            "description":        d.get("description", ""),
            "category":           d.get("category", ""),
            "tags":               d.get("tags", ""),
            "platforms":          d.get("platforms", ""),
            "region":             d.get("region", ""),
            "budget_min":         int(d.get("budget_min", 0) or 0),
            "budget_max":         int(d.get("budget_max", 0) or 0),
            "min_followers":      int(d.get("min_followers", 0) or 0),
            "provides_sample":    int(d.get("provides_sample", 0) or 0),
            "offers_commission":  int(d.get("offers_commission", 0) or 0),
            "deadline":           d.get("deadline", ""),
            "status":             d.get("status", "open"),
        }
        cur.execute("""
            INSERT INTO opportunities
              (brand_name, title, title_en, description, category, tags,
               platforms, region, budget_min, budget_max, min_followers,
               provides_sample, offers_commission, deadline, status)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, tuple(opp_data.values()))
        conn.commit()
        new_id = cur.lastrowid

        # 廣播站內通知給所有已知創作者
        # 1. 先撈出所有曾經應徵過的創作者名單
        cur.execute("SELECT DISTINCT influencer_name FROM applications")
        creators = set(r[0] for r in cur.fetchall())
        # 2. 加上有個人檔案的創作者
        cur.execute("SELECT name FROM creator_profiles")
        for r in cur.fetchall():
            creators.add(r[0])
        # 3. 寫入通知
        budget_str = (f"NT$ {opp_data['budget_min']:,}-{opp_data['budget_max']:,}"
                      if opp_data['budget_min'] != opp_data['budget_max']
                      else f"NT$ {opp_data['budget_max']:,}")
        for name in creators:
            if not name: continue
            push_notification(
                recipient=name,
                recipient_role="influencer",
                ntype="new_opportunity",
                title=f"🎯 新商機：{opp_data['title']}",
                message=f"{opp_data['brand_name']} · {budget_str} · 點此查看",
                link="marketplace.html",
            )
        conn.close()
        return jsonify({"success": True, "id": new_id})

    brand = request.args.get("brand", "")
    status = request.args.get("status", "")
    query = "SELECT * FROM opportunities WHERE 1=1"
    params = []
    if brand:
        query += " AND brand_name = ?"
        params.append(brand)
    if status:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY created_at DESC"
    cur.execute(query, params)
    rows = [dict(r) for r in cur.fetchall()]
    for r in rows:
        cur.execute("SELECT COUNT(*) AS cnt FROM applications WHERE opportunity_id=?", (r["id"],))
        r["application_count"] = cur.fetchone()["cnt"]
    conn.close()
    return jsonify(rows)


@app.route("/api/opportunities/<int:oid>", methods=["PUT", "DELETE"])
def api_opportunity_modify(oid):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    if request.method == "DELETE":
        cur.execute("DELETE FROM applications WHERE opportunity_id=?", (oid,))
        cur.execute("DELETE FROM opportunities WHERE id=?", (oid,))
        conn.commit()
        conn.close()
        return jsonify({"success": True})

    d = request.json or {}
    fields = ["title", "title_en", "description", "category", "tags",
              "platforms", "region", "budget_min", "budget_max",
              "min_followers", "provides_sample", "offers_commission",
              "deadline", "status"]
    sets = [f"{f}=?" for f in fields if f in d]
    vals = [d[f] for f in fields if f in d]
    if sets:
        vals.append(oid)
        cur.execute(f"UPDATE opportunities SET {','.join(sets)} WHERE id=?", vals)
        conn.commit()
    conn.close()
    return jsonify({"success": True})


# ============================================================
# 應徵 (Applications) v2
# ============================================================
@app.route("/api/applications", methods=["GET", "POST"])
def api_applications():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if request.method == "POST":
        d = request.json or {}
        cur.execute("""
            INSERT INTO applications
              (opportunity_id, influencer_name, pitch, proposed_rate,
               delivery_days, platform, status)
            VALUES (?,?,?,?,?,?, 'pending')
        """, (
            int(d.get("opportunity_id", 0)),
            d.get("influencer_name", ""),
            d.get("pitch", ""),
            int(d.get("proposed_rate", 0) or 0),
            int(d.get("delivery_days", 7) or 7),
            d.get("platform", ""),
        ))
        conn.commit()
        new_id = cur.lastrowid

        # 取得商機資訊以便寄站內訊息
        cur.execute("SELECT * FROM opportunities WHERE id=?", (d.get("opportunity_id", 0),))
        opp_row = cur.fetchone()
        opp = dict(opp_row) if opp_row else {}
        conn.close()

        # 寫站內訊息給商家
        if opp:
            push_notification(
                recipient=opp.get("brand_name", ""),
                recipient_role="brand",
                ntype="new_application",
                title=f"📥 新應徵者：{d.get('influencer_name','')}",
                message=f"應徵商機「{opp.get('title','')}」· 期望報酬 NT$ {int(d.get('proposed_rate',0) or 0):,}",
                link="opportunities.html",
            )
        return jsonify({"success": True, "id": new_id})

    influencer = request.args.get("influencer", "")
    opp_id     = request.args.get("opportunity_id", "")
    query = """SELECT a.*, o.title AS opp_title, o.title_en AS opp_title_en,
                      o.brand_name AS opp_brand,
                      o.budget_max AS opp_budget,
                      o.budget_min AS opp_budget_min,
                      o.category AS opp_category,
                      o.platforms AS opp_platforms
               FROM applications a
               LEFT JOIN opportunities o ON a.opportunity_id = o.id
               WHERE 1=1"""
    params = []
    if influencer:
        query += " AND a.influencer_name = ?"
        params.append(influencer)
    if opp_id:
        query += " AND a.opportunity_id = ?"
        params.append(opp_id)
    query += " ORDER BY a.created_at DESC"
    cur.execute(query, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)


@app.route("/api/applications/<int:aid>", methods=["PUT", "DELETE"])
def api_application_modify(aid):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    if request.method == "DELETE":
        cur.execute("DELETE FROM applications WHERE id=?", (aid,))
        conn.commit()
        conn.close()
        return jsonify({"success": True})

    d = request.json or {}
    fields = ["status", "review_note"]
    sets = [f"{f}=?" for f in fields if f in d]
    vals = [d[f] for f in fields if f in d]
    if sets:
        vals.append(aid)
        cur.execute(f"UPDATE applications SET {','.join(sets)} WHERE id=?", vals)
        conn.commit()

    # 寫站內訊息給創作者（狀態變更時）
    if "status" in d:
        cur.execute("""
            SELECT a.*, o.title AS opp_title, o.brand_name AS opp_brand
            FROM applications a LEFT JOIN opportunities o ON a.opportunity_id = o.id
            WHERE a.id=?
        """, (aid,))
        row = cur.fetchone()
        if row:
            r = dict(row)
            labels = {
                "reviewing":       "🔍 您的應徵進入審核中",
                "need_docs":       "📋 商家請您補件",
                "accepted":        "🎉 恭喜！您已被錄取",
                "rejected":        "💌 感謝應徵，這次未錄取",
                "payment_pending": "💰 進入付款流程",
                "paid":            "💵 報酬已撥款",
                "completed":       "🏁 合作圓滿完成！",
            }
            title = labels.get(d["status"], "狀態已更新")
            push_notification(
                recipient=r.get("influencer_name", ""),
                recipient_role="influencer",
                ntype="status_change",
                title=title,
                message=f"商機「{r.get('opp_title','')}」· {r.get('opp_brand','')}",
                link="my-apps.html",
            )
    conn.close()
    return jsonify({"success": True})


# ============================================================
# 站內訊息 (Notifications) API
# ============================================================
@app.route("/api/notifications", methods=["GET"])
def api_notifications_list():
    recipient = request.args.get("recipient", "")
    if not recipient:
        return jsonify([])
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM notifications WHERE recipient=?
        ORDER BY created_at DESC LIMIT 50
    """, (recipient,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)


@app.route("/api/notifications/read", methods=["POST"])
def api_notifications_read():
    """標記為已讀。body: {"id": N} 或 {"recipient": "name", "all": True}"""
    d = request.json or {}
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    if d.get("all") and d.get("recipient"):
        cur.execute("UPDATE notifications SET is_read=1 WHERE recipient=?", (d["recipient"],))
    elif d.get("id"):
        cur.execute("UPDATE notifications SET is_read=1 WHERE id=?", (int(d["id"]),))
    conn.commit()
    conn.close()
    return jsonify({"success": True})


@app.route("/api/notifications/<int:nid>", methods=["DELETE"])
def api_notifications_delete(nid):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM notifications WHERE id=?", (nid,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})


# ============================================================
# 收藏的創作者 (Favorites) API
# ============================================================
@app.route("/api/favorites", methods=["GET", "POST"])
def api_favorites():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if request.method == "POST":
        d = request.json or {}
        try:
            cur.execute("""
                INSERT INTO favorites (brand_name, influencer_id, influencer_name, note)
                VALUES (?, ?, ?, ?)
            """, (d.get("brand_name", ""),
                  int(d.get("influencer_id", 0)),
                  d.get("influencer_name", ""),
                  d.get("note", "")))
            conn.commit()
            new_id = cur.lastrowid
            conn.close()
            return jsonify({"success": True, "id": new_id})
        except sqlite3.IntegrityError:
            conn.close()
            return jsonify({"success": False, "error": "already favorited"})

    brand = request.args.get("brand", "")
    cur.execute("SELECT * FROM favorites WHERE brand_name=? ORDER BY created_at DESC", (brand,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)


@app.route("/api/favorites/<int:fid>", methods=["DELETE"])
def api_favorite_remove(fid):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM favorites WHERE id=?", (fid,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})


# ============================================================
# 創作者個人檔案 (Profile) API
# ============================================================
@app.route("/api/profile", methods=["GET", "POST"])
def api_profile():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if request.method == "POST":
        d = request.json or {}
        name = d.get("name", "")
        if not name:
            conn.close()
            return jsonify({"error": "name required"}), 400
        cur.execute("""
            INSERT INTO creator_profiles
              (name, bio, channels, rate_min, rate_max, audience, portfolio, available, invoice_capable, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(name) DO UPDATE SET
              bio=excluded.bio,
              channels=excluded.channels,
              rate_min=excluded.rate_min,
              rate_max=excluded.rate_max,
              audience=excluded.audience,
              portfolio=excluded.portfolio,
              available=excluded.available,
              invoice_capable=excluded.invoice_capable,
              updated_at=CURRENT_TIMESTAMP
        """, (
            name,
            d.get("bio", ""),
            d.get("channels", ""),
            int(d.get("rate_min", 0) or 0),
            int(d.get("rate_max", 0) or 0),
            d.get("audience", ""),
            d.get("portfolio", ""),
            int(d.get("available", 1)),
            int(d.get("invoice_capable", 0)),
        ))
        conn.commit()
        conn.close()
        return jsonify({"success": True})

    name = request.args.get("name", "")
    if not name:
        conn.close()
        return jsonify({})
    cur.execute("SELECT * FROM creator_profiles WHERE name=?", (name,))
    row = cur.fetchone()
    conn.close()
    return jsonify(dict(row) if row else {})


# ============================================================
# 啟動
# ============================================================
# ============================================================
# 雲端部署 (Render 等) 啟動時也會先呼叫 init_db
# ============================================================
init_db()

if __name__ == "__main__":
    # 本機開發：固定 127.0.0.1:5000
    # 雲端：讀環境變數 PORT，並 bind 0.0.0.0 才能對外接受連線
    port = int(os.environ.get("PORT", 5000))
    host = "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1"
    debug = not os.environ.get("PORT")  # 雲端關掉 debug

    print("=" * 60)
    print("InfluHub 啟動中... (台灣創作者商機平台)")
    print(f"前端目錄: {FRONTEND_DIR}")
    print(f"matcher 編譯狀態: {MATCHER_BIN.exists()}")
    print(f"監聽: {host}:{port}")
    print("=" * 60)
    app.run(host=host, port=port, debug=debug)
