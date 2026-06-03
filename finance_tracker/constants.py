"""Category constants for income and expense transactions."""

INCOME_CATEGORIES = [
    "Salary",
    "Allowance",
    "Scholarship",
    "Gift",
    "Other",
]

EXPENSE_CATEGORIES = [
    "Food",
    "Transport",
    "Housing",
    "Entertainment",
    "Health",
    "Education",
    "Other",
]

ALL_EXPENSE_CATEGORIES = set(EXPENSE_CATEGORIES)
ALL_INCOME_CATEGORIES = set(INCOME_CATEGORIES)
