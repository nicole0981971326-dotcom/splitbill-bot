"""
結算演算法
====================================
計算「最少轉帳次數」的結算方案。

例如：
  小明付了 1000，小華付了 0，三人平分。
  -> 小華應該轉 333 給小明（1 次轉帳）
  比起每筆支出獨立結算，這個演算法可以大幅減少轉帳次數。
"""

from typing import Dict, List


def minimize_transactions(balances: Dict[int, float]) -> List[Dict]:
    """
    使用貪婪演算法計算最少轉帳次數。

    輸入: {member_id: net_balance}
        net_balance > 0 表示應收
        net_balance < 0 表示應付
    輸出: [{"from": member_id, "to": member_id, "amount": float}, ...]
    """
    # 過濾掉接近 0 的（避免浮點數誤差）
    eps = 0.01
    creditors = []  # 應收的人 (id, amount)
    debtors = []    # 應付的人 (id, amount)

    for mid, bal in balances.items():
        if bal > eps:
            creditors.append([mid, bal])
        elif bal < -eps:
            debtors.append([mid, -bal])  # 轉成正數

    # 由大到小排序，貪婪配對
    creditors.sort(key=lambda x: -x[1])
    debtors.sort(key=lambda x: -x[1])

    transactions = []
    i, j = 0, 0
    while i < len(debtors) and j < len(creditors):
        debtor_id, debt = debtors[i]
        creditor_id, credit = creditors[j]
        amount = min(debt, credit)

        transactions.append({
            'from': debtor_id,
            'to': creditor_id,
            'amount': round(amount, 2),
        })

        debtors[i][1] -= amount
        creditors[j][1] -= amount

        if debtors[i][1] < eps:
            i += 1
        if creditors[j][1] < eps:
            j += 1

    return transactions


def split_evenly(amount: float, num_people: int) -> List[float]:
    """
    平均分攤金額（處理小數點，最後一人補差額避免少算）
    """
    if num_people <= 0:
        return []
    per_person = round(amount / num_people, 2)
    shares = [per_person] * num_people
    diff = round(amount - sum(shares), 2)
    if abs(diff) > 0.001:
        shares[-1] = round(shares[-1] + diff, 2)
    return shares
