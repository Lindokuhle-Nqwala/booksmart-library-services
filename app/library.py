"""
BookSmart Library Services - core loan logic (v2.0).

This module holds the *rules* of the loan manager and nothing else: it never
calls input() or print(). Keeping the logic separate from the menu means every
rule can be checked by automated tests (see tests/test_library.py).

Each loan is a dictionary - the same record format used since v1.0:

    {
        "learner_name":  "Thabo Mokoena",
        "book_title":    "Long Walk to Freedom",
        "due_date":      "2026-05-01",     # YYYY-MM-DD
        "status":        "On Loan",        # or "Returned"
        "returned_date": None,             # added in v2.0
        "fine":          0.0,              # added in v2.0 (Rand)
    }

Author: Lindokuhle Nqwala
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import date, datetime

DATE_FORMAT = "%Y-%m-%d"
STATUS_ON_LOAN = "On Loan"
STATUS_RETURNED = "Returned"

# FR4 (PS01): overdue fines use "a set daily rate". The design documents do
# not fix the amount, so it lives here as a single constant that is easy to
# change.
FINE_PER_DAY = 2.00  # South African Rand per day late

# Sample data so the program has something to show on its very first run.
SAMPLE_LOANS = [
    {"learner_name": "Thabo Mokoena", "book_title": "Long Walk to Freedom",
     "due_date": "2026-05-01", "status": STATUS_ON_LOAN},
    {"learner_name": "Aisha Khan", "book_title": "Python Crash Course",
     "due_date": "2027-03-15", "status": STATUS_ON_LOAN},
    {"learner_name": "Sipho Dlamini", "book_title": "Things Fall Apart",
     "due_date": "2026-05-20", "status": STATUS_RETURNED},
]


class LoanError(ValueError):
    """Raised when a request breaks one of the loan rules.

    The message is written for the librarian, so the menu can print it as-is.
    """


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def parse_date(text: str) -> date:
    """Turn 'YYYY-MM-DD' into a date, or raise LoanError."""
    try:
        return datetime.strptime(text.strip(), DATE_FORMAT).date()
    except ValueError:
        raise LoanError("Invalid date. Please use YYYY-MM-DD, e.g. 2027-02-15.") from None


def require_text(value: str, field_name: str) -> str:
    """Return the value without surrounding spaces; reject blanks (bug B2)."""
    cleaned = value.strip()
    if not cleaned:
        raise LoanError("This cannot be empty. Please enter a " + field_name + ".")
    return cleaned


# ---------------------------------------------------------------------------
# Loan rules
# ---------------------------------------------------------------------------

def create_loan(loans: list, learner_name: str, book_title: str,
                due_date_text: str, today: date | None = None) -> dict:
    """Validate the details, add a new 'On Loan' record and return it.

    Rules:
      * learner name and book title may not be blank      (bug B2, PS09)
      * due date must be a real YYYY-MM-DD date            (PS06)
      * due date may not be earlier than today             (v2.0)
    """
    today = today or date.today()
    name = require_text(learner_name, "learner name")
    title = require_text(book_title, "book title")
    due = parse_date(due_date_text)
    if due < today:
        raise LoanError("The due date cannot be in the past (today is "
                        + today.isoformat() + ").")

    loan = {
        "learner_name": name,
        "book_title": title,
        "due_date": due.isoformat(),
        "status": STATUS_ON_LOAN,
        "returned_date": None,
        "fine": 0.0,
    }
    loans.append(loan)
    return loan


def days_late(loan: dict, on_day: date) -> int:
    """How many days past its due date the loan is on the given day (0 if not late)."""
    try:
        due = parse_date(loan["due_date"])
    except (LoanError, KeyError):
        return 0  # a damaged record is never treated as overdue
    return max((on_day - due).days, 0)


def calculate_fine(days: int) -> float:
    """FR4: the fine is the number of days late times the daily rate."""
    return round(max(days, 0) * FINE_PER_DAY, 2)


def return_loan(loans: list, number: int, today: date | None = None) -> dict:
    """Mark loan number `number` (counted from 1) as returned and return it.

    A fine is calculated automatically if the book comes back late (FR4).
    Returning a book that is already returned is refused (bug B1, PS07).
    """
    today = today or date.today()
    if not 1 <= number <= len(loans):
        raise LoanError("That number is not on the list.")

    loan = loans[number - 1]
    if loan["status"] == STATUS_RETURNED:
        raise LoanError("This book is already returned.")

    loan["status"] = STATUS_RETURNED
    loan["returned_date"] = today.isoformat()
    loan["fine"] = calculate_fine(days_late(loan, today))
    return loan


def is_overdue(loan: dict, today: date) -> bool:
    return loan["status"] == STATUS_ON_LOAN and days_late(loan, today) > 0


def overdue_loans(loans: list, today: date | None = None) -> list:
    """Every loan still out past its due date, most overdue first.

    Returns a list of (number, loan, days_late, fine_so_far) tuples.
    """
    today = today or date.today()
    report = []
    for number, loan in enumerate(loans, start=1):
        if is_overdue(loan, today):
            late = days_late(loan, today)
            report.append((number, loan, late, calculate_fine(late)))
    report.sort(key=lambda row: row[2], reverse=True)
    return report


def search_loans(loans: list, term: str) -> list:
    """Case-insensitive search on learner name or book title.

    Returns a list of (number, loan) tuples so the librarian can use the
    number with 'Return a book'.
    """
    needle = term.strip().lower()
    if not needle:
        return []
    return [(number, loan) for number, loan in enumerate(loans, start=1)
            if needle in loan["learner_name"].lower()
            or needle in loan["book_title"].lower()]


def summary(loans: list, today: date | None = None) -> dict:
    """Counts used in the menu header."""
    today = today or date.today()
    on_loan = sum(1 for loan in loans if loan["status"] == STATUS_ON_LOAN)
    overdue = sum(1 for loan in loans if is_overdue(loan, today))
    return {"total": len(loans), "on_loan": on_loan, "overdue": overdue}


# ---------------------------------------------------------------------------
# Saving and loading (NFR4 - records must not be lost)
# ---------------------------------------------------------------------------

def _normalise(loan: dict) -> dict:
    """Fill in fields that older (v1.x) records do not have."""
    record = dict(loan)
    record.setdefault("returned_date", None)
    record.setdefault("fine", 0.0)
    return record


def load_loans(path: str) -> list:
    """Read loans from a JSON file.

    * If the file does not exist yet, start with the sample loans.
    * If the file is damaged, raise LoanError so the caller can decide what to do.
    """
    if not os.path.exists(path):
        return [_normalise(loan) for loan in SAMPLE_LOANS]
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise LoanError("The data file " + path + " could not be read: " + str(error)) from None
    if not isinstance(data, list):
        raise LoanError("The data file " + path + " does not contain a list of loans.")
    return [_normalise(loan) for loan in data]


def save_loans(loans: list, path: str) -> None:
    """Write loans to a JSON file safely.

    The data is written to a temporary file first and then swapped in, so a
    crash part-way through a save can never leave a half-written file.
    """
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    handle, temp_path = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as temp_file:
            json.dump(loans, temp_file, indent=2, ensure_ascii=False)
        os.replace(temp_path, path)
    except BaseException:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise
