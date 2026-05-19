"""
Flex Message 漂亮卡片介面模板
====================================
LINE 的 Flex Message 可以做出像 app 一樣漂亮的訊息卡片。
這個檔案集中管理所有的視覺樣式。
"""

from datetime import datetime
from typing import List, Dict


# 主題色
COLOR_PRIMARY = "#5B6FED"      # 藍紫色（主色）
COLOR_SECONDARY = "#9C88FF"    # 淺紫色
COLOR_SUCCESS = "#27AE60"      # 綠色（應收）
COLOR_DANGER = "#E74C3C"       # 紅色（應付）
COLOR_WARNING = "#F39C12"      # 橘色
COLOR_INFO = "#3498DB"         # 資訊藍
COLOR_TEXT = "#2C3E50"         # 深色文字
COLOR_MUTED = "#95A5A6"        # 淡色文字
COLOR_BG = "#FFFFFF"
COLOR_BG_LIGHT = "#F4F5F7"

# 分類圖示
CATEGORY_ICONS = {
    "餐飲": "🍽️",
    "交通": "🚗",
    "住宿": "🏨",
    "娛樂": "🎮",
    "購物": "🛍️",
    "票券": "🎫",
    "雜支": "📦",
    "其他": "📝",
}


def welcome_card(group_name: str = "你的群組") -> dict:
    """歡迎卡片（機器人加入群組時顯示）"""
    return {
        "type": "bubble",
        "size": "mega",
        "hero": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_PRIMARY,
            "paddingAll": "24px",
            "contents": [
                {
                    "type": "text",
                    "text": "💰",
                    "size": "5xl",
                    "align": "center",
                    "color": "#FFFFFF",
                },
                {
                    "type": "text",
                    "text": "分帳小幫手",
                    "size": "xxl",
                    "weight": "bold",
                    "align": "center",
                    "color": "#FFFFFF",
                    "margin": "md",
                },
                {
                    "type": "text",
                    "text": "Split Bill Bot",
                    "size": "sm",
                    "align": "center",
                    "color": "#FFFFFF",
                    "margin": "sm",
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                {
                    "type": "text",
                    "text": f"哈囉！我是 {group_name} 的分帳小幫手 🎉",
                    "wrap": True,
                    "weight": "bold",
                    "color": COLOR_TEXT,
                },
                {
                    "type": "text",
                    "text": "我可以幫大家記帳、計算最少轉帳次數，讓分帳變得超簡單！",
                    "wrap": True,
                    "size": "sm",
                    "color": COLOR_MUTED,
                    "margin": "sm",
                },
                {"type": "separator", "margin": "lg"},
                {
                    "type": "text",
                    "text": "🚀 快速開始",
                    "weight": "bold",
                    "margin": "lg",
                    "color": COLOR_PRIMARY,
                },
                _help_row("1️⃣", "輸入「成員 小明 小華 阿姨」加入成員"),
                _help_row("2️⃣", "輸入「記帳」開始記錄一筆支出"),
                _help_row("3️⃣", "輸入「結算」查看最少轉帳方案"),
                _help_row("❓", "輸入「選單」查看所有功能"),
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": COLOR_PRIMARY,
                    "action": {
                        "type": "message",
                        "label": "📋 打開選單",
                        "text": "選單",
                    },
                },
            ],
        },
    }


