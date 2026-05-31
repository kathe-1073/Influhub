"""
============================================================
ai_writer.py - AI 邀約信生成模組

功能：
  - 如果有 OpenAI API Key，使用 GPT 生成個人化邀約信
  - 沒有 API Key 時，使用內建模板（避免 demo 卡住）

設定方式：
  在 backend 資料夾建立 .env 檔，內容：
  OPENAI_API_KEY=sk-你的key
============================================================
"""

import os
from dotenv import load_dotenv

load_dotenv()
OPENAI_KEY = os.getenv("OPENAI_API_KEY", "").strip()

# ---------------------------------------------------------
# 模板版（保證一定會回東西，不依賴網路）
# ---------------------------------------------------------
TEMPLATE = """親愛的 {influencer_name}，您好：

我是 {brand_name} 的行銷負責人。我們在追蹤 IG 上的優質創作者時注意到您的內容風格與互動氛圍，覺得非常契合我們即將推出的 {product}。

我們此次想邀請您合作一篇貼文（或限時動態），合作預算為 {budget} 元，希望以「{tone_desc}」的調性呈現產品。如果您有興趣，我們可以再進一步討論貼文形式、檔期與寄送樣品的時間。

期待收到您的回覆，感謝您撥空閱讀。

順祝平安
{brand_name} 行銷團隊"""

TONE_DESCRIPTIONS = {
    "friendly":     "親切自然、像朋友推薦",
    "professional": "專業正式、強調產品功能",
    "fun":          "活潑有趣、貼近年輕族群",
    "luxury":       "精緻高端、強調質感",
}


def generate_invitation(brand_name, product, tone, budget, influencer_name):
    """
    生成邀約信。
    優先使用 OpenAI API；若失敗，回傳模板版。
    """
    tone_desc = TONE_DESCRIPTIONS.get(tone, "親切自然")

    # 沒設 API Key → 直接回模板
    if not OPENAI_KEY:
        return TEMPLATE.format(
            influencer_name = influencer_name,
            brand_name      = brand_name,
            product         = product,
            budget          = budget,
            tone_desc       = tone_desc,
        )

    # 有 API Key → 試著呼叫 OpenAI
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_KEY)

        prompt = f"""請幫我寫一封繁體中文的網紅合作邀約信，要求：
- 收件對象：{influencer_name}
- 品牌名稱：{brand_name}
- 推廣產品：{product}
- 預算：{budget} 元
- 語氣風格：{tone_desc}
- 控制在 200 字以內，自然不油膩
- 結尾留下品牌聯絡方式佔位
"""
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system",
                 "content": "你是專業的網紅行銷文案撰寫員，擅長寫繁體中文的合作邀約信。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=400,
        )
        return completion.choices[0].message.content.strip()

    except Exception as e:
        # API 失敗就退回模板
        print(f"[ai_writer] OpenAI API failed, fallback to template: {e}")
        return TEMPLATE.format(
            influencer_name = influencer_name,
            brand_name      = brand_name,
            product         = product,
            budget          = budget,
            tone_desc       = tone_desc,
        )
