"""
訊息處理邏輯
====================================
這裡是機器人的「大腦」，負責解析使用者輸入並做出對應的回覆。
"""

import re
from typing import Optional, List, Dict, Tuple
from urllib.parse import parse_qs

from linebot.v3.messaging import (
    ApiClient,
    MessagingApi,
    ReplyMessageRequest,
    TextMessage,
    FlexMessage,
    FlexContainer,
)

import database as db
import flex_templates as ft
from settle import minimize_transactions, split_evenly


# ============== 工具函式 ==============

def get_source_id(event) -> str:
    """取得對話來源 ID（群組、聊天室或一對一）"""
    source = event.source
    if hasattr(source, 'group_id') and source.group_id:
        return f"group:{source.group_id}"
    if hasattr(source, 'room_id') and source.room_id:
        return f"room:{source.room_id}"
    if hasattr(source, 'user_id') and source.user_id:
        return f"user:{source.user_id}"
    return "unknown"


def get_user_id(event) -> Optional[str]:
    return getattr(event.source, 'user_id', None)


def reply(configuration, reply_token: str, messages: list):
    """發送回覆訊息（支援文字 + Flex Message 混合）"""
    line_messages = []
    for m in messages:
        if isinstance(m, str):
            line_messages.append(TextMessage(text=m))
        elif isinstance(m, dict):
            # Flex Message
            alt = m.get('altText', '分帳小幫手')
            line_messages.append(FlexMessage(
                alt_text=alt,
                contents=FlexContainer.from_dict(m['contents'] if 'contents' in m else m),
            ))

    with ApiClient(configuration) as api_client:
        api = MessagingApi(api_client)
        try:
            api.reply_message(ReplyMessageRequest(
                reply_token=reply_token,
                messages=line_messages,
            ))
        except Exception as e:
            print(f"[ERROR] reply failed: {e}")


def flex_msg(contents: dict, alt: str = "分帳小幫手") -> dict:
    """包裝 Flex Message"""
    return {'altText': alt, 'contents': contents}


# ============== 主要事件處理 ==============

def handle_join(event, configuration):
    """機器人加入群組時"""
    source_id = get_source_id(event)
    db.get_or_create_group(source_id, name="我的分帳群組")
    reply(configuration, event.reply_token, [
        flex_msg(ft.welcome_card("這個群組"), "歡迎使用分帳小幫手！"),
    ])


def handle_member_joined(event, configuration):
    """有新成員加入群組（不一定要動作，這裡略過）"""
    pass