def main_menu() -> dict:
    """主選單"""
    return {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_PRIMARY,
            "paddingAll": "20px",
            "contents": [
                {
                    "type": "text",
                    "text": "💰 分帳小幫手",
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "xl",
                },
                {
                    "type": "text",
                    "text": "選擇你想做的事",
                    "color": "#FFFFFF",
                    "size": "sm",
                    "margin": "sm",
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "paddingAll": "16px",
            "contents": [
                _menu_button("➕ 新增支出", "記帳", COLOR_PRIMARY),
                _menu_button("📊 查看帳目", "看帳", COLOR_INFO),
                _menu_button("💸 結算", "結算", COLOR_SUCCESS),
                _menu_button("📜 歷史紀錄", "歷史", COLOR_SECONDARY),
                _menu_button("📈 統計報表", "統計", COLOR_WARNING),
                {"type": "separator", "margin": "md"},
                _menu_button("👥 成員管理", "成員", COLOR_MUTED, "secondary"),
                _menu_button("⚙️ 設定", "設定", COLOR_MUTED, "secondary"),
                _menu_button("❓ 使用說明", "說明", COLOR_MUTED, "secondary"),
            ],
        },
    }


def help_card() -> dict:
    """使用說明卡片"""
    return {
        "type": "bubble",
        "size": "giga",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_PRIMARY,
            "paddingAll": "20px",
            "contents": [
                {
                    "type": "text",
                    "text": "📖 使用說明",
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "xl",
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _help_section("👥 成員管理", [
                    "• 成員 小明 小華 阿姨 → 一次新增多位成員",
                    "• 看成員 → 查看目前所有成員",
                    "• 移除 小明 → 移除某位成員",
                ]),
                _help_section("💰 記帳", [
                    "• 記帳 → 互動式新增支出",
                    "• 快速：小明 200 午餐 → 小明付 200，全部平均分攤",
                    "• 小明 600 晚餐 小華 阿姨 → 指定分攤者",
                ]),
                _help_section("📊 查詢", [
                    "• 看帳 / 帳目 → 查看誰欠誰多少",
                    "• 歷史 → 最近的支出記錄",
                    "• 統計 → 各類別花費統計",
                ]),
                _help_section("💸 結算", [
                    "• 結算 → 計算最少轉帳方案",
                    "• 確認結算 → 封存目前帳目，重新開始",
                ]),
                _help_section("⚙️ 設定", [
                    "• 改名 我們的旅行 → 修改群組名稱",
                    "• 幣別 USD → 修改顯示幣別",
                ]),
                _help_section("💡 小撇步", [
                    "• 隨時輸入「選單」叫出按鈕介面",
                    "• 輸入「取消」離開記帳流程",
                ]),
            ],
        },
    }


def expense_added_card(expense: Dict, currency: str = "TWD") -> dict:
    """支出新增成功卡片"""
    icon = CATEGORY_ICONS.get(expense.get('category', '其他'), '📝')
    splits = expense.get('splits', [])
    return {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_SUCCESS,
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": "✅ 支出已記錄",
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "lg",
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                {
                    "type": "box",
                    "layout": "horizontal",
                    "contents": [
                        {
                            "type": "text",
                            "text": icon,
                            "size": "3xl",
                            "flex": 0,
                        },
                        {
                            "type": "box",
                            "layout": "vertical",
                            "flex": 5,
                            "margin": "md",
                            "contents": [
                                {
                                    "type": "text",
                                    "text": expense.get('description', '(無描述)'),
                                    "weight": "bold",
                                    "size": "lg",
                                    "wrap": True,
                                    "color": COLOR_TEXT,
                                },
                                {
                                    "type": "text",
                                    "text": expense.get('category', '其他'),
                                    "size": "xs",
                                    "color": COLOR_MUTED,
                                    "margin": "sm",
                                },
                            ],
                        },
                    ],
                },
                {"type": "separator", "margin": "md"},
                _kv_row("金額", f"{currency} {expense['amount']:,.0f}"),
                _kv_row("付款人", expense.get('payer_name', '')),
                _kv_row("分攤人數", f"{len(splits)} 人"),
                {"type": "separator", "margin": "md"},
                {
                    "type": "text",
                    "text": "📋 分攤明細",
                    "weight": "bold",
                    "size": "sm",
                    "color": COLOR_PRIMARY,
                    "margin": "sm",
                },
                *[_split_row(s.get('name', ''), s.get('share', 0), currency) for s in splits],
            ],
        },
        "footer": {
            "type": "box",
            "layout": "horizontal",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {
                        "type": "postback",
                        "label": "❌ 撤銷",
                        "data": f"action=delete_expense&id={expense['id']}",
                        "displayText": "撤銷這筆支出",
                    },
                },
                {
                    "type": "button",
                    "style": "primary",
                    "color": COLOR_PRIMARY,
                    "action": {
                        "type": "message",
                        "label": "📊 查看帳目",
                        "text": "看帳",
                    },
                },
            ],
        },
    }


def balance_card(group_name: str, members: List[Dict], balances: Dict, currency: str = "TWD") -> dict:
    """目前帳目卡片"""
    member_map = {m['id']: m for m in members}
    rows = []
    for mid, bal in sorted(balances.items(), key=lambda x: -x[1]):
        m = member_map.get(mid)
        if not m:
            continue
        if abs(bal) < 0.01:
            color = COLOR_MUTED
            label = "已結清"
            text = "—"
        elif bal > 0:
            color = COLOR_SUCCESS
            label = "應收"
            text = f"+{currency} {bal:,.0f}"
        else:
            color = COLOR_DANGER
            label = "應付"
            text = f"{currency} {bal:,.0f}"
        rows.append({
            "type": "box",
            "layout": "horizontal",
            "margin": "md",
            "contents": [
                {
                    "type": "text",
                    "text": m['name'],
                    "size": "md",
                    "color": COLOR_TEXT,
                    "weight": "bold",
                    "flex": 3,
                },
                {
                    "type": "text",
                    "text": label,
                    "size": "xs",
                    "color": color,
                    "align": "end",
                    "flex": 2,
                    "gravity": "center",
                },
                {
                    "type": "text",
                    "text": text,
                    "size": "md",
                    "color": color,
                    "align": "end",
                    "weight": "bold",
                    "flex": 3,
                },
            ],
        })

    if not rows:
        rows = [{
            "type": "text",
            "text": "目前還沒有任何支出記錄",
            "color": COLOR_MUTED,
            "align": "center",
            "margin": "xl",
        }]

    return {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_INFO,
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": "📊 目前帳目",
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "lg",
                },
                {
                    "type": "text",
                    "text": group_name,
                    "color": "#FFFFFF",
                    "size": "xs",
                    "margin": "sm",
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": rows,
        },
        "footer": {
            "type": "box",
            "layout": "horizontal",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": COLOR_SUCCESS,
                    "action": {
                        "type": "message",
                        "label": "💸 結算",
                        "text": "結算",
                    },
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {
                        "type": "message",
                        "label": "📜 歷史",
                        "text": "歷史",
                    },
                },
            ],
        },
    }


def settle_card(transactions: List[Dict], member_map: Dict, currency: str = "TWD") -> dict:
    """結算方案卡片"""
    if not transactions:
        return {
            "type": "bubble",
            "size": "mega",
            "header": {
                "type": "box",
                "layout": "vertical",
                "backgroundColor": COLOR_SUCCESS,
                "paddingAll": "16px",
                "contents": [{
                    "type": "text",
                    "text": "🎉 已經結清囉！",
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "lg",
                }],
            },
            "body": {
                "type": "box",
                "layout": "vertical",
                "contents": [{
                    "type": "text",
                    "text": "目前沒有人欠錢，所有人都已結清！",
                    "wrap": True,
                    "align": "center",
                    "color": COLOR_TEXT,
                    "margin": "lg",
                }],
            },
        }

    rows = []
    for t in transactions:
        from_name = member_map.get(t['from'], {}).get('name', '?')
        to_name = member_map.get(t['to'], {}).get('name', '?')
        rows.append({
            "type": "box",
            "layout": "vertical",
            "margin": "md",
            "paddingAll": "12px",
            "backgroundColor": COLOR_BG_LIGHT,
            "cornerRadius": "8px",
            "contents": [
                {
                    "type": "box",
                    "layout": "horizontal",
                    "contents": [
                        {
                            "type": "text",
                            "text": from_name,
                            "weight": "bold",
                            "color": COLOR_DANGER,
                            "size": "md",
                            "flex": 4,
                        },
                        {
                            "type": "text",
                            "text": "➜",
                            "color": COLOR_MUTED,
                            "align": "center",
                            "flex": 1,
                        },
                        {
                            "type": "text",
                            "text": to_name,
                            "weight": "bold",
                            "color": COLOR_SUCCESS,
                            "size": "md",
                            "align": "end",
                            "flex": 4,
                        },
                    ],
                },
                {
                    "type": "text",
                    "text": f"{currency} {t['amount']:,.0f}",
                    "size": "xl",
                    "weight": "bold",
                    "color": COLOR_PRIMARY,
                    "align": "center",
                    "margin": "sm",
                },
            ],
        })

    return {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_SUCCESS,
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": "💸 結算方案",
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "lg",
                },
                {
                    "type": "text",
                    "text": f"只要 {len(transactions)} 次轉帳就能結清！",
                    "color": "#FFFFFF",
                    "size": "xs",
                    "margin": "sm",
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": rows,
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                {
                    "type": "text",
                    "text": "完成轉帳後請按下方按鈕封存帳目",
                    "size": "xs",
                    "color": COLOR_MUTED,
                    "align": "center",
                },
                {
                    "type": "button",
                    "style": "primary",
                    "color": COLOR_SUCCESS,
                    "action": {
                        "type": "postback",
                        "label": "✅ 確認結算（清空帳目）",
                        "data": "action=confirm_settle",
                        "displayText": "確認結算",
                    },
                },
            ],
        },
    }


