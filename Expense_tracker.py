import json
import os
import tempfile
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

# Store expenses in a JSON file besside this Python file.
DATA_FILE = Path(__file__).with_name("expenses.json")

# Use two decimal places for money,
CENT = Decimal("0.01")


def format_money(amount):
    """Format an amount in Kenyan shillings."""
    return f"KSH {amount:,.2f}"


def load_expense():
    """Load saved expenses from the JSON file,"""
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            expenses = json.load(file)

            if not isinstance(expenses, list):
                raise ValueError("The expense data must be a list.")

            return [
                expense for expense in expenses
                if isinstance(expense, dict)
                and isinstance(expense.get("name"), str)
                and isinstance(expense.get("amount"), (str, int, float))
            ]
    except (json.JSONDecodeError, OSError, ValueError) as error:
        print(f"Could not load expenses: {error}")
        return []


def save_expenses(expenses):
    """Save expenses safely to the JSON file."""
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=DATA_FILE.parent,
            prefix=".expenses_",
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)
            json.dump(expenses, file, ensure_ascii=False, indent=2)
            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, DATA_FILE)
        return True
    except (OSError, TypeError, ValueError) as error:
        print(f"Could not save expenses: {error}")
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass
        return False

def read_amount():
    """Ask for a valid positive expense amount."""
    while True:
        try:
            amount = Decimal(input("Enter amount (KSh): ").strip())
            if not amount.is_finite() or amount <= 0:
                print("Please enter a positive amount.")
                continue
            return amount.quantize(CENT, rounding=ROUND_HALF_UP)
        except InvalidOperation:
            print("Please enter a valid amount.")

def read_name():
    """Ask for a non-empty expense name."""
    while True:
        name = input("Enter expense name: ").strip()

        if name:
            return name

        print("Expense name cannot be empty.")

def confirm(messeage):
    """Ask the user for a yes-or-no confirmation."""
    while True:
        answer = input(f"{messeage}(y/n): ").strip().lower()

        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False

        print("Please enter y or n.")

def add_expense(expenses):
    """Add a new expense."""
    print("\n--- Add Expense ---")

    name = read_name()
    amount = read_amount()

    expense = {"name": name, "amount": str(amount)}
    expenses.append(expense)

    if not save_expenses(expenses):
        expenses.pop()
        print("Expense was not added because saving failed.")


def view_expenses(expenses):
    """Display all saved expenses."""
    print("\n--- Your Expense ---")

    if not expenses:
        print("No expenses recorded yet.")
        return

    for number, expense in enumerate(expenses, start=1):
        amount = Decimal(str(expense["amount"]))
        print(f"{number}. {expense['name']} - {format_money(amount)}")

def calculate_total(expenses):
    """Calculate and display total expenses."""
    total = sum(

    (Decimal(str(expense["amount"])) for expense in expenses),
    Decimal("0.00")
    )

    print(f"\nTotal expense: {format_money(total)}")

def choose_expense(expenses):
    """Let the user select an expense by its number."""
    view_expenses(expenses)

    if not expenses:
        return None
    try:
        number = int(input("\nEnter expense number: "))
    except ValueError:
        print("Please enter a valid whole number.")
        return None

    if 1 <= number <= len(expenses):
        return number - 1

    print("That expense number does not exist.")
    return None


def edit_expense(expenses):
    """Edit an existing expense."""
    print("\n--- Edit Expense ---")

    index = choose_expense(expenses)
    if index is None:
        return

    old_expense = expenses[index]

    print("Leave the name blank to keep the current name,")
    new_name = input(f"New name [{old_expense['name']}]: ").strip()

    print("Enter 0 to keep the current amount.")
    while True:
        try:
            new_amount = Decimal(input("New amount (KSh): ").strip())
            if not new_amount.is_finite() or new_amount < 0:
                print("Please enter zero or a positive amount.")
                continue
            break
        except InvalidOperation:
            print("Please enter a valid amount.")

    updated_expense = old_expense.copy()
    if new_name:
        updated_expense["name"] = new_name
    if new_amount > 0:
        updated_expense["amount"] = str(
            new_amount.quantize(CENT, rounding=ROUND_HALF_UP)
        )

    expenses[index] = updated_expense
    if not save_expenses(expenses):
        expenses[index] = old_expense
        print("Expense was not updated because saving failed.")

def main():
    """Run the expense tracker application."""
    expenses = load_expense()

    while True:
        print("\n========== MINI EXPENSE TRACKER ==========")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Calculate Total")
        print("4. Edit Expense")
        print("6. Exit")

        print("==========================================")
        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            view_expenses(expenses)
        elif choice == "3":
            calculate_total(expenses)
        elif choice == "4":
            edit_expense(expenses)
        elif choice == "6":
            break
        else:
            print("Please choose a valid option.")


if __name__ == "__main__":
    main()