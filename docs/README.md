# BookSmart Library Services: SDLC walkthrough

This page goes through the project phase by phase, with the key decisions and diagrams from each deliverable. The full original documents (Word files, diagrams and code as I submitted them) are in the numbered folders next to this page.

> **Reading tip:** every phase reuses the IDs from the earlier ones. FR4 (automatic fines) is defined in phase 1, costed in phase 2, modelled in phase 3 and designed in phase 4. It's implemented in `calculate_fine()` and tested in `test_late_return_calculates_fine_fr4`. The [traceability matrix](#traceability-requirements--code--tests) at the end connects them all.

| Phase | Deliverable(s) |
|---|---|
| 1. Requirements | [`01-requirements/`](01-requirements) |
| 2. Feasibility | [`02-feasibility/`](02-feasibility) |
| 3. System modelling | [`03-system-modelling/`](03-system-modelling) |
| 4. Software design | [`04-software-design/`](04-software-design) |
| 5. Wireframes | [`05-wireframes/`](05-wireframes) |
| 6. Build (v1.0) | [`06-build/`](06-build) |
| 7. Test & debug (v1.1) | [`07-test-debug/`](07-test-debug) |
| 8. Deployment | [`08-deployment/`](08-deployment) |
| 9. Maintenance (v1.2) | [`09-maintenance/`](09-maintenance) |

---

## 1. Requirements analysis

**The client:** the library of a large secondary school. Loans, returns, overdue items and fines are all written by hand.

**The problems found**

| ID | Problem | Impact |
|---|---|---|
| P1 | Books go missing with no record | Stock is lost and replacements cost extra |
| P2 | Fines are forgotten or disputed | Income is lost and trust breaks down |
| P3 | Nobody can easily see which books are available | Time is wasted and learners get wrong answers |
| P4 | No reports on popular titles or overdue loans | Buying and follow-up decisions are guesses |
| P5 | All records are on paper | Easily lost, damaged, and impossible to search |

**User roles:** Librarian (main operator), Learner, Teacher and Administrator.

**Functional requirements (MoSCoW)**

| ID | Requirement | Priority |
|---|---|---|
| FR1 | Add, edit and remove books (title, author, ISBN, availability) | Must |
| FR2 | Issue a book to a learner with loan and due dates | Must |
| FR3 | Process returns and update availability | Must |
| FR4 | **Automatically calculate overdue fines** at a daily rate | Must |
| FR5 | Search the catalogue and see availability | Must |
| FR6 | Manage user accounts and roles | Must |
| FR7 | Reports on popular titles and **overdue loans** | Should |
| FR8 | Teachers recommend books | Could |

**Non-functional requirements:** NFR1 *performance* (search returns in under 3 s), NFR2 *security* (login and role-based access), NFR3 *usability* (issuing or returning a book takes 3 steps or fewer), NFR4 *reliability* (permanent records that are backed up).

The document also has six user stories (at least one per role), an in-scope/out-of-scope boundary, five risks with mitigations (R1 data loss, R2 adoption, R3 wrong fines, R4 unauthorised access, R5 scope creep) and four QA requirements.

## 2. Feasibility study

I tested the proposal against five kinds of feasibility:

- **Operational:** it fits the librarian's existing routine. The challenges are training, capturing the existing stock, and needing a manual fallback if the computer fails.
- **Economic:** about **R 64 000** to set up (development, PC, barcode scanner, data capture, training) and **R 5 000 a year** to run. That is justified by fewer lost books, fine income that is actually collected, and time saved.
- **Legal:** the system stores personal data about minors, so it falls under South Africa's **POPIA**. I covered minimal collection, purpose limitation, security safeguards, access and correction, retention, and consent for minors.
- **Technical:** it only needs proven, free or low-cost technology (Python, SQLite or MySQL, a web front end).
- **Scheduling:** a 10-week plan with seven milestones and a Gantt overview.

**Recommendation: GO.**

## 3. System modelling (UML)

