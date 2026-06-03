"""Budget model and alert thresholds."""

from finance_tracker.constants import ALL_EXPENSE_CATEGORIES
from finance_tracker.exceptions import FinanceError

WARNING_THRESHOLD = 0.80


class Budget:
    """Monthly spending limit for an expense category."""

    def __init__(self, category: str, monthly_limit: float) -> None:
        if category not in ALL_EXPENSE_CATEGORIES:
            raise FinanceError(
                f"Budget category must be an expense category. "
                f"Got: {category}"
            )
        limit = float(monthly_limit)
        if limit <= 0:
            raise FinanceError("Monthly limit must be greater than zero.")
        self.category = category
        self.monthly_limit = limit

    def remaining(self, spent: float) -> float:
        return self.monthly_limit - spent

    def percentage_used(self, spent: float) -> float:
        if self.monthly_limit == 0:
            return 0.0
        return (spent / self.monthly_limit) * 100

    def is_over(self, spent: float) -> bool:
        return spent > self.monthly_limit

    def warning_level(self, spent: float) -> str:
        """Return alert status: ok, warning (>=80%), over (>100%)."""
        ratio = spent / self.monthly_limit
        if ratio > 1.0:
            return "over"
        if ratio >= WARNING_THRESHOLD:
            return "warning"
        return "ok"

    def __str__(self) -> str:
        return f"Budget({self.category}: {self.monthly_limit:,.2f}/month)"
