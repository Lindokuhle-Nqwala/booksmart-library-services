============================================================
BookSmart Library Services - Loan Management Program
============================================================

WHAT THIS PROGRAM DOES
----------------------
A simple, menu-driven Python program that helps the BookSmart school
library manage its book loans. From a single menu you can:

  1. Add a book loan       - record a learner name, book title and due
                             date. Status is set to "On Loan" automatically.
  2. View all loans        - see every loan in a numbered list.
  3. Return a book         - choose a loan by number and mark it "Returned".
  4. Overdue loans report  - list every loan that is still "On Loan" and
                             whose due date has already passed.
  5. Exit                  - close the program.

Loan records are stored in a list of dictionaries while the program runs.
Each record uses the keys: learner_name, book_title, due_date, status.


REQUIREMENTS  (IMPORTANT)
-------------------------
  - Python 3.8 or newer is required.
    The program checks your Python version when it starts and prints a
    warning if you are running anything older than 3.8.
  - No external libraries are needed - only Python's built-in "datetime"
    and "sys" modules, which come with Python.

  Check your version with:
        python --version
    (or: python3 --version )


HOW TO RUN
----------
  1. Open a terminal / command prompt.
  2. Move into the project folder that contains main.py, e.g.:
         cd BookSmart_Library_Services
  3. Start the program with:
         python main.py
     (or: python3 main.py )
  4. Type a number from 1 to 5 at the menu and press Enter.


NOTES ON USING THE PROGRAM
--------------------------
  - Dates must be typed as YYYY-MM-DD (e.g. 2026-08-15). Invalid dates
    are rejected and the program asks again.
  - A learner name and a book title cannot be left blank when adding a loan.
  - Typing a non-number at the menu shows a friendly message, not a crash.


FILE LIST
---------
  main.py     - the program.
  README.txt  - this file.

------------------------------------------------------------
Author: Lindokuhle Nqwala
Project: BookSmart Library Services (Unit 13 - PM12, PS09 maintained)
------------------------------------------------------------