def history_card(expenses: List[Dict], currency: str = "TWD", group_name: str = "") -> dict:
    """歷史記錄卡片"""
    if not expenses:
        return text_info_card("📜 歷史紀錄", "目前還沒有任何支出記錄。", group_name)

    rows = []
    for exp in expenses[:15]:
        icon = CATEGORY_ICONS.get(exp.get('category', '其他'), '📝')
        try:
            dt = datetime.fromisoformat(exp['created_at']).strftime('%m/%d %H:%M')
        except Exception:
            dt = exp.get('created_at', '')[:16]
        rows.append({
            "type": "box",
            "layout": "horizontal",
            "margin": "md",
            "contents": [
                {
                    "type": "text",
                    "text": icon,
                    "flex": 0,
                    "size": "lg",
                },
                {
                    "type": "box",
                    "layout": "vertical",
                    "flex": 5,
                    "margin": "md",
                    "contents": [
                        {
                            "type": "text",
                            "text": exp.get('description', '(無描述)') or '(無描述)',
                            "weight": "bold",
                            "color": COLOR_TEXT,
                            "size": "sm",
                            "wrap": True,
                        },
                        {
                            "type": "text",
                            "text": f"{exp.get('payer_name', '')} 付 · {dt}",
                            "size": "xxs",
                            "color": COLOR_MUTED,
                            "margin": "sm",
                        },
                    ],
                },
                {
                    "type": "text",
                    "text": f"{currency} {exp['amount']:,.0f}",
                    "color": COLOR_PRIMARY,
                    "weight": "bold",
                    "align": "end",
                    "gravity": "center",
                    "flex": 3,
                    "size": "sm",
                },
            ],
        })
        rows.append({"type": "separator", "margin": "sm"})

    return {
        "type": "bubble",
        "size": "giga",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_SECONDARY,
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": "📜 歷史紀錄",
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "lg",
                },
                {
                    "type": "text",
                    "text": f"最近 {len(expenses[:15])} 筆支出",
                    "color": "#FFFFFF",
                    "size": "xs",
                    "margin": "sm",
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": rows,
        },
    }


