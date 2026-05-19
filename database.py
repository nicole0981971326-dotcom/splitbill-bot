"""
資料庫模組
====================================
使用 SQLite 儲存所有資料（群組、成員、支出、分攤）
SQLite 是檔案型資料庫，不需要額外安裝伺服器。
"""

import sqlite3
import json
import os
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

DB_PATH = os.getenv('DB_PATH', 'splitbill.db')


@contextmanager
def get_db():
    """資料庫連線管理（自動 commit / close）"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """建立資料表（第一次執行時用）"""
    with get_db() as conn:
        c = conn.cursor()

        # 群組（LINE 群組或一對一聊天）
        c.execute('''
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                line_id TEXT UNIQUE NOT NULL,
                name TEXT,
                currency TEXT DEFAULT 'TWD',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 成員
        c.execute('''
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER NOT NULL,
                line_user_id TEXT,
                name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(group_id, name),
                FOREIGN KEY(group_id) REFERENCES groups(id) ON DELETE CASCADE
            )
        ''')

        # 支出記錄
        c.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER NOT NULL,
                payer_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                category TEXT DEFAULT '其他',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(group_id) REFERENCES groups(id) ON DELETE CASCADE,
                FOREIGN KEY(payer_id) REFERENCES members(id)
            )
        ''')

        # 分攤明細
        c.execute('''
            CREATE TABLE IF NOT EXISTS splits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_id INTEGER NOT NULL,
                member_id INTEGER NOT NULL,
                share REAL NOT NULL,
                FOREIGN KEY(expense_id) REFERENCES expenses(id) ON DELETE CASCADE,
                FOREIGN KEY(member_id) REFERENCES members(id)
            )
        ''')

        # 對話狀態（記錄使用者目前在做什麼）
        c.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                key TEXT PRIMARY KEY,
                state TEXT,
                data TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 結算記錄（封存已結帳的支出）
        c.execute('''
            CREATE TABLE IF NOT EXISTS settlements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER NOT NULL,
                summary TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(group_id) REFERENCES groups(id) ON DELETE CASCADE
            )
        ''')


# ============== 群組 ==============

def get_or_create_group(line_id: str, name: str = None) -> Dict:
    with get_db() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM groups WHERE line_id = ?", (line_id,))
        row = c.fetchone()
        if row:
            return dict(row)
        c.execute(
            "INSERT INTO groups (line_id, name) VALUES (?, ?)",
            (line_id, name or '我的分帳群組')
        )
        c.execute("SELECT * FROM groups WHERE id = ?", (c.lastrowid,))
        return dict(c.fetchone())


def update_group_name(line_id: str, name: str):
    with get_db() as conn:
        conn.execute(
            "UPDATE groups SET name = ? WHERE line_id = ?",
            (name, line_id)
        )


def update_group_currency(line_id: str, currency: str):
    with get_db() as conn:
        conn.execute(
            "UPDATE groups SET currency = ? WHERE line_id = ?",
            (currency, line_id)
        )


# ============== 成員 ==============

def add_member(group_id: int, name: str, line_user_id: str = None) -> Optional[int]:
    """新增成員，回傳成員 ID。若已存在則回傳現有 ID。"""
    with get_db() as conn:
        c = conn.cursor()
        try:
            c.execute(
                "INSERT INTO members (group_id, name, line_user_id) VALUES (?, ?, ?)",
                (group_id, name, line_user_id)
            )
            return c.lastrowid
        except sqlite3.IntegrityError:
            c.execute(
                "SELECT id FROM members WHERE group_id = ? AND name = ?",
                (group_id, name)
            )
            row = c.fetchone()
            return row['id'] if row else None


def get_members(group_id: int) -> List[Dict]:
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT * FROM members WHERE group_id = ? ORDER BY id",
            (group_id,)
        )
        return [dict(r) for r in c.fetchall()]


def get_member_by_name(group_id: int, name: str) -> Optional[Dict]:
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT * FROM members WHERE group_id = ? AND name = ?",
            (group_id, name)
        )
        row = c.fetchone()
        return dict(row) if row else None


def remove_member(group_id: int, name: str) -> bool:
    """移除成員（如果該成員沒有任何支出或分攤紀錄）"""
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT id FROM members WHERE group_id = ? AND name = ?",
            (group_id, name)
        )
        row = c.fetchone()
        if not row:
            return False
        member_id = row['id']
        # 檢查是否有相關紀錄
        c.execute(
            "SELECT COUNT(*) as cnt FROM expenses WHERE payer_id = ?",
            (member_id,)
        )
        if c.fetchone()['cnt'] > 0:
            return False
        c.execute(
            "SELECT COUNT(*) as cnt FROM splits WHERE member_id = ?",
            (member_id,)
        )
        if c.fetchone()['cnt'] > 0:
            return False
        c.execute("DELETE FROM members WHERE id = ?", (member_id,))
        return True


# ============== 支出 ==============

def add_expense(
    group_id: int,
    payer_id: int,
    amount: float,
    description: str,
    category: str,
    splits: List[Dict[str, Any]],
) -> int:
    """
    新增一筆支出。
    splits 格式: [{"member_id": 1, "share": 100.0}, ...]
    """
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            """INSERT INTO expenses
               (group_id, payer_id, amount, description, category)
               VALUES (?, ?, ?, ?, ?)""",
            (group_id, payer_id, amount, description, category)
        )
        expense_id = c.lastrowid
        for s in splits:
            c.execute(
                "INSERT INTO splits (expense_id, member_id, share) VALUES (?, ?, ?)",
                (expense_id, s['member_id'], s['share'])
            )
        return expense_id


def get_expenses(group_id: int, limit: int = 50) -> List[Dict]:
    """取得未結算的支出（含付款人姓名）"""
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            """SELECT e.*, m.name AS payer_name
               FROM expenses e
               JOIN members m ON e.payer_id = m.id
               WHERE e.group_id = ?
               ORDER BY e.created_at DESC
               LIMIT ?""",
            (group_id, limit)
        )
        expenses = [dict(r) for r in c.fetchall()]
        # 附上分攤明細
        for exp in expenses:
            c.execute(
                """SELECT s.*, m.name FROM splits s
                   JOIN members m ON s.member_id = m.id
                   WHERE s.expense_id = ?""",
                (exp['id'],)
            )
            exp['splits'] = [dict(r) for r in c.fetchall()]
        return expenses


def get_expense(expense_id: int) -> Optional[Dict]:
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            """SELECT e.*, m.name AS payer_name
               FROM expenses e
               JOIN members m ON e.payer_id = m.id
               WHERE e.id = ?""",
            (expense_id,)
        )
        row = c.fetchone()
        if not row:
            return None
        exp = dict(row)
        c.execute(
            """SELECT s.*, m.name FROM splits s
               JOIN members m ON s.member_id = m.id
               WHERE s.expense_id = ?""",
            (expense_id,)
        )
        exp['splits'] = [dict(r) for r in c.fetchall()]
        return exp


def delete_expense(expense_id: int) -> bool:
    with get_db() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return c.rowcount > 0


def get_balances(group_id: int) -> Dict[int, float]:
    """
    計算每位成員的淨額：
    > 0 表示應收（別人欠他）
    < 0 表示應付（他欠別人）
    """
    balances: Dict[int, float] = {}
    members = get_members(group_id)
    for m in members:
        balances[m['id']] = 0.0

    with get_db() as conn:
        c = conn.cursor()
        # 付款人加錢
        c.execute(
            "SELECT payer_id, SUM(amount) AS total FROM expenses WHERE group_id = ? GROUP BY payer_id",
            (group_id,)
        )
        for r in c.fetchall():
            balances[r['payer_id']] = balances.get(r['payer_id'], 0) + r['total']
        # 分攤的人扣錢
        c.execute(
            """SELECT s.member_id, SUM(s.share) AS total
               FROM splits s
               JOIN expenses e ON s.expense_id = e.id
               WHERE e.group_id = ?
               GROUP BY s.member_id""",
            (group_id,)
        )
        for r in c.fetchall():
            balances[r['member_id']] = balances.get(r['member_id'], 0) - r['total']

    # 四捨五入避免浮點數誤差
    return {k: round(v, 2) for k, v in balances.items()}


def get_category_summary(group_id: int) -> List[Dict]:
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            """SELECT category, COUNT(*) AS count, SUM(amount) AS total
               FROM expenses
               WHERE group_id = ?
               GROUP BY category
               ORDER BY total DESC""",
            (group_id,)
        )
        return [dict(r) for r in c.fetchall()]


def get_member_summary(group_id: int) -> List[Dict]:
    """每位成員付了多少、分攤了多少"""
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            """SELECT m.id, m.name,
                      COALESCE(SUM(e.amount), 0) AS paid
               FROM members m
               LEFT JOIN expenses e ON e.payer_id = m.id
               WHERE m.group_id = ?
               GROUP BY m.id""",
            (group_id,)
        )
        paid_map = {r['id']: dict(r) for r in c.fetchall()}

        c.execute(
            """SELECT m.id, COALESCE(SUM(s.share), 0) AS owed
               FROM members m
               LEFT JOIN splits s ON s.member_id = m.id
               LEFT JOIN expenses e ON s.expense_id = e.id AND e.group_id = m.group_id
               WHERE m.group_id = ?
               GROUP BY m.id""",
            (group_id,)
        )
        result = []
        for r in c.fetchall():
            mid = r['id']
            base = paid_map.get(mid, {})
            result.append({
                'id': mid,
                'name': base.get('name', ''),
                'paid': base.get('paid', 0) or 0,
                'owed': r['owed'] or 0,
            })
        return result


# ============== 結算 ==============

def settle_group(group_id: int, summary: str):
    """結算 - 將目前所有支出封存（清空）"""
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            "INSERT INTO settlements (group_id, summary) VALUES (?, ?)",
            (group_id, summary)
        )
        # 清除支出（保留成員）
        c.execute("DELETE FROM expenses WHERE group_id = ?", (group_id,))


def get_settlements(group_id: int, limit: int = 10) -> List[Dict]:
    with get_db() as conn:
        c = conn.cursor()
        c.execute(
            """SELECT * FROM settlements
               WHERE group_id = ?
               ORDER BY created_at DESC
               LIMIT ?""",
            (group_id, limit)
        )
        return [dict(r) for r in c.fetchall()]


# ============== 對話狀態 ==============

def set_session(key: str, state: str, data: dict = None):
    with get_db() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO sessions (key, state, data, updated_at)
               VALUES (?, ?, ?, CURRENT_TIMESTAMP)""",
            (key, state, json.dumps(data or {}, ensure_ascii=False))
        )


def get_session(key: str) -> Optional[Dict]:
    with get_db() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM sessions WHERE key = ?", (key,))
        row = c.fetchone()
        if not row:
            return None
        # 過期清理（30 分鐘）
        try:
            updated = datetime.fromisoformat(row['updated_at'])
            if datetime.now() - updated > timedelta(minutes=30):
                clear_session(key)
                return None
        except Exception:
            pass
        return {
            'state': row['state'],
            'data': json.loads(row['data']) if row['data'] else {},
        }


def clear_session(key: str):
    with get_db() as conn:
        conn.execute("DELETE FROM sessions WHERE key = ?", (key,))
