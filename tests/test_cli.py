"""End-to-end tests: run the real program and type into it.

These automate the manual test cases from the PS07 Test & Debug report and the
PS09 updated test cases, so they are re-checked on every change.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(PROJECT_ROOT, "app", "main.py")
EXIT = "6"


class CliTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.data_file = os.path.join(self.folder.name, "loans.json")

    def tearDown(self):
        self.folder.cleanup()

    def run_program(self, *lines):
        """Start main.py, type each line followed by Enter, return what it printed."""
        env = dict(os.environ, BOOKSMART_DATA_FILE=self.data_file, BOOKSMART_TODAY="2026-08-01")
        result = subprocess.run(
            [sys.executable, MAIN], input="\n".join(lines) + "\n",
            capture_output=True, text=True, env=env, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout

    def saved_loans(self):
        with open(self.data_file, encoding="utf-8") as handle:
            return json.load(handle)

    def test_tc1_add_a_valid_loan_and_it_is_saved(self):
        out = self.run_program("1", "Lerato Ndlovu", "The Alchemist", "2026-12-01", "2", EXIT)
        self.assertIn("Loan added for Lerato Ndlovu - The Alchemist", out)
        self.assertEqual(self.saved_loans()[-1]["learner_name"], "Lerato Ndlovu")

    def test_loans_survive_a_restart(self):
        self.run_program("1", "Lerato Ndlovu", "The Alchemist", "2026-12-01", EXIT)
        out = self.run_program("2", EXIT)
        self.assertIn("Lerato Ndlovu", out)
        self.assertIn("4 loans", out)

    def test_ps09_tc2_blank_name_and_title_are_reprompted(self):
        out = self.run_program("1", "", "Ben", "", "Maths", "2026-09-01", EXIT)
        self.assertIn("This cannot be empty. Please enter a learner name.", out)
        self.assertIn("This cannot be empty. Please enter a book title.", out)
        self.assertIn("Loan added for Ben - Maths", out)

    def test_tc3_invalid_date_is_reprompted(self):
        out = self.run_program("1", "Ben", "Maths", "hello", "2026-09-01", EXIT)
        self.assertIn("Invalid date. Please use YYYY-MM-DD", out)
        self.assertIn("Loan added for Ben - Maths", out)

    def test_past_due_date_is_reprompted(self):
        out = self.run_program("1", "Ben", "Maths", "2020-01-01", "2026-09-01", EXIT)
        self.assertIn("cannot be in the past", out)

    def test_tc4_non_number_at_menu(self):
        out = self.run_program("x", "9", EXIT)
        self.assertEqual(out.count("Please enter a number from 1 to 6."), 2)
        self.assertIn("Goodbye!", out)

    def test_tc2_returning_an_already_returned_book_bug_b1(self):
        out = self.run_program("3", "3", EXIT)
        self.assertIn("This book is already returned.", out)
        self.assertNotIn("Things Fall Apart has been returned.", out)

    def test_tc5_return_a_late_book_shows_fine(self):
        out = self.run_program("3", "1", EXIT)
        self.assertIn("Long Walk to Freedom has been returned.", out)
        self.assertIn("92 day(s) late. Fine due: R 184.00", out)
        self.assertEqual(self.saved_loans()[0]["fine"], 184.0)

    def test_return_with_bad_number(self):
        out = self.run_program("3", "abc", "3", "99", EXIT)
        self.assertIn("Please type a number.", out)
        self.assertIn("That number is not on the list.", out)

    def test_ps09_tc3_tc4_overdue_report_before_and_after_return(self):
        out = self.run_program("4", "3", "1", "4", EXIT)
        self.assertIn("OVERDUE #1: Thabo Mokoena - Long Walk to Freedom", out)
        self.assertIn("92 day(s) late", out)
        self.assertIn("No overdue loans.", out)

    def test_search(self):
        out = self.run_program("5", "python", "5", "nobody", EXIT)
        self.assertIn("Aisha Khan", out)
        self.assertIn("No loans match 'nobody'.", out)

    def test_end_of_input_exits_cleanly(self):
        out = self.run_program()  # user presses Ctrl+D straight away
        self.assertIn("Goodbye!", out)

    def test_damaged_data_file_is_kept_and_program_still_starts(self):
        with open(self.data_file, "w", encoding="utf-8") as handle:
            handle.write("not json")
        out = self.run_program("2", EXIT)
        self.assertIn("WARNING:", out)
        self.assertIn("No loans recorded yet.", out)
        self.assertTrue(os.path.exists(self.data_file + ".damaged"))


if __name__ == "__main__":
    unittest.main()