def stats_card(category_stats: List[Dict], member_stats: List[Dict], total: float, currency: str = "TWD") -> dict:
    """統計報表卡片"""
    cat_rows = []
    for c in category_stats[:8]:
        icon = CATEGORY_ICONS.get(c.get('category', '其他'), '📝')
        pct = (c['total'] / total * 100) if total > 0 else 0
        cat_rows.append({
            "type": "box",
            "layout": "horizontal",
            "margin": "sm",
            "contents": [
                {
                    "type": "text",
                    "text": f"{icon} {c.get('category', '其他')}",
                    "flex": 4,
                    "size": "sm",
                    "color": COLOR_TEXT,
                },
                {
                    "type": "text",
                    "text": f"{currency} {c['total']:,.0f}",
                    "flex": 3,
                    "size": "sm",
                    "color": COLOR_TEXT,
                    "align": "end",
                    "weight": "bold",
                },
                {
                    "type": "text",
                    "text": f"{pct:.0f}%",
                    "flex": 2,
                    "size": "xs",
                    "color": COLOR_MUTED,
                    "align": "end",
                    "gravity": "center",
                },
            ],
        })

    if not cat_rows:
        cat_rows = [{
            "type": "text",
            "text": "尚無資料",
            "color": COLOR_MUTED,
            "align": "center",
        }]

    member_rows = []
    for m in member_stats:
        member_rows.append({
            "type": "box",
            "layout": "horizontal",
            "margin": "sm",
            "contents": [
                {
                    "type": "text",
                    "text": m['name'],
                    "flex": 3,
                    "size": "sm",
                    "color": COLOR_TEXT,
                    "weight": "bold",
                },
                {
                    "type": "text",
                    "text": f"付 {currency} {m['paid']:,.0f}",
                    "flex": 4,
                    "size": "xs",
                    "color": COLOR_INFO,
                    "align": "end",
                },
                {
                    "type": "text",
                    "text": f"用 {currency} {m['owed']:,.0f}",
                    "flex": 4,
                    "size": "xs",
                    "color": COLOR_WARNING,
                    "align": "end",
                },
            ],
        })

    return {
        "type": "bubble",
        "size": "giga",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_WARNING,
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": "📈 統計報表",
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "lg",
                },
                {
                    "type": "text",
                    "text": f"總支出 {currency} {total:,.0f}",
                    "color": "#FFFFFF",
                    "size": "sm",
                    "margin": "sm",
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "lg",
            "contents": [
                {
                    "type": "text",
                    "text": "🏷️ 分類統計",
                    "weight": "bold",
                    "color": COLOR_PRIMARY,
                    "size": "md",
                },
                *cat_rows,
                {"type": "separator", "margin": "lg"},
                {
                    "type": "text",
                    "text": "👤 成員統計",
                    "weight": "bold",
                    "color": COLOR_PRIMARY,
                    "size": "md",
                    "margin": "md",
                },
                *member_rows,
            ],
        },
    }


def members_card(members: List[Dict], group_name: str = "") -> dict:
    """成員列表卡片"""
    if not members:
        return text_info_card(
            "👥 成員列表",
            "目前還沒有任何成員。\n輸入「成員 小明 小華」來新增成員！",
            group_name,
        )
    rows = []
    for i, m in enumerate(members, 1):
        rows.append({
            "type": "box",
            "layout": "horizontal",
            "margin": "md",
            "contents": [
                {
                    "type": "text",
                    "text": f"{i}",
                    "flex": 0,
                    "color": COLOR_MUTED,
                    "size": "sm",
                },
                {
                    "type": "text",
                    "text": m['name'],
                    "flex": 5,
                    "margin": "md",
                    "color": COLOR_TEXT,
                    "weight": "bold",
                },
            ],
        })

    return {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_PRIMARY,
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": "👥 群組成員",
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "lg",
                },
                {
                    "type": "text",
                    "text": f"目前共 {len(members)} 位成員",
                    "color": "#FFFFFF",
                    "size": "xs",
                    "margin": "sm",
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": rows,
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                {
                    "type": "text",
                    "text": "💡 輸入「成員 名字1 名字2」可一次新增多位",
                    "size": "xxs",
                    "color": COLOR_MUTED,
                    "align": "center",
                    "wrap": True,
                },
            ],
        },
    }


def member_picker_card(title: str, subtitle: str, members: List[Dict], action: str) -> dict:
    """選擇成員的卡片（用於記帳時選付款人）"""
    buttons = []
    for m in members[:10]:
        buttons.append({
            "type": "button",
            "style": "secondary",
            "margin": "sm",
            "action": {
                "type": "postback",
                "label": m['name'],
                "data": f"action={action}&member_id={m['id']}",
                "displayText": m['name'],
            },
        })
    return {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_PRIMARY,
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": title,
                    "color": "#FFFFFF",
                    "weight": "bold",
                    "size": "lg",
                },
                {
                    "type": "text",
                    "text": subtitle,
                    "color": "#FFFFFF",
                    "size": "xs",
                    "margin": "sm",
                    "wrap": True,
                },
            ],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": buttons,
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "contents": [{
                "type": "button",
                "style": "secondary",
                "action": {
                    "type": "message",
                    "label": "取消",
                    "text": "取消",
                },
            }],
        },
    }


