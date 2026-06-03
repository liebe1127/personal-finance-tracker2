"""Menu-based CLI with formatted table output."""

from finance_tracker.constants import EXPENSE_CATEGORIES, INCOME_CATEGORIES
from finance_tracker.exceptions import FinanceError
from finance_tracker.finance_tracker import FinanceTracker
from finance_tracker.transaction import Transaction


def _print_table(headers: list[str], rows: list[list[str]]) -> None:
    """Print aligned table without external dependencies."""
    if not rows:
        print("  (no data)")
        return
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    fmt = "  ".join(f"{{:{w}}}" for w in widths)
    print(fmt.format(*headers))
    print("  ".join("-" * w for w in widths))
    for row in rows:
        print(fmt.format(*[str(c) for c in row]))


def _print_transactions(transactions: list[Transaction]) -> None:
    rows = []
    for t in transactions:
        sign = "+" if t.is_income() else "-"
        rows.append([
            t.date,
            f"{sign}{t.amount:,.2f}",
            t.category,
            t.trans_type,
            t.description[:40],
        ])
    _print_table(
        ["Date", "Amount", "Category", "Type", "Description"],
        rows,
    )


class FinanceCLI:
    """Interactive command-line interface for FinanceTracker."""

    def __init__(self, tracker: FinanceTracker | None = None) -> None:
        self.tracker = tracker or FinanceTracker()

    def run(self) -> None:
        """Main menu loop."""
        print("\n=== Personal Finance Tracker ===\n")
        while True:
            print(
                "\n--- Main Menu ---\n"
                "  1. Add transaction\n"
                "  2. View all transactions\n"
                "  3. Search / filter transactions\n"
                "  4. Running balance\n"
                "  5. Monthly summary report\n"
                "  6. Set / view budgets\n"
                "  7. Budget status (alerts)\n"
                "  8. Save data (JSON)\n"
                "  9. Load data (JSON)\n"
                " 10. Export CSV\n"
                " 11. Monthly comparison (bonus)\n"
                " 12. Savings goal (bonus)\n"
                "  0. Exit\n"
            )
            choice = input("Select option: ").strip()
            try:
                if choice == "0":
                    self._exit_app()
                    break
                handlers = {
                    "1": self._add_transaction,
                    "2": self._view_all,
                    "3": self._search_filter,
                    "4": self._show_balance,
                    "5": self._monthly_summary,
                    "6": self._manage_budgets,
                    "7": self._budget_status,
                    "8": self._save_data,
                    "9": self._load_data,
                    "10": self._export_csv,
                    "11": self._monthly_comparison,
                    "12": self._savings_goal,
                }
                handler = handlers.get(choice)
                if handler:
                    handler()
                else:
                    print("Invalid option.")
            except FinanceError as exc:
                print(f"Error: {exc}")
            except KeyboardInterrupt:
                print("\nInterrupted.")
                break

    def _exit_app(self) -> None:
        save = input("Save before exit? (y/n): ").strip().lower()
        if save == "y":
            self.tracker.save()
            print(f"Saved to {self.tracker.filename}")

    def _add_transaction(self) -> None:
        print("\nTransaction type: 1=income  2=expense")
        t_choice = input("Type: ").strip()
        trans_type = "income" if t_choice == "1" else "expense"
        if trans_type == "income":
            print("Categories:", ", ".join(INCOME_CATEGORIES))
        else:
            print("Categories:", ", ".join(EXPENSE_CATEGORIES))
        date = input("Date (YYYY-MM-DD): ").strip()
        amount = input("Amount: ").strip()
        category = input("Category: ").strip()
        description = input("Description: ").strip()
        txn = self.tracker.add_transaction(
            date, float(amount), category, description, trans_type
        )
        print(f"Added: {txn}")

    def _view_all(self) -> None:
        print("\n--- All Transactions ---")
        _print_transactions(self.tracker.transactions)

    def _search_filter(self) -> None:
        print("\n--- Filter (leave blank to skip) ---")
        category = input("Category: ").strip() or None
        trans_type = input("Type (income/expense): ").strip() or None
        start = input("Start date (YYYY-MM-DD): ").strip() or None
        end = input("End date (YYYY-MM-DD): ").strip() or None
        keyword = input("Keyword in description: ").strip() or None
        results = self.tracker.filter(
            category=category,
            trans_type=trans_type,
            start_date=start,
            end_date=end,
            keyword=keyword,
        )
        print(f"\nFound {len(results)} transaction(s):")
        _print_transactions(results)

    def _show_balance(self) -> None:
        bal = self.tracker.running_balance()
        print(f"\nRunning balance: {bal:,.2f}")
        if bal < 0:
            print("[Warning] Balance is negative.")

    def _monthly_summary(self) -> None:
        month = input("Month (YYYY-MM): ").strip()
        summary = self.tracker.monthly_summary(month)
        print(f"\n--- Summary for {month} ---")
        print(f"  Total income:  {summary['total_income']:,.2f}")
        print(f"  Total expense: {summary['total_expense']:,.2f}")
        print(f"  Net savings:   {summary['net_savings']:,.2f}")
        if summary["expense_by_category"]:
            print("\n  Expenses by category:")
            rows = [
                [cat, f"{amt:,.2f}"]
                for cat, amt in sorted(summary["expense_by_category"].items())
            ]
            _print_table(["Category", "Amount"], rows)

    def _manage_budgets(self) -> None:
        print("\n1. Set budget  2. List budgets")
        sub = input("Choice: ").strip()
        if sub == "1":
            print("Expense categories:", ", ".join(EXPENSE_CATEGORIES))
            cat = input("Category: ").strip()
            limit = float(input("Monthly limit: ").strip())
            self.tracker.set_budget(cat, limit)
            print(f"Budget set for {cat}.")
        elif sub == "2":
            rows = [
                [b.category, f"{b.monthly_limit:,.2f}"]
                for b in self.tracker.budgets.values()
            ]
            _print_table(["Category", "Monthly Limit"], rows)

    def _budget_status(self) -> None:
        month = input("Month (YYYY-MM): ").strip()
        statuses = self.tracker.budget_status(month)
        if not statuses:
            print("No budgets configured.")
            return
        rows = []
        for s in statuses:
            flag = ""
            if s["is_over"]:
                flag = "OVER BUDGET"
            elif s["warning_at_80"]:
                flag = "WARNING (80%+)"
            rows.append([
                s["category"],
                f"{s['spent']:,.2f}",
                f"{s['monthly_limit']:,.2f}",
                f"{s['percentage_used']:.1f}%",
                flag,
            ])
        print(f"\n--- Budget Status ({month}) ---")
        _print_table(
            ["Category", "Spent", "Limit", "Used %", "Alert"],
            rows,
        )

    def _save_data(self) -> None:
        path = input(
            f"File path [{self.tracker.filename}]: "
        ).strip() or self.tracker.filename
        self.tracker.save(path)
        print(f"Saved to {path}")

    def _load_data(self) -> None:
        path = input(
            f"File path [{self.tracker.filename}]: "
        ).strip() or self.tracker.filename
        self.tracker.load(path)
        print(f"Loaded from {path}")

    def _export_csv(self) -> None:
        path = input("CSV file path [transactions.csv]: ").strip()
        path = path or "transactions.csv"
        self.tracker.export_csv(path)
        print(f"Exported to {path}")

    def _monthly_comparison(self) -> None:
        month = input("Month (YYYY-MM): ").strip()
        comp = self.tracker.monthly_comparison(month)
        print(f"\n--- Monthly Comparison ---")
        print(f"  {comp['current_month']} expense: "
              f"{comp['current_expense']:,.2f}")
        print(f"  {comp['previous_month']} expense: "
              f"{comp['previous_expense']:,.2f}")
        print(f"  Difference: {comp['difference']:+,.2f} "
              f"({comp['percent_change']:+.1f}%)")

    def _savings_goal(self) -> None:
        print("\n1. Set goal  2. View progress")
        sub = input("Choice: ").strip()
        if sub == "1":
            self.tracker.savings_goal = float(
                input("Monthly savings goal: ").strip()
            )
            print(f"Goal set: {self.tracker.savings_goal:,.2f}")
        elif sub == "2":
            month = input("Month (YYYY-MM): ").strip()
            prog = self.tracker.savings_goal_progress(month)
            print(f"\n  Goal:     {prog['goal']:,.2f}")
            print(f"  Actual:   {prog['actual_net_savings']:,.2f}")
            print(f"  Progress: {prog['achievement_percent']:.1f}%")
            print(f"  Met:      {'Yes' if prog['met'] else 'No'}")
