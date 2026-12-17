"""
BookSmart Library Services - Loan Manager (v2.0)

A menu-driven terminal program that helps a school librarian manage book
loans: add a loan, view loans, return a book (with automatic overdue fines),
see an overdue report and search loans. Loans are saved to a JSON file, so
nothing is lost when the program closes.

Run it from the project folder with:

    python app/main.py        (or: python3 app/main.py)

This file only handles the screen (input and output). All of the rules live
in library.py so they can be tested automatically.

Author: Lindokuhle Nqwala
"""

from __future__ import annotations

import os
import sys
from datetime import date

import library

VERSION = "2.0"

# Minimum Python version this program supports (PS09 upgrade check).
MIN_PYTHON = (3, 8)

# Loans are saved here. Set the BOOKSMART_DATA_FILE environment variable to
# use a different file (the automated tests do this).
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATA_FILE = os.path.join(PROJECT_ROOT, "data", "loans.json")

MENU = [
    ("Add a book loan", "add"),
    ("View all loans", "view"),
    ("Return a book", "return"),
    ("Overdue loans report", "overdue"),
    ("Search loans", "search"),
    ("Exit", "exit"),
]


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def check_python_version() -> None:
    """Warn the user if Python is older than the supported minimum (PS09)."""
    if sys.version_info < MIN_PYTHON:
        print("WARNING: This program is designed for Python {}.{} or newer.".format(*MIN_PYTHON))
        print("You are running Python {}.{}. Some features may not work correctly.\n"
              .format(sys.version_info.major, sys.version_info.minor))


def rand(amount: float) -> str:
    """Format an amount of money in South African Rand, e.g. R 12.00."""
    return "R {:,.2f}".format(amount)


def ask_until_valid(prompt: str, check):
    """Keep asking until `check(answer)` succeeds, then return its result."""
    while True:
        answer = input(prompt)
        try:
            return check(answer)
        except library.LoanError as error:
            print(error)


def print_loan_table(rows, today) -> None:
    """Print (number, loan) rows as an aligned table."""
    name_width = max([len("Learner")] + [len(loan["learner_name"]) for _, loan in rows])
    title_width = max([len("Book")] + [len(loan["book_title"]) for _, loan in rows])
    header = "{:>3}  {:<{nw}}  {:<{tw}}  {:<10}  {}".format(
        "#", "Learner", "Book", "Due", "Status", nw=name_width, tw=title_width)
    print(header)
    print("-" * len(header) + "-" * 12)
    for number, loan in rows:
        status = loan["status"]
        if library.is_overdue(loan, today):
            status += " (OVERDUE)"
        elif loan["status"] == library.STATUS_RETURNED and loan.get("fine"):
            status += " - fine " + rand(loan["fine"])
        print("{:>3}  {:<{nw}}  {:<{tw}}  {:<10}  {}".format(
            number, loan["learner_name"], loan["book_title"], loan["due_date"],
            status, nw=name_width, tw=title_width))


# ---------------------------------------------------------------------------
# One function per menu option
# ---------------------------------------------------------------------------

def add_loan(loans, today) -> bool:
    print("\n--- Add a Book Loan ---")
    name = ask_until_valid("Learner name: ",
                           lambda text: library.require_text(text, "learner name"))
    title = ask_until_valid("Book title: ",
                            lambda text: library.require_text(text, "book title"))

    def check_due_date(text):
        due = library.parse_date(text)
        if due < today:
            raise library.LoanError("The due date cannot be in the past (today is "
                                    + today.isoformat() + ").")
        return text

    due_text = ask_until_valid("Due date (YYYY-MM-DD): ", check_due_date)
    library.create_loan(loans, name, title, due_text, today)
    print("Loan added for", name, "-", title)
    return True  # data changed


def view_loans(loans, today) -> bool:
    print("\n--- All Loans ---")
    if not loans:
        print("No loans recorded yet.")
    else:
        print_loan_table(list(enumerate(loans, start=1)), today)
    return False