def handle_text_message(event, configuration):
    """處理文字訊息"""
    source_id = get_source_id(event)
    user_id = get_user_id(event)
    text = event.message.text.strip()

    # 取得或建立群組
    group = db.get_or_create_group(source_id)
    group_id = group['id']
    currency = group.get('currency', 'TWD') or 'TWD'

    # 檢查是否在記帳流程中
    session_key = f"{source_id}:{user_id}"
    session = db.get_session(session_key)

    # 「取消」可以中斷任何流程
    if text in ('取消', 'cancel', '結束'):
        if session:
            db.clear_session(session_key)
            reply(configuration, event.reply_token, ["已取消目前的操作 ✋"])
            return

    # 在記帳流程中，優先處理流程
    if session:
        if _handle_session(event, configuration, session, group, session_key, text):
            return

    # ----- 一般指令 -----
    cmd = text.split()[0] if text else ""

    # 選單
    if cmd in ('選單', 'menu', '功能', '/menu'):
        reply(configuration, event.reply_token, [
            flex_msg(ft.main_menu(), "分帳小幫手選單"),
        ])
        return

    # 說明
    if cmd in ('說明', 'help', '使用說明', '/help', '幫助'):
        reply(configuration, event.reply_token, [
            flex_msg(ft.help_card(), "使用說明"),
        ])
        return

    # 成員管理
    if cmd in ('成員', '加成員', '新增成員', '加入'):
        names = text.split()[1:]
        if not names:
            members = db.get_members(group_id)
            reply(configuration, event.reply_token, [
                flex_msg(ft.members_card(members, group['name'] or ""), "群組成員"),
            ])
            return
        added = []
        for n in names:
            if db.add_member(group_id, n, line_user_id=None):
                added.append(n)
        members = db.get_members(group_id)
        msg = f"✅ 已新增 {len(added)} 位成員：{', '.join(added)}" if added else "成員已存在"
        reply(configuration, event.reply_token, [
            msg,
            flex_msg(ft.members_card(members, group['name'] or ""), "群組成員"),
        ])
        return

    if cmd in ('看成員', '成員列表', '查成員'):
        members = db.get_members(group_id)
        reply(configuration, event.reply_token, [
            flex_msg(ft.members_card(members, group['name'] or ""), "群組成員"),
        ])
        return

    if cmd in ('移除', '刪成員', '刪除成員'):
        parts = text.split()
        if len(parts) < 2:
            reply(configuration, event.reply_token, ["請輸入「移除 名字」（例：移除 小明）"])
            return
        name = parts[1]
        ok = db.remove_member(group_id, name)
        if ok:
            reply(configuration, event.reply_token, [f"✅ 已移除成員：{name}"])
        else:
            reply(configuration, event.reply_token, [
                f"⚠️ 無法移除「{name}」，可能不存在或已有相關支出記錄。"
            ])
        return

    # 記帳流程
    if cmd in ('記帳', '新增', '加帳', '記一筆'):
        members = db.get_members(group_id)
        if len(members) < 1:
            reply(configuration, event.reply_token, [
                "⚠️ 還沒有成員！請先輸入「成員 小明 小華」加入成員。"
            ])
            return
        # 進入互動式記帳流程
        db.set_session(session_key, "expense:waiting_amount", {
            'step': 'amount',
        })
        reply(configuration, event.reply_token, [
            "💰 請輸入金額和描述，例如：\n「1500 晚餐」或「200 計程車」\n\n（隨時輸入「取消」結束）"
        ])
        return

    # 看帳
    if cmd in ('看帳', '帳目', '帳', '查帳', '餘額'):
        members = db.get_members(group_id)
        balances = db.get_balances(group_id)
        reply(configuration, event.reply_token, [
            flex_msg(
                ft.balance_card(group['name'] or "", members, balances, currency),
                "目前帳目"
            ),
        ])
        return

    # 結算
    if cmd in ('結算', '結帳', 'settle'):
        members = db.get_members(group_id)
        balances = db.get_balances(group_id)
        transactions = minimize_transactions(balances)
        member_map = {m['id']: m for m in members}
        reply(configuration, event.reply_token, [
            flex_msg(
                ft.settle_card(transactions, member_map, currency),
                "結算方案"
            ),
        ])
        return

    # 歷史
    if cmd in ('歷史', '紀錄', '記錄', 'history'):
        expenses = db.get_expenses(group_id, limit=15)
        reply(configuration, event.reply_token, [
            flex_msg(
                ft.history_card(expenses, currency, group['name'] or ""),
                "歷史紀錄"
            ),
        ])
        return

    # 統計
    if cmd in ('統計', '報表', 'stats'):
        cat_stats = db.get_category_summary(group_id)
        member_stats = db.get_member_summary(group_id)
        total = sum(c['total'] for c in cat_stats) if cat_stats else 0
        reply(configuration, event.reply_token, [
            flex_msg(
                ft.stats_card(cat_stats, member_stats, total, currency),
                "統計報表"
            ),
        ])
        return

    # 設定 - 改名
    if cmd in ('改名', '群組名', '改群組名'):
        parts = text.split(maxsplit=1)
        if len(parts) < 2:
            reply(configuration, event.reply_token, ["請輸入「改名 新名稱」"])
            return
        new_name = parts[1]
        db.update_group_name(source_id, new_name)
        reply(configuration, event.reply_token, [f"✅ 群組已改名為：{new_name}"])
        return

    # 設定 - 幣別
    if cmd in ('幣別', '貨幣', '改幣別'):
        parts = text.split()
        if len(parts) < 2:
            reply(configuration, event.reply_token, [
                "請輸入「幣別 TWD」（支援 TWD, USD, JPY, EUR, CNY, KRW 等）"
            ])
            return
        cur = parts[1].upper()
        db.update_group_currency(source_id, cur)
        reply(configuration, event.reply_token, [f"✅ 幣別已設為：{cur}"])
        return

    # 設定選單
    if cmd in ('設定', 'settings', '/settings'):
        reply(configuration, event.reply_token, [
            f"⚙️ 目前設定\n\n群組名稱：{group['name']}\n幣別：{currency}\n\n"
            "可使用以下指令修改：\n"
            "• 改名 新名稱\n"
            "• 幣別 USD\n"
        ])
        return

    # 嘗試解析「快速記帳」格式：成員名 金額 描述 [分攤者...]
    parsed = _try_parse_quick_expense(text, group_id)
    if parsed:
        _create_expense_from_parsed(event, configuration, group, parsed)
        return

    # 預設回覆 - 不認識的指令
    if not session:
        # 簡短提示，避免太多訊息
        reply(configuration, event.reply_token, [
            "🤔 不太懂你的意思耶～\n輸入「選單」看看我能做什麼吧！"
        ])


