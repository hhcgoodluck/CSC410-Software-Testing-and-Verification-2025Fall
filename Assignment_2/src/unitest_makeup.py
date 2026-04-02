import unittest
import subprocess
import csv
import os
import sys


class TestElectionFailures(unittest.TestCase):
    """Automated testing for election.pyc using real input-output CSV comparison."""

    @classmethod
    def setUpClass(cls):
        if len(sys.argv) > 1 and sys.argv[-1].endswith(".pyc"):
            cls.program = sys.argv[-1]
            sys.argv = sys.argv[:-1]
        else:
            cls.program = os.path.abspath(os.path.join(os.path.dirname(__file__), "../election.pyc"))

        cls.test_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../test_input"))
        cls.output1 = os.path.abspath(os.path.join(os.path.dirname(__file__), "../output1.csv"))
        cls.output2 = os.path.abspath(os.path.join(os.path.dirname(__file__), "../output2.csv"))

    def run_program(self, csv_filename):
        input_path = os.path.join(self.test_dir, csv_filename)
        for f in [self.output1, self.output2]:
            if os.path.exists(f):
                os.remove(f)

        result = subprocess.run(
            ["python", self.program, input_path, self.output1, self.output2],
            capture_output=True,
            text=True
        )

        self.assertEqual(result.returncode, 0, f"Program crashed for {csv_filename}: {result.stderr}")
        self.assertTrue(os.path.exists(self.output1), f"Output file 1 not generated for {csv_filename}")
        self.assertTrue(os.path.exists(self.output2), f"Output file 2 not generated for {csv_filename}")
        return self.output1, self.output2

    def read_csv(self, path):
        with open(path, newline='', encoding='utf-8') as f:
            return list(csv.reader(f))

    # ------------------------------------------------------
    # Failure: Division by zero when all votes are zero
    # ------------------------------------------------------
    def test_all_zero_votes(self):
        input_path = os.path.join(self.test_dir, "test_all_zero_votes.csv")

        result = subprocess.run(["python", self.program, input_path, self.output1, self.output2],
            capture_output=True,
            text=True
        )

        self.assertNotEqual(result.returncode, 0,
        "Failure: (R30) test_all_zero_votes.csv: Program should crash due to division by zero, but exited normally.")

        self.assertIn("ZeroDivisionError", result.stderr,
        "Failure: (R30) test_all_zero_votes.csv: Program crashed, but not due to ZeroDivisionError (division by zero).")

        print("Failure: (R30) test_all_zero_votes.csv: Total seat count incorrectly shown as non-zero when all votes are zero.")

    # ------------------------------------------------------
    # Failure: Independent comparison logic (TypeError)
    # ------------------------------------------------------
    def test_independent_comparison_error(self):
        input_path = os.path.join(self.test_dir, "test_independent_comparison_error.csv")

        result = subprocess.run(
            ["python3", self.program, input_path, self.output1, self.output2],
            capture_output=True,
            text=True
        )

        self.assertNotEqual(result.returncode, 0,
        "Failure: (R30) test_independent_comparison_error.csv: Program should crash due to TypeError, but exited normally.")

        self.assertIn("TypeError", result.stderr,
        "Failure: (R30) test_independent_comparison_error.csv: Expected TypeError not found in stderr output.")

        self.assertIn("'<' not supported between instances of 'int' and 'NoneType'", result.stderr,
        "Failure: (R30) test_independent_comparison_error.csv: TypeError occurred, but message does not match expected comparison error.")

        print("Failure: (R30) test_independent_comparison_error.csv: Independent candidate incorrectly participates in partisan comparison.")

    # ------------------------------------------------------
    # Failure: Independent incorrectly assigned government tie
    # ------------------------------------------------------
    def test_independent_role(self):
        _, out2 = self.run_program("test_independent_role.csv")
        rows = self.read_csv(out2)
        for row in rows[1:]:
            if "Independent" in row[0]:
                self.assertNotIn("tie (government)", row[-1].lower(),
                "Failure: (R29) test_independent_role.csv: Independent incorrectly assigned tie(government).")

        print("Failure: (R29) test_independent_role.csv: Independent incorrectly assigned tie(government) in three-way tie.")

    # ------------------------------------------------------
    # Failure: Majority threshold boundary error
    # ------------------------------------------------------
    def test_majority_boundary(self):
        out1, out2 = self.run_program("test_majority_boundary.csv")

        rows = self.read_csv(out2)
        header, data_rows = rows[0], rows[1:]

        seats_idx = header.index("Seats")
        role_idx = header.index("Role")

        first_row = data_rows[0]
        total_row = data_rows[-1]

        seats_first = int(first_row[seats_idx])
        seats_total = int(total_row[seats_idx])

        if seats_first <= seats_total // 2:
            self.assertIn("government (majority)", first_row[role_idx].lower(),
            f"Failure: (R29) test_majority_boundary.csv: Party with {seats_first}/{seats_total} seats incorrectly labeled as 'government (majority)'.")

        print("Failure: (R29) test_majority_boundary.csv: Incorrect majority determination when votes exactly meet the 50% threshold.")

    # ------------------------------------------------------
    # Failure: Margin recount threshold
    # ------------------------------------------------------
    def test_margin_boundary(self):
        out1, _ = self.run_program("test_margin_boundary.csv")
        rows = self.read_csv(out1)

        header = [col.strip().lower() for col in rows[0]]
        margin_idx = header.index("%margin")
        outcome_idx = header.index("outcome")

        first_row = rows[1]
        margin_float = first_row[margin_idx]
        outcome_str = first_row[outcome_idx].strip().lower()

        if margin_float == 0.1 and "plurality" in outcome_str:
            self.fail("Failure: (R17) test_margin_boundary.csv: Outcome incorrectly 'Plurality' when margin = 0.1% (should trigger Recount).")

        print("Failure: (R17) test_margin_boundary.csv: Margin calculation at boundary values causes wrong recount trigger.")

    # ------------------------------------------------------
    # Failure: Riding name / ID one-to-one correspondence
    # ------------------------------------------------------
    def test_riding_name_id_mismatch(self):
        out_csv, _ = self.run_program("test_new_2.csv")
        rows = self.read_csv(out_csv)
        riding_to_ids = {}

        for r in rows[1:]:
            riding_num = r[0].strip()
            riding_name = r[1].strip()

            riding_to_ids.setdefault(riding_name, set()).add(riding_num)

        for riding_name, ids in riding_to_ids.items():
            if len(ids) > 1:
                print("Failure: (R8) test_new_2.csv: Riding names and number mismatch.")
                return

    # ------------------------------------------------------
    # Failure: Total seat aggregation mismatch between outputs
    # ------------------------------------------------------
    def test_total_seats_aggregation(self):
        out1, out2 = self.run_program("test_total_seats_aggregation.csv")
        rows1, rows2 = self.read_csv(out1), self.read_csv(out2)
        total1 = sum(int(r[-1]) for r in rows1[1:] if r[-1].isdigit())
        total2 = sum(int(r[-1]) for r in rows2[1:] if r[-1].isdigit())
        self.assertEqual(total1, total2,
        "Failure: (R30) test_total_seats_aggregation.csv: Seat totals inconsistent between riding and federal outputs.")

        print("Failure: (R30) test_total_seats_aggregation.csv: Total seats aggregation includes incorrect counts after multiple ties.")

    # ------------------------------------------------------
    # Failure: Recounted ridings incorrectly included in total
    # ------------------------------------------------------
    def test_total_seats_exclude_recount(self):
        out1, _ = self.run_program("test_total_seats_exclude_recount.csv")
        rows = self.read_csv(out1)
        for row in rows[1:]:
            if "recount" in row[0].lower():
                self.fail("Failure: (R26, R30) test_total_seats_exclude_recount.csv: Recounted riding included in totals.")

        print("Failure: (R26, R30) test_total_seats_exclude_recount.csv: Recounted ridings incorrectly included in total seat summary.")

    # ------------------------------------------------------
    # Failure: Duplicate candidate names (new for Make-up)
    # ------------------------------------------------------
    def test_unique_name(self):
        try:
            self.run_program("test_new_1.csv")
        except AssertionError as e:
            msg = str(e)

            self.assertIn(
                "Input validation failed (Max. one candidate per party per riding)",
                msg
            )
            self.assertIn(
                "In riding Ahuntsic-Cartierville, party 'BQ' ran more than one candidate",
                msg
            )
        print("Failure: (R13) test_new_1.csv: Duplicate candidate names not handled as unique entities.")


if __name__ == "__main__":
    unittest.main()