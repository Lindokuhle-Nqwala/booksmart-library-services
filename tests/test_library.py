"""Unit tests for the loan rules in app/library.py.

Run from the project folder with:   python -m unittest -v
"""

import json
import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app"))

import library  # noqa: E402
from library import LoanError  # noqa: E402

TODAY = date(2026, 8, 1)


def sample():
    """A fresh copy of the sample loans for each test."""
    return [dict(loan, returned_date=None, fine=0.0) for loan in library.SAMPLE_LOANS]


class CreateLoanTests(unittest.TestCase):
    def test_valid_loan_is_added_as_on_loan(self):
        loans = []
        loan = library.create_loan(loans, "Lerato Ndlovu", "The Alchemist", "2026-12-01", TODAY)
        self.assertEqual(loans, [loan])
        self.assertEqual(loan["status"], library.STATUS_ON_LOAN)
        self.assertEqual(loan["due_date"], "2026-12-01")

    def test_surrounding_spaces_are_removed(self):
        loan = library.create_loan([], "  Ben  ", "  Maths  ", " 2026-09-01 ", TODAY)
        self.assertEqual((loan["learner_name"], loan["book_title"]), ("Ben", "Maths"))

    def test_blank_learner_name_is_rejected_bug_b2(self):
        loans = []
        with self.assertRaisesRegex(LoanError, "learner name"):
            library.create_loan(loans, "   ", "Maths", "2026-09-01", TODAY)
        self.assertEqual(loans, [], "no blank record may be saved")

    def test_blank_book_title_is_rejected_bug_b2(self):
        with self.assertRaisesRegex(LoanError, "book title"):
            library.create_loan([], "Ben", "", "2026-09-01", TODAY)

    def test_invalid_date_text_is_rejected(self):
        for bad in ["hello", "2026-13-01", "01/09/2026", "2026-02-30", ""]:
            with self.subTest(bad=bad), self.assertRaisesRegex(LoanError, "YYYY-MM-DD"):
                library.create_loan([], "Ben", "Maths", bad, TODAY)

    def test_due_date_in_the_past_is_rejected(self):
        with self.assertRaisesRegex(LoanError, "past"):
            library.create_loan([], "Ben", "Maths", "2026-07-31", TODAY)

    def test_due_date_today_is_allowed(self):
        library.create_loan([], "Ben", "Maths", "2026-08-01", TODAY)


class ReturnLoanTests(unittest.TestCase):
    def test_on_time_return_has_no_fine(self):
        loans = sample()
        loan = library.return_loan(loans, 2, TODAY)  # due 2027-03-15
        self.assertEqual(loan["status"], library.STATUS_RETURNED)
        self.assertEqual(loan["returned_date"], "2026-08-01")
        self.assertEqual(loan["fine"], 0.0)

    def test_late_return_calculates_fine_fr4(self):
        loans = sample()
        loan = library.return_loan(loans, 1, TODAY)  # due 2026-05-01 -> 92 days late
        self.assertEqual(loan["fine"], 92 * library.FINE_PER_DAY)

    def test_already_returned_book_is_refused_bug_b1(self):
        loans = sample()
        with self.assertRaisesRegex(LoanError, "already returned"):
            library.return_loan(loans, 3, TODAY)
        self.assertIsNone(loans[2]["returned_date"], "record must not change")

    def test_number_out_of_range_is_refused(self):
        for number in [0, 4, -1]:
            with self.subTest(number=number), self.assertRaisesRegex(LoanError, "not on the list"):
                library.return_loan(sample(), number, TODAY)


class FineAndOverdueTests(unittest.TestCase):
    def test_calculate_fine(self):
        self.assertEqual(library.calculate_fine(0), 0.0)
        self.assertEqual(library.calculate_fine(3), 3 * library.FINE_PER_DAY)
        self.assertEqual(library.calculate_fine(-5), 0.0)

    def test_overdue_report_lists_only_late_loans_still_out(self):
        report = library.overdue_loans(sample(), TODAY)
        self.assertEqual(len(report), 1)
        number, loan, late, fine = report[0]
        self.assertEqual((number, loan["learner_name"], late), (1, "Thabo Mokoena", 92))
        self.assertEqual(fine, 92 * library.FINE_PER_DAY)

    def test_overdue_report_is_empty_after_return(self):
        loans = sample()
        library.return_loan(loans, 1, TODAY)
        self.assertEqual(library.overdue_loans(loans, TODAY), [])

    def test_book_due_today_is_not_overdue(self):
        loans = [dict(sample()[1], due_date="2026-08-01")]
        self.assertEqual(library.overdue_loans(loans, TODAY), [])

    def test_most_overdue_listed_first(self):
        loans = sample()
        library.create_loan(loans, "Ben", "Maths", "2026-08-01", TODAY)
        loans[-1]["due_date"] = "2026-01-01"  # older than Thabo's loan
        names = [row[1]["learner_name"] for row in library.overdue_loans(loans, TODAY)]
        self.assertEqual(names, ["Ben", "Thabo Mokoena"])

    def test_damaged_due_date_is_ignored_not_a_crash(self):
        loans = [dict(sample()[0], due_date="not a date")]
        self.assertEqual(library.overdue_loans(loans, TODAY), [])

    def test_summary_counts(self):
        self.assertEqual(library.summary(sample(), TODAY),
                         {"total": 3, "on_loan": 2, "overdue": 1})


class SearchTests(unittest.TestCase):
    def test_search_matches_name_or_title_case_insensitively(self):
        loans = sample()
        self.assertEqual([n for n, _ in library.search_loans(loans, "THABO")], [1])
        self.assertEqual([n for n, _ in library.search_loans(loans, "python")], [2])
        self.assertEqual([n for n, _ in library.search_loans(loans, "a")], [1, 2, 3])

    def test_search_with_no_match_or_blank_term(self):
        self.assertEqual(library.search_loans(sample(), "zzz"), [])
        self.assertEqual(library.search_loans(sample(), "   "), [])


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "data", "loans.json")

    def tearDown(self):
        self.folder.cleanup()

    def test_missing_file_starts_with_sample_loans(self):
        loans = library.load_loans(self.path)
        self.assertEqual(len(loans), len(library.SAMPLE_LOANS))

    def test_save_then_load_round_trip(self):
        loans = sample()
        library.create_loan(loans, "Zinhle Radebe", "The Famished Road", "2026-11-05", TODAY)
        library.return_loan(loans, 1, TODAY)
        library.save_loans(loans, self.path)
        self.assertEqual(library.load_loans(self.path), loans)

    def test_old_v1_records_are_upgraded_on_load(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(library.SAMPLE_LOANS, handle)
        loan = library.load_loans(self.path)[0]
        self.assertIsNone(loan["returned_date"])
        self.assertEqual(loan["fine"], 0.0)

    def test_damaged_file_raises_loan_error(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("{ this is not json")
        with self.assertRaises(LoanError):
            library.load_loans(self.path)

    def test_save_leaves_no_temporary_files(self):
        library.save_loans(sample(), self.path)
        self.assertEqual(os.listdir(os.path.dirname(self.path)), ["loans.json"])


if __name__ == "__main__":
    unittest.main()
