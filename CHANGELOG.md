# Changelog

How the BookSmart loan manager evolved, phase by phase.

## [2.0] – Portfolio release

I revisited the course code before publishing it, to meet more of the original requirements and to bring it up to professional practice.

### Added
- **Saved data (NFR4).** Loans are saved to `data/loans.json` after every change. Writes go through a temporary file and `os.replace`, so a crash can never leave a half-written file. A damaged file is renamed to `loans.json.damaged` and the program still starts.
- **Automatic overdue fines (FR4).** Returning a late book calculates `days late × R 2.00` and records the return date and fine. The rate is the single constant `FINE_PER_DAY`.
- **Fines in the overdue report.** It shows each loan's fine so far and the total outstanding, sorted most overdue first.
- **Search loans** by learner name or book title (case-insensitive).
- **Status line** in the menu: total loans, on loan, overdue.
- **38 automated tests** (`unittest`, no extra installs): 25 unit tests plus 13 end-to-end tests that drive the real program, including the PS07 and PS09 manual test cases.
- **GitHub Actions CI** runs the tests on Python 3.10–3.13 for every push and pull request.

### Changed
- **The logic is separate from the interface.** The rules moved to `app/library.py` (no `input()`/`print()`), and `app/main.py` only handles the screen.
- `main()` only runs under `if __name__ == "__main__":`. Before this, importing the file started the menu, which made automated testing impossible.
- "View all loans" is an aligned table that flags overdue loans.
- Due dates **can no longer be in the past**, and stray spaces around dates are ignored.
- Ctrl+C or Ctrl+D exits cleanly instead of showing a traceback.

### Compatibility
- v1.x records are upgraded automatically when loaded (the new `returned_date` and `fine` fields are filled in).

## [1.2] – PS09 Maintenance
- **Fixed bug B2:** `add_loan()` accepted a blank learner name or book title.
- **Added** `check_python_version()`, which warns on Python older than 3.8.
- **Added** the overdue loans report (menu option 4).

## [1.1] – PS07 Test & Debug, PS08 Deployment
- **Fixed bug B1:** `return_book()` reported success when "returning" a book that was already returned.
- Packaged as a standalone release (`main.py` + `README.txt`). The README covers both the `python` and `python3` commands after a PATH issue during deployment.

## [1.0] – PS06 Build
- First working version: add a loan, view loans and return a book, using a list of dictionaries and validated YYYY-MM-DD dates.
