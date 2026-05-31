"""
============================================================
line_notifier.py - LINE Messaging API 通知模組

功能：
  - new_opportunity():    商家發布新商機 → 通知所有訂閱戶
  - new_application():    網紅應徵商機 → 通知商家
  - status_changed():     商家錄取/婉拒/狀態變更 → 通知網紅

需要設定的環境變數（放在 backend/.env）：
  LINE_CHANNEL_ACCESS_TOKEN=xxxxxxxxxxxxx
  LINE_ADMIN_USER_ID=Uxxxxxxxxxxxxxxxxxx
  （Admin User ID 是測試時要把通知送給誰，可從 webhook 取得）

若沒有設定，系統會將通知印在 console 而不會崩潰。

申請 LINE 官方帳號步驟（在 README.md 詳細說明）：
  1. https://developers.line.biz/console/ 註冊
  2. 建立 Messaging API channel
  3. 從「Messaging API 設定」取得 Channel Access Token
============================================================
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()
TOKEN    = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "").strip()
ADMIN_ID = os.getenv("LINE_ADMIN_USER_ID", "").strip()

LINE_API = "https://api.line.me/v2/bot/message/push"


def _send(user_id, text):
    """
    用 push API 發訊息給指定 user。
    若沒設 TOKEN 或 user_id 為空，就只印到 console（fallback）。
    """
    if not TOKEN or not user_id:
        print(f"[LINE Mock] → {user_id or 'admin'}: {text[:80]}...")
        return {"mock": True, "text": text}

    try:
        res = requests.post(
            LINE_API,
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Content-Type":  "application/json",
            },
            json={
                "to": user_id,
                "messages": [{"type": "text", "text": text}],
            },
            timeout=8,
        )
        if res.status_code != 200:
            print(f"[LINE Error] {res.status_code}: {res.text}")
            return {"error": res.text}
        return {"success": True}
    except Exception as e:
        print(f"[LINE Exception] {e}")
        return {"error": str(e)}


def new_opportunity(opp):
    """商家發布新商機 → 通知 admin"""
    text = (
        f"🎯 新商機發布！\n"
        f"━━━━━━━━━━━━━\n"
        f"品牌：{opp.get('brand_name', '?')}\n"
        f"標題：{opp.get('title', '?')}\n"
        f"類別：{opp.get('category', '?')}\n"
        f"報酬：NT$ {int(opp.get('budget', 0)):,}\n"
        f"━━━━━━━━━━━━━\n"
        f"於 InfluHub 平台查看詳情"
    )
    return _send(ADMIN_ID, text)


def new_application(app_info, opp):
    """網紅應徵 → 通知商家 admin"""
    text = (
        f"📥 新應徵者！\n"
        f"━━━━━━━━━━━━━\n"
        f"商機：{opp.get('title', '?')}\n"
        f"應徵者：{app_info.get('influencer_name', '?')}\n"
        f"期望報酬：NT$ {int(app_info.get('proposed_rate', 0)):,}\n"
        f"━━━━━━━━━━━━━\n"
        f"訊息：{(app_info.get('pitch', '') or '')[:100]}..."
    )
    return _send(ADMIN_ID, text)


def status_changed(app_info, new_status):
    """應徵狀態變更 → 通知創作者"""
    labels = {
        "reviewing":       "🔍 商家正在審核您的應徵",
        "need_docs":       "📋 商家請您補件",
        "accepted":        "🎉 恭喜！您已被錄取",
        "rejected":        "💌 感謝應徵，這次未錄取",
        "payment_pending": "💰 進入付款流程",
        "paid":            "✅ 報酬已撥款，請查收",
        "completed":       "🏁 合作圓滿完成！",
    }
    text = (
        f"{labels.get(new_status, '狀態已更新')}\n"
        f"━━━━━━━━━━━━━\n"
        f"商機：{app_info.get('opp_title', '?')}\n"
        f"品牌：{app_info.get('opp_brand', '?')}\n"
        f"━━━━━━━━━━━━━\n"
        f"於 InfluHub 平台查看詳情"
    )
    # demo 階段：所有通知都送 admin（因為沒有真的綁定創作者 LINE）
    return _send(ADMIN_ID, text)
