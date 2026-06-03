#!/usr/bin/env python3
"""Entry point for Personal Finance Tracker CLI."""

from finance_tracker.cli import FinanceCLI


def main() -> None:
    FinanceCLI().run()


if __name__ == "__main__":
    main()
