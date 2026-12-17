"""
PM12_PS07 - BookSmart Library Services
Loan Management Program (tested and debugged version of PS06)

A simple, menu-driven Python program that manages book loans for the
BookSmart Library. It can add a loan, view all loans, and return a book.

Loan records are stored in a LIST OF DICTIONARIES. Each dictionary is one
loan and uses these keys: learner_name, book_title, due_date, status

CHANGE LOG (PS07):
  Bug B1 fixed in return_book() - the program used to let the user
  "return" a book that was already Returned and wrongly reported success.
  It now checks the status first and only returns books that are On Loan.

Author: Lindokuhle Nqwala
"""

from datetime import datetime

# A list of dictionaries. Each dictionary is one loan record.
# The records below are sample data so there is something to show on
# first run. They can be deleted. Dates use the format YYYY-MM-DD.
loans = [
    {"learner_name": "Thabo Mokoena", "book_title": "Long Walk to Freedom",
     "due_date": "2026-09-10", "status": "On Loan"},
    {"learner_name": "Aisha Khan", "book_title": "Python Crash Course",
     "due_date": "2027-03-15", "status": "On Loan"},
    {"learner_name": "Sipho Dlamini", "book_title": "Things Fall Apart",
     "due_date": "2026-05-20", "status": "Returned"},
]


# Add a new book loan. Status is set to "On Loan" automatically.
def add_loan():
    print("\n--- Add a Book Loan ---")
    learner_name = input("Learner name: ")
    book_title = input("Book title: ")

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
        # Bug B1 fix: only return a book that is currently On Loan.
        if loans[number - 1]["status"] == "Returned":
            print("This book is already returned.")
        else:
            loans[number - 1]["status"] = "Returned"
            print(loans[number - 1]["book_title"], "has been returned.")
    else:
        print("That number is not on the list.")


# The main menu. Runs until the user chooses to exit.
def main():
    print("Welcome to the BookSmart Library loan manager.")
    while True:
        print("\n===== BookSmart Library - Loan Manager =====")
        print("1. Add a book loan")
        print("2. View all loans")
        print("3. Return a book")
        print("4. Exit")

        # try/except catches menu input that is not a number.
        try:
            choice = int(input("Choose an option (1-4): "))
        except ValueError:
            print("Please enter a number from 1 to 4.")
            continue

        if choice == 1:
            add_loan()
        elif choice == 2:
            view_loans()
        elif choice == 3:
            return_book()
        elif choice == 4:
            print("Goodbye!")
            break
        else:
            print("Please enter a number from 1 to 4.")


# Start the program.
main()
