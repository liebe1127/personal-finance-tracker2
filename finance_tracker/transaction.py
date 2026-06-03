"""Transaction model and validation helpers."""

from datetime import datetime

from finance_tracker.constants import (
    ALL_EXPENSE_CATEGORIES,
    ALL_INCOME_CATEGORIES,
    EXPENSE_CATEGORIES,
    INCOME_CATEGORIES,
)
from finance_tracker.exceptions import FinanceError


def validate_date(date_str: str) -> str:
    """Validate YYYY-MM-DD date string."""
    if not isinstance(date_str, str):
        raise FinanceError("Date must be a string in YYYY-MM-DD format.")
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError as exc:
        raise FinanceError(
            f"Invalid date '{date_str}'. Use YYYY-MM-DD format."
        ) from exc
    return date_str


def validate_amount(amount: float) -> float:
    """Validate positive amount."""
    try:
        value = float(amount)
    except (TypeError, ValueError) as exc:
        raise FinanceError("Amount must be a positive number.") from exc
    if value <= 0:
        raise FinanceError("Amount must be greater than zero.")
    return value


def validate_trans_type(trans_type: str) -> str:
    """Validate transaction type is income or expense."""
    if trans_type not in ("income", "expense"):
        raise FinanceError(
            "Transaction type must be 'income' or 'expense'."
        )
    return trans_type


def validate_category(category: str, trans_type: str) -> str:
    """Validate category matches transaction type."""
    if trans_type == "income":
        allowed = ALL_INCOME_CATEGORIES
        names = ", ".join(INCOME_CATEGORIES)
    else:
        allowed = ALL_EXPENSE_CATEGORIES
        names = ", ".join(EXPENSE_CATEGORIES)
    if category not in allowed:
        raise FinanceError(
            f"Invalid category '{category}' for {trans_type}. "
            f"Allowed: {names}"
        )
    return category


class Transaction:
    """Represents a single income or expense transaction."""

    def __init__(
        self,
        date: str,
        amount: float,
        category: str,
        description: str,
        trans_type: str,
    ) -> None:
        self.date = validate_date(date)
        self.amount = validate_amount(amount)
        self.trans_type = validate_trans_type(trans_type)
        self.category = validate_category(category, self.trans_type)
        self.description = str(description).strip()

    def is_expense(self) -> bool:
        return self.trans_type == "expense"

    def is_income(self) -> bool:
        return self.trans_type == "income"

    def to_dict(self) -> dict:
        return {
            "date": self.date,
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "trans_type": self.trans_type,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        return cls(
            date=data["date"],
            amount=data["amount"],
            category=data["category"],
            description=data.get("description", ""),
            trans_type=data["trans_type"],
        )

    def __str__(self) -> str:
        sign = "+" if self.is_income() else "-"
        return (
            f"{self.date} | {sign}{self.amount:,.2f} | "
            f"{self.category} | {self.description} ({self.trans_type})"
        )
