"""Functional tests for Personal Finance Tracker."""

import json
import tempfile
import unittest
from pathlib import Path

from finance_tracker.budget import Budget, WARNING_THRESHOLD
from finance_tracker.exceptions import FinanceError
from finance_tracker.finance_tracker import FinanceTracker
from finance_tracker.transaction import Transaction, validate_date


class TestTransaction(unittest.TestCase):
    def test_income_transaction(self):
        txn = Transaction(
            "2025-06-01", 3000.0, "Salary", "June pay", "income"
        )
        self.assertTrue(txn.is_income())
        self.assertFalse(txn.is_expense())
        d = txn.to_dict()
        restored = Transaction.from_dict(d)
        self.assertEqual(restored.category, "Salary")

    def test_invalid_amount(self):
        with self.assertRaises(FinanceError):
            Transaction("2025-06-01", -10, "Food", "lunch", "expense")

    def test_invalid_category(self):
        with self.assertRaises(FinanceError):
            Transaction("2025-06-01", 10, "Invalid", "x", "expense")

    def test_invalid_date(self):
        with self.assertRaises(FinanceError):
            validate_date("06-01-2025")


class TestBudget(unittest.TestCase):
    def test_remaining_and_over(self):
        b = Budget("Food", 500.0)
        self.assertEqual(b.remaining(400), 100)
        self.assertAlmostEqual(b.percentage_used(400), 80.0)
        self.assertFalse(b.is_over(400))
        self.assertEqual(b.warning_level(400), "warning")
        self.assertTrue(b.is_over(600))
        self.assertEqual(b.warning_level(600), "over")


class TestFinanceTracker(unittest.TestCase):
    def setUp(self):
        self.tracker = FinanceTracker()

    def test_running_balance(self):
        self.tracker.add_transaction(
            "2025-06-01", 1000, "Salary", "pay", "income", warn_negative=False
        )
        self.tracker.add_transaction(
            "2025-06-02", 200, "Food", "lunch", "expense", warn_negative=False
        )
        self.assertEqual(self.tracker.running_balance(), 800)

    def test_filter_keyword(self):
        self.tracker.add_transaction(
            "2025-06-01", 50, "Food", "Coffee shop", "expense", warn_negative=False
        )
        self.tracker.add_transaction(
            "2025-06-02", 30, "Transport", "Bus", "expense", warn_negative=False
        )
        results = self.tracker.filter(keyword="coffee")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].description, "Coffee shop")

    def test_monthly_summary(self):
        self.tracker.add_transaction(
            "2025-06-01", 2000, "Salary", "pay", "income", warn_negative=False
        )
        self.tracker.add_transaction(
            "2025-06-05", 100, "Food", "groceries", "expense", warn_negative=False
        )
        summary = self.tracker.monthly_summary("2025-06")
        self.assertEqual(summary["total_income"], 2000)
        self.assertEqual(summary["total_expense"], 100)
        self.assertEqual(summary["net_savings"], 1900)

    def test_budget_status_alerts(self):
        self.tracker.set_budget("Food", 100)
        self.tracker.add_transaction(
            "2025-06-10", 85, "Food", "dinner", "expense", warn_negative=False
        )
        status = self.tracker.budget_status("2025-06")[0]
        self.assertTrue(status["warning_at_80"])
        self.assertFalse(status["is_over"])

    def test_save_and_load(self):
        self.tracker.add_transaction(
            "2025-06-01", 500, "Gift", "birthday", "income", warn_negative=False
        )
        self.tracker.set_budget("Food", 300)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.json"
            self.tracker.save(str(path))
            loaded = FinanceTracker()
            loaded.load(str(path))
            self.assertEqual(len(loaded.transactions), 1)
            self.assertIn("Food", loaded.budgets)

    def test_export_csv(self):
        self.tracker.add_transaction(
            "2025-06-01", 10, "Other", "misc", "expense", warn_negative=False
        )
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "out.csv"
            self.tracker.export_csv(str(csv_path))
            content = csv_path.read_text(encoding="utf-8")
            self.assertIn("date", content)
            self.assertIn("Other", content)

    def test_monthly_comparison(self):
        self.tracker.add_transaction(
            "2025-05-01", 100, "Food", "a", "expense", warn_negative=False
        )
        self.tracker.add_transaction(
            "2025-06-01", 200, "Food", "b", "expense", warn_negative=False
        )
        comp = self.tracker.monthly_comparison("2025-06")
        self.assertEqual(comp["current_expense"], 200)
        self.assertEqual(comp["previous_expense"], 100)


if __name__ == "__main__":
    unittest.main()
