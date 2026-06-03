"""FinanceTracker core operations (branch 4)."""

from collections import defaultdict
from typing import Optional

from finance_tracker.budget import Budget
from finance_tracker.transaction import Transaction


class FinanceTracker:
    """Manages transactions, budgets, filtering, and reports."""

    def __init__(self, filename: str = "finance_data.json") -> None:
        self.transactions: list[Transaction] = []
        self.budgets: dict[str, Budget] = {}
        self.filename = filename

    def running_balance(self) -> float:
        balance = 0.0
        for txn in self.transactions:
            if txn.is_income():
                balance += txn.amount
            else:
                balance -= txn.amount
        return balance

    def add_transaction(
        self,
        date: str,
        amount: float,
        category: str,
        description: str,
        trans_type: str,
        warn_negative: bool = True,
    ) -> Transaction:
        txn = Transaction(date, amount, category, description, trans_type)
        projected = self.running_balance()
        if txn.is_income():
            projected += txn.amount
        else:
            projected -= txn.amount
        if warn_negative and projected < 0:
            print(
                f"[Warning] Balance would be negative: {projected:,.2f}. "
                "Transaction still recorded."
            )
        self.transactions.append(txn)
        return txn

    def filter(
        self,
        category: Optional[str] = None,
        trans_type: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> list[Transaction]:
        results = list(self.transactions)
        if category:
            results = [t for t in results if t.category == category]
        if trans_type:
            results = [t for t in results if t.trans_type == trans_type]
        if start_date:
            results = [t for t in results if t.date >= start_date]
        if end_date:
            results = [t for t in results if t.date <= end_date]
        if keyword:
            key = keyword.lower()
            results = [
                t for t in results if key in t.description.lower()
            ]
        return results

    def _transactions_in_month(self, year_month: str) -> list[Transaction]:
        return [t for t in self.transactions if t.date.startswith(year_month)]

    def monthly_summary(self, year_month: str) -> dict:
        txns = self._transactions_in_month(year_month)
        total_income = sum(t.amount for t in txns if t.is_income())
        total_expense = sum(t.amount for t in txns if t.is_expense())
        expense_by_category: dict[str, float] = defaultdict(float)
        income_by_category: dict[str, float] = defaultdict(float)
        for t in txns:
            if t.is_expense():
                expense_by_category[t.category] += t.amount
            else:
                income_by_category[t.category] += t.amount
        return {
            "month": year_month,
            "total_income": total_income,
            "total_expense": total_expense,
            "net_savings": total_income - total_expense,
            "expense_by_category": dict(expense_by_category),
            "income_by_category": dict(income_by_category),
        }

    def set_budget(self, category: str, monthly_limit: float) -> Budget:
        budget = Budget(category, monthly_limit)
        self.budgets[category] = budget
        return budget

    def _spent_in_month(self, category: str, year_month: str) -> float:
        txns = self._transactions_in_month(year_month)
        return sum(
            t.amount
            for t in txns
            if t.is_expense() and t.category == category
        )

    def budget_status(self, year_month: str) -> list[dict]:
        statuses = []
        for category, budget in self.budgets.items():
            spent = self._spent_in_month(category, year_month)
            level = budget.warning_level(spent)
            statuses.append({
                "category": category,
                "monthly_limit": budget.monthly_limit,
                "spent": spent,
                "remaining": budget.remaining(spent),
                "percentage_used": budget.percentage_used(spent),
                "is_over": budget.is_over(spent),
                "alert": level,
                "warning_at_80": level in ("warning", "over"),
            })
        return statuses