Four diagrams share one vocabulary: the actors *Librarian, Learner, Teacher, Administrator* and the classes *Book, Member, BookLoan, Fine*.

| Use case diagram | Class diagram |
|---|---|
| ![Use case diagram](03-system-modelling/PS03_1_UseCaseDiagram.png) | ![Class diagram](03-system-modelling/PS03_2_ClassDiagram.png) |
| **Activity diagram: borrowing a book** | **Sequence diagram: borrowing a book** |
| ![Activity diagram](03-system-modelling/PS03_3_ActivityDiagram.png) | ![Sequence diagram](03-system-modelling/PS03_4_SequenceDiagram.png) |

## 4. Software design

**High-level design:** a three-layer architecture (presentation, application, data). The application layer has four modules: *Catalogue*, *Loans*, *Fines* and *User & Reporting*.

| Architecture | ER model |
|---|---|
| ![Architecture](04-software-design/PS04_1_SystemArchitecture.png) | ![ER diagram](04-software-design/PS04_2_DatabaseDesign_ER.png) |

The same data model, as a diagram GitHub draws live:

```mermaid
erDiagram
    MEMBER ||--o{ BOOKLOAN : makes
    BOOK ||--o{ BOOKLOAN : "appears in"
    BOOKLOAN ||--o| FINE : "may incur"
    MEMBER {
        int memberID PK
        string name
        string role
        string contactInfo
    }
    BOOK {
        int bookID PK
        string title
        string author
        string ISBN
        string availabilityStatus
    }
    BOOKLOAN {
        int loanID PK
        int memberID FK
        int bookID FK
        date loanDate
        date dueDate
        date returnDate
    }
    FINE {
        int fineID PK
        int loanID FK
        decimal amount
        string status
    }
```

**Low-level design:** step-by-step logic for *borrowing* and *returning* (including `fineAmount = daysLate × dailyRate`), every table field with its type, the inputs and outputs of each module, and five error cases:

| ID | Error scenario | System response |
|---|---|---|
| E1 | Borrowing a book that is already on loan | Refused and no loan is created |
| E2 | Member has an unpaid fine or has reached the loan limit | Borrowing is blocked |
| E3 | Returning a book with no open loan | "No open loan found" and nothing changes. *This is exactly bug B1, which testing found later* |
| E4 | Book record is incomplete or a duplicate | Not saved |
| E5 | A role tries an action it isn't allowed | Permission denied (NFR2) |

## 5. Wireframes

Low-fidelity layouts that use the exact field names from the design (`memberID`, `bookID`, `loanDate`, `dueDate`).

| User flow | Home menu |
|---|---|
| ![User flow](05-wireframes/PS05_1_UserFlow.png) | ![Home menu](05-wireframes/PS05_2_HomeMenu.png) |
| **Add book loan** | **View loans** |
| ![Add book loan](05-wireframes/PS05_3_AddBookLoan.png) | ![View loans](05-wireframes/PS05_4_ViewLoans.png) |

**Usability decisions:** dates are filled in automatically and availability is checked before a loan can be issued (prevents E1). Navigation is the same on every screen, with one clear primary action. Overdue loans show in red.

## 6. Build

**v1.0:** [`PM12_PS06_Lindokuhle_Nqwala.py`](06-build/PM12_PS06_Lindokuhle_Nqwala.py)

A menu-driven Python program covering the core of the Loans module: add a loan, view loans and return a book. Loans are held in a list of dictionaries with the keys `learner_name`, `book_title`, `due_date` and `status`, and invalid dates are caught with `try/except`.

## 7. Testing and debugging

**v1.1:** [test report](07-test-debug/PM12_PS07_testing_Lindokuhle_Nqwala.docx) · [fixed code](07-test-debug/PM12_PS07_code_Lindokuhle_Nqwala.py)

Five test cases covering normal, edge and invalid input. The edge case **TC2** found a real defect.

> **Bug B1: "Return" accepts an already-returned book.**
> *Root cause:* `return_book()` overwrote the status without checking it first.
> *Fix:* check the status first and only return books that are "On Loan".
> *Retest:* all 5 cases pass.

