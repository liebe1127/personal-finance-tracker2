"""FinanceTracker - search and filter (branch 3)."""

from typing import Optional

from finance_tracker.transaction import Transaction


class FinanceTracker:
    """Manages transactions with filtering capabilities."""

    def __init__(self, filename: str = "finance_data.json") -> None:
        self.transactions: list[Transaction] = []
        self.budgets: dict = {}
        self.filename = filename

    def filter(
        self,
        category: Optional[str] = None,
        trans_type: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> list[Transaction]:
        """Filter by category, type, date range, or description keyword."""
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
