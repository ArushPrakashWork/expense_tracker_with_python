"""Simple expense tracker: record expenses, total by category, save to CSV."""

import csv
from datetime import datetime, date
from decimal import Decimal, InvalidOperation

DATE_FORMAT = "%Y-%m-%d"
CSV_FIELDS = ["date", "category", "amount"]


# ---------- Validation ----------

def validate_date(text):
    """Return a 'YYYY-MM-DD' string if valid and not in the future, else raise ValueError."""
    try:
        parsed = datetime.strptime(text.strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValueError(f"Invalid date '{text}'. Use YYYY-MM-DD, e.g. 2026-12-02.")
    if parsed > date.today():
        raise ValueError("Date cannot be in the future.")
    return parsed.strftime(DATE_FORMAT)


def validate_amount(value):
    """Return a Decimal > 0 with at most 2 decimal places, else raise ValueError."""
    try:
        amount = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError(f"Invalid amount '{value}'. Enter a number such as 12.50.")
    if not amount.is_finite():
        raise ValueError("Amount must be a finite number.")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if amount.as_tuple().exponent < -2:
        raise ValueError("Amount can have at most 2 decimal places.")
    return amount.quantize(Decimal("0.01"))


def validate_category(text):
    """Return a cleaned category name, else raise ValueError if empty."""
    category = text.strip().title()
    if not category:
        raise ValueError("Category cannot be empty.")
    return category


# ---------- Core features ----------

def add_expense(expenses, date_text, category, amount):
    """Validate the inputs, then store the expense as a dictionary in the list."""
    expense = {
        "date": validate_date(date_text),
        "category": validate_category(category),
        "amount": validate_amount(amount),
    }
    expenses.append(expense)
    return expense


def totals_by_category(expenses):
    """Return {category: total_amount}, sorted by highest spend first."""
    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], Decimal("0")) + e["amount"]
    return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))


def save_to_csv(expenses, filename="expenses.csv"):
    """Write all expenses to a CSV file that opens in Excel, Sheets, etc."""
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for e in expenses:
            writer.writerow({**e, "amount": f"{e['amount']:.2f}"})
    return filename


# ---------- Command-line interface ----------

def prompt_expense(expenses):
    """Keep asking until each field is valid, then save the expense."""
    while True:
        try:
            date_text = input("Date (YYYY-MM-DD) [blank = today]: ").strip()
            if not date_text:
                date_text = date.today().strftime(DATE_FORMAT)
            category = input("Category: ")
            amount = input("Amount: ")
            e = add_expense(expenses, date_text, category, amount)
            print(f"  Saved: {e['date']} | {e['category']} | {e['amount']:.2f}")
            return
        except ValueError as err:
            print(f"  Error: {err} Please try again.\n")


def main():
    expenses = []
    print("Expense Tracker")
    while True:
        prompt_expense(expenses)
        if input("Add another? (y/n): ").strip().lower() != "y":
            break

    if not expenses:
        print("No expenses recorded.")
        return

    print("\nTotals by category:")
    for category, total in totals_by_category(expenses).items():
        print(f"  {category:<15} {total:>10.2f}")
    print(f"  {'TOTAL':<15} {sum(e['amount'] for e in expenses):>10.2f}")

    print(f"\nWrote {len(expenses)} row(s) to {save_to_csv(expenses)}")


if __name__ == "__main__":
    main()