## 8. Deployment

[Deployment report](08-deployment/PM12_PS08_DeploymentReport_Lindokuhle_Nqwala.docx) · [release package](08-deployment/release-package-v1.1)

I cleaned the program into a release folder (`main.py` + `README.txt`) and ran it **standalone from a terminal**, outside the IDE.

- **Issue found:** `python main.py` failed because the machine only had `python3` on its PATH. The IDE had been hiding this. **Fix:** I documented both commands in the README.
- I also checked that running from the wrong folder gives a clear error, and added a `cd` step to the instructions.

![v1.1 running in a terminal](08-deployment/PM12_PS08_Screenshot_Lindokuhle_Nqwala.png)

## 9. Maintenance

**v1.2:** [maintenance log](09-maintenance/PM12_PS09_Maintenance_Lindokuhle_Nqwala.docx) · [updated test cases](09-maintenance/PM12_PS09_TestCases_Lindokuhle_Nqwala.docx) · [code](09-maintenance/PM12_PS09_Lindokuhle_Nqwala.py)

I did all three kinds of maintenance, and retested the whole program after each change:

| Type | Change |
|---|---|
| **Corrective** | **Bug B2:** `add_loan()` accepted a blank learner name or title and created empty records. Each field now asks again until it gets an answer |
| **Adaptive** | `check_python_version()` warns on Python older than 3.8. I tested it by temporarily raising the minimum to force the warning |
| **Perfective** | A new **overdue loans report** (FR7) that lists loans past their due date with the days late |

![v1.2 overdue report](09-maintenance/PM12_PS09_Screenshot_Lindokuhle_Nqwala.png)

## Portfolio release (v2.0)

After the course I went back to the code before publishing it here. I wanted it to meet more of the requirements it was designed against, and to be built the way a team would build it. The [CHANGELOG](../CHANGELOG.md#200--portfolio-release) has the details. In short:

- **NFR4 reliability:** loans now persist to JSON with atomic writes, and a damaged file is set aside.
- **FR4 fines:** fines are calculated on return and shown in the overdue report.
- **Search:** by learner or title (a step towards FR5).
- **Testability:** the rules moved into `library.py` with no input or output, and `main()` only runs when the file is executed directly. Before this, importing the file started the menu, so it could not be tested.
- **38 automated tests**, including regression tests for B1 and B2 and automated versions of the PS07 and PS09 manual test cases, run on every push by GitHub Actions.

---

## Traceability: requirements → code → tests

| Requirement | Status in v2.0 | Code | Tests |
|---|---|---|---|
| FR2 Issue a loan with a due date | ✅ Implemented | `create_loan()` | `CreateLoanTests`, `test_tc1_*` |
| FR3 Process a return | ✅ Implemented | `return_loan()` | `ReturnLoanTests`, `test_tc5_*` |
| FR4 Automatic overdue fines | ✅ Implemented (R 2.00/day) | `calculate_fine()`, `return_loan()` | `test_late_return_calculates_fine_fr4` |
| FR7 Overdue loans report | ✅ Implemented | `overdue_loans()` | `FineAndOverdueTests`, `test_ps09_tc3_tc4_*` |
| FR5 Search | 🟡 Partly: searches loans, not a full catalogue yet | `search_loans()` | `SearchTests`, `test_search` |
| NFR4 Reliability | 🟡 Saved locally with atomic writes; scheduled backups still to do | `save_loans()`, `load_loans()` | `StorageTests`, `test_loans_survive_a_restart` |
| NFR3 Usability (3 steps or fewer) | ✅ Every task is one menu choice plus its fields | `main.py` | CLI tests |
| E3 Return with no open loan | ✅ Implemented (bug B1) | `return_loan()` | `test_already_returned_book_is_refused_bug_b1` |
| FR1, FR6, FR8, NFR2, E1, E2, E4, E5 | ⏭️ Designed, not yet built | See the [roadmap](../README.md#scope-and-whats-next) | n/a |
