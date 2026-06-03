"""Core finance tracker: transactions, budgets, reports, persistence."""

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Optional

from finance_tracker.budget import Budget
from finance_tracker.exceptions import FinanceError
from finance_tracker.transaction import Transaction


class FinanceTracker:
    """Manages transactions, budgets, filtering, and file I/O."""

    def __init__(self, filename: str = "finance_data.json") -> None:
        self.transactions: list[Transaction] = []
        self.budgets: dict[str, Budget] = {}
        self.filename = filename
        self.savings_goal: float = 0.0

    def running_balance(self) -> float:
        """Calculate current balance from all transactions."""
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
        """Add a transaction; warn if balance would go negative."""
        txn = Transaction(date, amount, category, description, trans_type)
        projected = self.running_balance()
        if txn.is_income():
            projected += txn.amount
        else:
            projected -= txn.amount
        if warn_negative and projected < 0:
            print(
                f"[FinanceError Warning] Balance would be negative: "
                f"{projected:,.2f}. Transaction still recorded."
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
        """Filter transactions by category, type, date range, or keyword."""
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
        """Return transactions whose date starts with YYYY-MM."""
        return [t for t in self.transactions if t.date.startswith(year_month)]

    def monthly_summary(self, year_month: str) -> dict:
        """
        Summarize a month: total income, expense, net savings, by category.

        year_month format: YYYY-MM
        """
        txns = self._transactions_in_month(year_month)
        total_income = sum(t.amount for t in txns if t.is_income())
        total_expense = sum(t.amount for t in txns if t.is_expense())
        net_savings = total_income - total_expense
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
            "net_savings": net_savings,
            "expense_by_category": dict(expense_by_category),
            "income_by_category": dict(income_by_category),
        }

    def monthly_comparison(self, year_month: str) -> dict:
        """Compare current month expenses vs previous month (bonus)."""
        parts = year_month.split("-")
        if len(parts) != 2:
            raise FinanceError("Month must be in YYYY-MM format.")
        year, month = int(parts[0]), int(parts[1])
        if month == 1:
            prev = f"{year - 1}-12"
        else:
            prev = f"{year}-{month - 1:02d}"
        current = self.monthly_summary(year_month)
        previous = self.monthly_summary(prev)
        diff = current["total_expense"] - previous["total_expense"]
        pct = 0.0
        if previous["total_expense"] > 0:
            pct = (diff / previous["total_expense"]) * 100
        return {
            "current_month": year_month,
            "previous_month": prev,
            "current_expense": current["total_expense"],
            "previous_expense": previous["total_expense"],
            "difference": diff,
            "percent_change": pct,
        }

    def set_budget(self, category: str, monthly_limit: float) -> Budget:
        """Set or update monthly budget for an expense category."""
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
        """Return budget usage with 80% warning and 100% over flags."""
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

    def savings_goal_progress(self, year_month: str) -> dict:
        """Track savings goal achievement for the month (bonus)."""
        summary = self.monthly_summary(year_month)
        net = summary["net_savings"]
        target = self.savings_goal
        pct = (net / target * 100) if target > 0 else 0.0
        return {
            "month": year_month,
            "goal": target,
            "actual_net_savings": net,
            "achievement_percent": pct,
            "met": net >= target if target > 0 else False,
        }

    def export_csv(self, filepath: str) -> None:
        """Export all transactions to a CSV file."""
        path = Path(filepath)
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "date",
                    "amount",
                    "category",
                    "description",
                    "trans_type",
                ],
            )
            writer.writeheader()
            for txn in self.transactions:
                writer.writerow(txn.to_dict())

    def save(self, filepath: Optional[str] = None) -> None:
        """Persist transactions, budgets, and settings to JSON."""
        path = filepath or self.filename
        data = {
            "transactions": [t.to_dict() for t in self.transactions],
            "budgets": {
                cat: {"category": b.category, "monthly_limit": b.monthly_limit}
                for cat, b in self.budgets.items()
            },
            "savings_goal": self.savings_goal,
            "filename": self.filename,
        }
        with Path(path).open("w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)

    def load(self, filepath: Optional[str] = None) -> None:
        """Load transactions, budgets, and settings from JSON."""
        path = Path(filepath or self.filename)
        if not path.exists():
            raise FinanceError(f"File not found: {path}")
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        self.transactions = [
            Transaction.from_dict(item) for item in data.get("transactions", [])
        ]
        self.budgets = {}
        for cat, info in data.get("budgets", {}).items():
            self.budgets[cat] = Budget(
                info["category"],
                info["monthly_limit"],
            )
        self.savings_goal = float(data.get("savings_goal", 0.0))
        if "filename" in data:
            self.filename = data["filename"]
