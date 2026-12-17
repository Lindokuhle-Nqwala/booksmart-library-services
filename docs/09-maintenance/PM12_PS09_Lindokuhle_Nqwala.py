"""
BookSmart Library Services - Loan Management Program
(main.py - maintained version, PS09)

A simple, menu-driven Python program that manages book loans for the
BookSmart Library. It can add a loan, view all loans, return a book, and
show a report of overdue loans.

Loan records are stored in a LIST OF DICTIONARIES. Each dictionary is one
loan and uses these keys: learner_name, book_title, due_date, status

------------------------------------------------------------------
MAINTENANCE CHANGE LOG (PS09)
  1. BUG FIX  - add_loan() used to accept an empty learner name or book
                title, creating a blank record. It now rejects empty
                entries and asks again.
  2. UPGRADE  - added check_python_version(): warns the user if they run
                the program on a Python older than the supported 3.8.
  3. FEATURE  - added overdue_report(): lists every loan that is still
                "On Loan" and whose due date has already passed.
------------------------------------------------------------------

Requires: Python 3.8 or newer (uses only the built-in datetime module).
Author: Lindokuhle Nqwala
"""

import sys
from datetime import datetime, date

# Minimum Python version this program supports (used by the upgrade check).
MIN_PYTHON = (3, 8)

# A list of dictionaries. Each dictionary is one loan record.
# Sample data so there is something to see on first run. It can be deleted.
loans = [
    {"learner_name": "Thabo Mokoena", "book_title": "Long Walk to Freedom",
     "due_date": "2026-05-01", "status": "On Loan"},    # sample: overdue
    {"learner_name": "Aisha Khan", "book_title": "Python Crash Course",
     "due_date": "2027-03-15", "status": "On Loan"},
    {"learner_name": "Sipho Dlamini", "book_title": "Things Fall Apart",
     "due_date": "2026-05-20", "status": "Returned"},
]


# UPGRADE (PS09): warn the user if their Python version is too old.
def check_python_version():
    """Warn the user if Python is older than the supported minimum (3.8)."""
    if sys.version_info < MIN_PYTHON:
        print("WARNING: This program is designed for Python "
              + str(MIN_PYTHON[0]) + "." + str(MIN_PYTHON[1]) + " or newer.")
        print("You are running Python "
              + str(sys.version_info.major) + "." + str(sys.version_info.minor)
              + ". Some features may not work correctly.\n")


# Add a new book loan. Status is set to "On Loan" automatically.
def add_loan():
    print("\n--- Add a Book Loan ---")

    # BUG FIX (PS09): keep asking until a non-empty learner name is given.
    while True:
        learner_name = input("Learner name: ").strip()
        if learner_name != "":
            break
        print("This cannot be empty. Please enter a learner name.")

    # BUG FIX (PS09): keep asking until a non-empty book title is given.
    while True:
        book_title = input("Book title: ").strip()
        if book_title != "":
            break
        print("This cannot be empty. Please enter a book title.")

    # Keep asking for the due date until a real date is typed.
    # try/except catches a wrong date format.
    while True:
        due_date = input("Due date (YYYY-MM-DD): ")
        try:
            datetime.strptime(due_date, "%Y-%m-%d")
            break  # the date is valid, so stop asking
        except ValueError:
            print("Invalid date. Please use YYYY-MM-DD, e.g. 2026-08-15.")

    # Build the loan as a dictionary and add it to the list.
    loan = {"learner_name": learner_name, "book_title": book_title,
            "due_date": due_date, "status": "On Loan"}
    loans.append(loan)
    print("Loan added for", learner_name, "-", book_title)


# Show every loan in a numbered list.
def view_loans():
    print("\n--- All Loans ---")
    if len(loans) == 0:
        print("No loans recorded yet.")
        return
    # enumerate numbers the list starting at 1.
    for number, loan in enumerate(loans, start=1):
        print(number, ".", loan["learner_name"], "-", loan["book_title"],
              "| due", loan["due_date"], "|", loan["status"])


# Return a book by choosing its number, then set the status to "Returned".
def return_book():
    print("\n--- Return a Book ---")
    view_loans()
    if len(loans) == 0:
        return

    # Ask which loan to return. try/except catches non-number input.
    try:
        number = int(input("Enter the number of the book to return: "))
    except ValueError:
        print("Please type a number.")
        return

    # Check the number is in range before using it.
    if 1 <= number <= len(loans):
        # Only return a book that is currently On Loan.
        if loans[number - 1]["status"] == "Returned":
            print("This book is already returned.")
        else:
            loans[number - 1]["status"] = "Returned"
            print(loans[number - 1]["book_title"], "has been returned.")
    else:
        print("That number is not on the list.")


# NEW FEATURE (PS09): report all loans that are On Loan and past their due date.
def overdue_report():
    print("\n--- Overdue Loans Report ---")
    today = date.today()
    found = False

    for loan in loans:
        # Only books still on loan can be overdue.
        if loan["status"] == "On Loan":
            # try/except in case a stored date is not valid.
            try:
                due = datetime.strptime(loan["due_date"], "%Y-%m-%d").date()
            except ValueError:
                continue
            if due < today:
                days_late = (today - due).days
                print("OVERDUE:", loan["learner_name"], "-", loan["book_title"],
                      "| due", loan["due_date"], "|", days_late, "day(s) late")
                found = True

    if not found:
        print("No overdue loans.")


# The main menu. Runs until the user chooses to exit.
def main():
    check_python_version()   # UPGRADE (PS09): run the version check first.
    print("Welcome to the BookSmart Library loan manager.")
    while True:
        print("\n===== BookSmart Library - Loan Manager =====")
        print("1. Add a book loan")
        print("2. View all loans")
        print("3. Return a book")
        print("4. Overdue loans report")
        print("5. Exit")

        # try/except catches menu input that is not a number.
        try:
            choice = int(input("Choose an option (1-5): "))
        except ValueError:
            print("Please enter a number from 1 to 5.")
            continue

        if choice == 1:
            add_loan()
        elif choice == 2:
            view_loans()
        elif choice == 3:
            return_book()
        elif choice == 4:
            overdue_report()
        elif choice == 5:
            print("Goodbye!")
            break
        else:
            print("Please enter a number from 1 to 5.")


# Start the program.
main()