def handle_postback(event, configuration):
    """處理按鈕點擊"""
    source_id = get_source_id(event)
    user_id = get_user_id(event)
    data = parse_qs(event.postback.data)
    action = data.get('action', [''])[0]

    group = db.get_or_create_group(source_id)
    group_id = group['id']
    currency = group.get('currency', 'TWD') or 'TWD'
    session_key = f"{source_id}:{user_id}"

    if action == 'delete_expense':
        expense_id = int(data.get('id', ['0'])[0])
        if db.delete_expense(expense_id):
            reply(configuration, event.reply_token, ["✅ 已撤銷該筆支出。"])
        else:
            reply(configuration, event.reply_token, ["⚠️ 找不到該筆支出。"])
        return

    if action == 'confirm_settle':
        members = db.get_members(group_id)
        balances = db.get_balances(group_id)
        transactions = minimize_transactions(balances)
        member_map = {m['id']: m for m in members}
        # 產生簡要文字摘要
        if transactions:
            summary_lines = [
                f"{member_map.get(t['from'],{}).get('name','?')} → "
                f"{member_map.get(t['to'],{}).get('name','?')}: "
                f"{currency} {t['amount']:,.0f}"
                for t in transactions
            ]
            summary = "\n".join(summary_lines)
        else:
            summary = "無轉帳"
        db.settle_group(group_id, summary)
        reply(configuration, event.reply_token, [
            "✅ 已完成結算！所有支出已封存，可以重新開始記帳了 🎉"
        ])
        return

    # 記帳流程：選付款人
    if action == 'pick_payer':
        member_id = int(data.get('member_id', ['0'])[0])
        session = db.get_session(session_key)
        if not session:
            reply(configuration, event.reply_token, ["⚠️ 流程已過期，請重新輸入「記帳」"])
            return
        ses_data = session['data']
        ses_data['payer_id'] = member_id
        # 進入下一步：選分攤者
        members = db.get_members(group_id)
        ses_data['split_candidates'] = [m['id'] for m in members]
        ses_data['selected_splits'] = [m['id'] for m in members]  # 預設全選
        db.set_session(session_key, "expense:waiting_splits", ses_data)
        member_map = {m['id']: m for m in members}
        payer_name = member_map.get(member_id, {}).get('name', '?')
        reply(configuration, event.reply_token, [
            f"付款人：{payer_name} ✅\n\n"
            "📋 預設由全員平均分攤。\n"
            "如果只有部分人分攤，請輸入：\n「分攤 小明 小華」\n\n"
            "或直接輸入「全部」、「確認」使用預設。",
        ])
        return

    if action == 'set_category':
        category = data.get('category', ['其他'])[0]
        session = db.get_session(session_key)
        if not session:
            reply(configuration, event.reply_token, ["⚠️ 流程已過期"])
            return
        ses_data = session['data']
        ses_data['category'] = category
        # 完成記帳
        _finalize_expense(event, configuration, group, ses_data, session_key)
        return


# ============== 互動式記帳流程 ==============

def _handle_session(event, configuration, session, group, session_key, text) -> bool:
    """
    處理記帳流程中的訊息。
    回傳 True 表示已處理。
    """
    state = session['state']
    data = session['data']
    group_id = group['id']

    if state == "expense:waiting_amount":
        # 解析金額和描述
        m = re.match(r'^\s*(\d+(?:\.\d+)?)\s*(.*)$', text)
        if not m:
            reply(configuration, event.reply_token, [
                "格式不對～請輸入：「金額 描述」\n例如：1500 晚餐"
            ])
            return True
        amount = float(m.group(1))
        description = m.group(2).strip() or "(無描述)"
        data['amount'] = amount
        data['description'] = description

        members = db.get_members(group_id)
        if len(members) == 1:
            # 只有一人，直接設為付款人
            data['payer_id'] = members[0]['id']
            data['split_candidates'] = [members[0]['id']]
            data['selected_splits'] = [members[0]['id']]
            db.set_session(session_key, "expense:waiting_category", data)
            reply(configuration, event.reply_token, [
                flex_msg(ft.category_picker_card(), "選擇分類")
            ])
        else:
            db.set_session(session_key, "expense:waiting_payer", data)
            reply(configuration, event.reply_token, [
                flex_msg(
                    ft.member_picker_card(
                        "👤 誰付的錢？",
                        f"{description} - {amount:,.0f}",
                        members,
                        "pick_payer"
                    ),
                    "選擇付款人"
                ),
            ])
        return True

    if state == "expense:waiting_splits":
        members = db.get_members(group_id)
        member_map = {m['name']: m for m in members}

        if text in ('全部', '全員', '確認', '預設'):
            data['selected_splits'] = [m['id'] for m in members]
            db.set_session(session_key, "expense:waiting_category", data)
            reply(configuration, event.reply_token, [
                flex_msg(ft.category_picker_card(), "選擇分類")
            ])
            return True

        if text.startswith('分攤'):
            names = text.split()[1:]
            if not names:
                reply(configuration, event.reply_token, [
                    "請輸入「分攤 名字1 名字2」"
                ])
                return True
            ids = []
            unknown = []
            for n in names:
                if n in member_map:
                    ids.append(member_map[n]['id'])
                else:
                    unknown.append(n)
            if unknown:
                reply(configuration, event.reply_token, [
                    f"⚠️ 找不到成員：{', '.join(unknown)}\n"
                    "請先用「成員 名字」新增，或檢查名字。"
                ])
                return True
            data['selected_splits'] = ids
            db.set_session(session_key, "expense:waiting_category", data)
            reply(configuration, event.reply_token, [
                flex_msg(ft.category_picker_card(), "選擇分類")
            ])
            return True

        # 沒理解，提示
        reply(configuration, event.reply_token, [
            "請選擇分攤方式：\n• 「全部」→ 全員平均分攤\n• 「分攤 小明 小華」→ 指定分攤者"
        ])
        return True

    if state == "expense:waiting_category":
        # 使用者直接輸入分類名稱也可以
        if text in ft.CATEGORY_ICONS:
            data['category'] = text
            _finalize_expense(event, configuration, group, data, session_key)
            return True
        # 提示用按鈕
        reply(configuration, event.reply_token, [
            flex_msg(ft.category_picker_card(), "選擇分類")
        ])
        return True

    return False


