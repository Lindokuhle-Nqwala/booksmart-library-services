# 📚 BookSmart Library Services

**A library loan manager taken through the full Software Development Life Cycle: requirements, feasibility, UML modelling, design, wireframes, build, testing, deployment and maintenance.**

![Python](https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white)
[![Tests](https://github.com/Lindokuhle-Nqwala/booksmart-library-services/actions/workflows/tests.yml/badge.svg)](https://github.com/Lindokuhle-Nqwala/booksmart-library-services/actions/workflows/tests.yml)
![Dependencies](https://img.shields.io/badge/dependencies-none-lightgrey)
![License](https://img.shields.io/badge/license-MIT-blue)

I built this project for my **Software Development certificate (module PM12)** with Silvertree. It is a portfolio piece. The application is small on purpose, because the point is to show **how** software gets built: every phase of the SDLC has a written deliverable, and each one builds on the one before it.

I also built it **working alongside AI tools**, the way modern development teams work. [How I used AI, and where I made the decisions](docs/AI_ASSISTED_DEVELOPMENT.md) explains it.

---

## The problem

A large secondary school library runs on a **paper register**. Books go missing with no record of who had them, fines get forgotten or disputed, and the librarian can't see at a glance what is on the shelf or what is overdue.

BookSmart replaces the register with a simple program the librarian can learn in minutes.

## What it does

| Feature | Details |
|---|---|
| ➕ **Add a loan** | Records learner, book and due date. Blank fields, invalid dates and due dates in the past are rejected, and the librarian is asked again |
| 📋 **View loans** | Aligned table with overdue loans flagged |
| ↩️ **Return a book** | Marks the loan returned and **calculates the overdue fine automatically** (R 2.00 a day, set in one constant). Refuses to "return" a book twice |
| ⏰ **Overdue report** | Every late loan, most overdue first, with the days late and the fine so far, plus the total outstanding |
| 🔍 **Search** | Case-insensitive search by learner name or book title |
| 💾 **Saves automatically** | Loans are kept in `data/loans.json`. Writes are atomic, so a crash can't corrupt the file. A damaged file is set aside and the program still starts |

```text
===== BookSmart Library - Loan Manager v2.0 =====
3 loans | 2 on loan | 1 overdue
1. Add a book loan
2. View all loans
3. Return a book
4. Overdue loans report
5. Search loans
6. Exit
Choose an option (1-6): 2

--- All Loans ---
  #  Learner        Book                  Due         Status
------------------------------------------------------------------------
  1  Thabo Mokoena  Long Walk to Freedom  2026-05-01  On Loan (OVERDUE)
  2  Aisha Khan     Python Crash Course   2027-03-15  On Loan
  3  Sipho Dlamini  Things Fall Apart     2026-05-20  Returned

Choose an option (1-6): 3
Enter the number of the book to return: 1
Long Walk to Freedom has been returned.
This book was 92 day(s) late. Fine due: R 184.00 (R 2.00 per day).
```

## Quick start

You only need **Python 3.8 or newer**. There's nothing to install.

```bash
git clone https://github.com/Lindokuhle-Nqwala/booksmart-library-services.git
cd booksmart-library-services
python app/main.py          # or: python3 app/main.py
```

Run the automated tests:

```bash
python -m unittest discover -s tests -v
```

---

## The SDLC behind it

Each phase produced a deliverable, and each one builds on the one before it. Requirement IDs (FR1–FR8, NFR1–NFR4), class names and field names carry through unchanged from requirements to code.

| # | Phase | What I produced | Highlights |
|---|---|---|---|
| 1 | [Requirements](docs/README.md#1-requirements-analysis) | Requirements specification | 4 user roles, 8 functional and 4 non-functional requirements (MoSCoW), user stories, risks, QA criteria |
| 2 | [Feasibility](docs/README.md#2-feasibility-study) | Feasibility report | Operational, economic (R 64 000 setup / R 5 000 a year), legal (**POPIA**), technical and schedule. Verdict: **GO** |
| 3 | [System modelling](docs/README.md#3-system-modelling-uml) | 4 UML diagrams | Use case, class, activity and sequence |
| 4 | [Software design](docs/README.md#4-software-design) | HLD + LLD | 3-layer architecture, 4 modules, ER model, field-level schema, error cases |
| 5 | [Wireframes](docs/README.md#5-wireframes) | User flow + 4 screens | Annotated layouts and usability decisions |
| 6 | [Build](docs/README.md#6-build) | v1.0 Python program | Menu-driven loan manager using a list of dictionaries |
| 7 | [Test & debug](docs/README.md#7-testing-and-debugging) | Test report + v1.1 | 5 test cases (normal, edge, invalid). Found and fixed **bug B1** |
| 8 | [Deployment](docs/README.md#8-deployment) | Release package + report | Ran it standalone outside the IDE and fixed a `python` vs `python3` PATH issue |
| 9 | [Maintenance](docs/README.md#9-maintenance) | Maintenance log + v1.2 | Bug fix (**B2**), Python version check, new overdue report |
| ➕ | [Portfolio polish](CHANGELOG.md#200--portfolio-release) | v2.0 | Saved data, fines, search, logic split from the UI, 38 automated tests, CI |

<p align="center">
  <img src="docs/04-software-design/PS04_1_SystemArchitecture.png" width="49%" alt="System architecture">
  <img src="docs/03-system-modelling/PS03_2_ClassDiagram.png" width="49%" alt="UML class diagram">
</p>

👉 **[Read the full SDLC walkthrough with all diagrams →](docs/README.md)**

---

## Project structure

```text
booksmart-library-services/
├── app/
│   ├── main.py              # Menu and screen input/output
│   └── library.py           # Loan rules, fines and saving (no input/print, so it's testable)
├── tests/
│   ├── test_library.py      # 25 unit tests for every rule
│   └── test_cli.py          # 13 end-to-end tests that run the real program
├── docs/
│   ├── README.md            # SDLC walkthrough (start here)
│   ├── AI_ASSISTED_DEVELOPMENT.md
│   ├── 01-requirements/  …  09-maintenance/   # Original deliverables (.docx, diagrams, code)
├── .github/workflows/tests.yml   # Runs the tests on every push (Python 3.10–3.13)
├── CHANGELOG.md             # v1.0 → v2.0 history, including the bugs found and fixed
└── LICENSE
```

## Engineering decisions

- **Logic is kept apart from the user interface.** `library.py` never calls `input()` or `print()`, so all 38 tests run in about a second with no manual typing. The same rules could sit behind a web or desktop front end without changes.
- **Bugs become tests.** Bugs B1 (returning a book twice) and B2 (blank loan records) were first found by manual testing in PS07 and PS09. Each now has an automated regression test, so they can't come back unnoticed.
- **The documented test cases are automated.** `test_cli.py` replays the manual test cases from the PS07 and PS09 reports against the real program.
- **The data stays safe.** It's saved after every change through a temp file and an atomic `os.replace` (NFR4). A corrupted file is renamed to `.damaged` and never overwritten.
- **No dependencies.** It uses the standard library only, so the program runs on any school computer with Python installed (PS02 technical feasibility).
- **It stays faithful to the design.** Record fields and status values match the earlier phases exactly. Older v1.x data files load and are upgraded automatically.

## Scope and what's next

This is the **core loans module**. Phases 1–5 designed the full system, which includes a catalogue, member accounts, role-based login, a fines module and reports. The build phases implement the part of it the course called for. Next steps that follow from the design:

- [ ] Replace the JSON file with **SQLite** using the PS04 schema (`Member`, `Book`, `BookLoan`, `Fine`)
- [ ] Book catalogue with availability (FR1, FR5) and member IDs instead of free-text names
- [ ] Role-based login (NFR2) and POPIA-aligned retention of learner data
- [ ] Web front end built from the PS05 wireframes (Flask or Django)
- [ ] Popular-titles report (FR7) and fine payment tracking

## About me

**Lindokuhle Nqwala**, Pretoria, South Africa. I'm building a career in software development and data. This project shows I can take a problem from a vague request to tested, deployed and maintained software, with documentation a team can follow.

📫 More of my work: [github.com/Lindokuhle-Nqwala](https://github.com/Lindokuhle-Nqwala)

---

<sub>Licensed under the [MIT License](LICENSE). The people in the sample loan data are fictional.</sub>