def return_book(loans, today) -> bool:
    print("\n--- Return a Book ---")
    view_loans(loans, today)
    if not loans:
        return False
    try:
        number = int(input("Enter the number of the book to return: "))
    except ValueError:
        print("Please type a number.")
        return False
    try:
        loan = library.return_loan(loans, number, today)
    except library.LoanError as error:
        print(error)
        return False

    print(loan["book_title"], "has been returned.")
    if loan["fine"] > 0:
        late = library.days_late(loan, today)
        print("This book was {} day(s) late. Fine due: {} ({} per day)."
              .format(late, rand(loan["fine"]), rand(library.FINE_PER_DAY)))
    return True


def overdue_report(loans, today) -> bool:
    print("\n--- Overdue Loans Report (" + today.isoformat() + ") ---")
    report = library.overdue_loans(loans, today)
    if not report:
        print("No overdue loans.")
        return False
    total = 0.0
    for number, loan, late, fine in report:
        print("OVERDUE #{}: {} - {} | due {} | {} day(s) late | fine so far {}".format(
            number, loan["learner_name"], loan["book_title"], loan["due_date"],
            late, rand(fine)))
        total += fine
    print("{} overdue loan(s). Total outstanding fines: {}".format(len(report), rand(total)))
    return False


def search(loans, today) -> bool:
    print("\n--- Search Loans ---")
    term = input("Search by learner name or book title: ")
    results = library.search_loans(loans, term)
    if not results:
        print("No loans match '" + term.strip() + "'.")
    else:
        print_loan_table(results, today)
    return False


ACTIONS = {
    "add": add_loan,
    "view": view_loans,
    "return": return_book,
    "overdue": overdue_report,
    "search": search,
}


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

def load_or_start_fresh(path: str) -> list:
    """Load saved loans. If the file is damaged, keep a copy and start empty."""
    try:
        return library.load_loans(path)
    except library.LoanError as error:
        backup = path + ".damaged"
        os.replace(path, backup)
        print("WARNING:", error)
        print("The damaged file was kept as", backup, "and a new empty list was started.")
        return []


def show_menu(loans, today) -> None:
    counts = library.summary(loans, today)
    print("\n===== BookSmart Library - Loan Manager v" + VERSION + " =====")
    print("{total} loans | {on_loan} on loan | {overdue} overdue".format(**counts))
    for number, (label, _) in enumerate(MENU, start=1):
        print("{}. {}".format(number, label))


def main(today=None) -> None:
    check_python_version()
    if today is None:
        # BOOKSMART_TODAY lets the automated tests pretend it is a fixed day.
        fixed_day = os.environ.get("BOOKSMART_TODAY")
        today = library.parse_date(fixed_day) if fixed_day else date.today()
    data_file = os.environ.get("BOOKSMART_DATA_FILE", DEFAULT_DATA_FILE)
    loans = load_or_start_fresh(data_file)

    print("Welcome to the BookSmart Library loan manager.")
    print("Loans are saved in:", data_file)
    while True:
        show_menu(loans, today)
        try:
            choice = int(input("Choose an option (1-{}): ".format(len(MENU))))
            if not 1 <= choice <= len(MENU):
                raise ValueError
        except ValueError:
            print("Please enter a number from 1 to {}.".format(len(MENU)))
            continue
        except (EOFError, KeyboardInterrupt):
            print()
            choice = len(MENU)  # treat Ctrl+C / Ctrl+D as Exit

        action = MENU[choice - 1][1]
        if action == "exit":
            print("Goodbye!")
            break
        try:
            changed = ACTIONS[action](loans, today)
        except (EOFError, KeyboardInterrupt):
            print("\nCancelled.")
            continue
        if changed:
            library.save_loans(loans, data_file)


# Only start the menu when this file is run directly, not when it is imported
# (for example by the automated tests).
if __name__ == "__main__":
    main()