def _finalize_expense(event, configuration, group, data, session_key):
    """完成支出記錄"""
    group_id = group['id']
    currency = group.get('currency', 'TWD') or 'TWD'
    amount = data['amount']
    description = data.get('description', '')
    payer_id = data['payer_id']
    split_ids = data.get('selected_splits', [])
    category = data.get('category', '其他')

    if not split_ids:
        members = db.get_members(group_id)
        split_ids = [m['id'] for m in members]

    shares = split_evenly(amount, len(split_ids))
    splits = [{'member_id': mid, 'share': s} for mid, s in zip(split_ids, shares)]

    expense_id = db.add_expense(
        group_id=group_id,
        payer_id=payer_id,
        amount=amount,
        description=description,
        category=category,
        splits=splits,
    )

    db.clear_session(session_key)

    expense = db.get_expense(expense_id)
    reply(configuration, event.reply_token, [
        flex_msg(ft.expense_added_card(expense, currency), "支出已記錄"),
    ])


# ============== 快速記帳語法解析 ==============

def _try_parse_quick_expense(text: str, group_id: int) -> Optional[Dict]:
    """
    嘗試解析快速記帳格式：
      小明 200 午餐
      小明 600 晚餐 小華 阿姨
    回傳 dict 或 None
    """
    parts = text.split()
    if len(parts) < 2:
        return None

    members = db.get_members(group_id)
    if not members:
        return None
    member_map = {m['name']: m for m in members}

    # 第一個 token 必須是成員
    if parts[0] not in member_map:
        return None
    payer = member_map[parts[0]]

    # 第二個 token 必須是金額
    try:
        amount = float(parts[1])
    except ValueError:
        return None

    # 第三個之後：描述 + 分攤者
    description_parts = []
    split_names = []
    for tok in parts[2:]:
        if tok in member_map:
            split_names.append(tok)
        else:
            if not split_names:  # 還沒看到成員，當作描述
                description_parts.append(tok)
            else:  # 看到成員後又看到非成員，當作描述繼續
                description_parts.append(tok)
    description = ' '.join(description_parts) or '(無描述)'

    if split_names:
        split_ids = [member_map[n]['id'] for n in split_names]
    else:
        split_ids = [m['id'] for m in members]  # 預設全員

    return {
        'amount': amount,
        'description': description,
        'payer_id': payer['id'],
        'split_ids': split_ids,
        'category': '其他',
    }


def _create_expense_from_parsed(event, configuration, group, parsed):
    """從快速記帳語法建立支出"""
    group_id = group['id']
    currency = group.get('currency', 'TWD') or 'TWD'
    shares = split_evenly(parsed['amount'], len(parsed['split_ids']))
    splits = [
        {'member_id': mid, 'share': s}
        for mid, s in zip(parsed['split_ids'], shares)
    ]
    expense_id = db.add_expense(
        group_id=group_id,
        payer_id=parsed['payer_id'],
        amount=parsed['amount'],
        description=parsed['description'],
        category=parsed['category'],
        splits=splits,
    )
    expense = db.get_expense(expense_id)
    reply(configuration, event.reply_token, [
        flex_msg(ft.expense_added_card(expense, currency), "支出已記錄"),
    ])