def category_picker_card() -> dict:
    """選擇分類的卡片"""
    categories = list(CATEGORY_ICONS.keys())
    buttons = []
    for cat in categories:
        icon = CATEGORY_ICONS[cat]
        buttons.append({
            "type": "button",
            "style": "secondary",
            "margin": "sm",
            "action": {
                "type": "postback",
                "label": f"{icon} {cat}",
                "data": f"action=set_category&category={cat}",
                "displayText": f"{icon} {cat}",
            },
        })
    return {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_PRIMARY,
            "paddingAll": "16px",
            "contents": [{
                "type": "text",
                "text": "🏷️ 選擇分類",
                "color": "#FFFFFF",
                "weight": "bold",
                "size": "lg",
            }],
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": buttons,
        },
    }


def text_info_card(title: str, message: str, subtitle: str = "") -> dict:
    """通用資訊卡片"""
    header_contents = [{
        "type": "text",
        "text": title,
        "color": "#FFFFFF",
        "weight": "bold",
        "size": "lg",
    }]
    if subtitle:
        header_contents.append({
            "type": "text",
            "text": subtitle,
            "color": "#FFFFFF",
            "size": "xs",
            "margin": "sm",
        })
    return {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": COLOR_PRIMARY,
            "paddingAll": "16px",
            "contents": header_contents,
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": [{
                "type": "text",
                "text": message,
                "wrap": True,
                "color": COLOR_TEXT,
                "margin": "md",
            }],
        },
    }


# ============= 內部小幫手 =============

def _help_row(emoji: str, text: str) -> dict:
    return {
        "type": "box",
        "layout": "baseline",
        "spacing": "sm",
        "contents": [
            {"type": "text", "text": emoji, "flex": 0, "size": "sm"},
            {
                "type": "text",
                "text": text,
                "size": "sm",
                "color": COLOR_TEXT,
                "wrap": True,
                "flex": 5,
            },
        ],
    }


def _help_section(title: str, lines: List[str]) -> dict:
    return {
        "type": "box",
        "layout": "vertical",
        "margin": "lg",
        "contents": [
            {
                "type": "text",
                "text": title,
                "weight": "bold",
                "color": COLOR_PRIMARY,
                "size": "md",
            },
            *[{
                "type": "text",
                "text": l,
                "size": "xs",
                "color": COLOR_TEXT,
                "wrap": True,
                "margin": "sm",
            } for l in lines],
        ],
    }


def _menu_button(label: str, text: str, color: str, style: str = "primary") -> dict:
    btn = {
        "type": "button",
        "style": style,
        "height": "sm",
        "action": {
            "type": "message",
            "label": label,
            "text": text,
        },
    }
    if style == "primary":
        btn["color"] = color
    return btn


def _kv_row(key: str, value: str) -> dict:
    return {
        "type": "box",
        "layout": "horizontal",
        "contents": [
            {
                "type": "text",
                "text": key,
                "size": "sm",
                "color": COLOR_MUTED,
                "flex": 2,
            },
            {
                "type": "text",
                "text": value,
                "size": "sm",
                "color": COLOR_TEXT,
                "weight": "bold",
                "flex": 5,
                "align": "end",
                "wrap": True,
            },
        ],
    }


def _split_row(name: str, share: float, currency: str) -> dict:
    return {
        "type": "box",
        "layout": "horizontal",
        "margin": "sm",
        "contents": [
            {
                "type": "text",
                "text": f"  • {name}",
                "size": "sm",
                "color": COLOR_TEXT,
                "flex": 5,
            },
            {
                "type": "text",
                "text": f"{currency} {share:,.0f}",
                "size": "sm",
                "color": COLOR_MUTED,
                "align": "end",
                "flex": 3,
            },
        ],
    }
