============================================================
BookSmart Library Services - Loan Management Program
============================================================

WHAT THIS PROGRAM DOES
----------------------
This is a simple, menu-driven Python program that helps the BookSmart
school library manage its book loans. From a single menu you can:

  1. Add a book loan   - record a learner name, book title and due date.
                          The loan status is set to "On Loan" automatically.
  2. View all loans    - see every loan in a numbered list, showing the
                          learner, book, due date and status.
  3. Return a book     - choose a loan by its number and mark it "Returned".
  4. Exit              - close the program.

Loan records are stored in a list of dictionaries while the program is
running. Each record uses the keys: learner_name, book_title, due_date,
status. The program starts with three sample loans so there is something
to see on the first run.


REQUIREMENTS
------------
  - Python 3 (version 3.8 or newer).
  - No external libraries are needed. The program only uses Python's
    built-in "datetime" module, which is installed with Python.


HOW TO RUN
----------
  1. Make sure Python 3 is installed. Check by running:
         python --version
     (On some computers the command is "python3 --version".)

  2. Open a terminal / command prompt.

  3. Move into the project folder that contains main.py, for example:
         cd BookSmart_Library_Services

  4. Start the program with:
         python main.py
     (or:  python3 main.py )

  5. Follow the on-screen menu by typing a number from 1 to 4 and
     pressing Enter.


NOTES ON USING THE PROGRAM
--------------------------
  - Dates must be typed in the format YYYY-MM-DD, for example 2026-08-15.
    If you type an invalid date, the program will ask again.
  - If you type something that is not a number at the menu, the program
    shows a friendly message and shows the menu again - it will not crash.
  - Choosing to return a book that is already "Returned" is handled safely:
    the program tells you it is already returned and changes nothing.


FILE LIST
---------
  main.py     - the program.
  README.txt  - this file.

------------------------------------------------------------
Author: Lindokuhle Nqwala
Project: BookSmart Library Services (Unit 13 - PM12)
------------------------------------------------------------
