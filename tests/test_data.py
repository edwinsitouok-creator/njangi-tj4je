"""Edge cases taken from the real CSV files in data/."""
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from loader import load, read, clean    # noqa: E402

DATA = os.path.join(ROOT, "data")


class RealData(unittest.TestCase):
    def setUp(self):
        self.rows = [r for _, r in read(DATA, "payments.csv")]
        self.assertGreaterEqual(len(self.rows), 30, "need 30 real records")
        self.nj, self.report = load(DATA)

    def test_no_account_above_contribution(self):
        for m in self.nj.order:
            for _, r in read(DATA, "rounds.csv"):
                acc = self.nj.account(m.code, int(r["round"]))
                if acc:
                    self.assertLessEqual(acc.paid, self.nj.contribution)

    def test_every_missing_value_is_reported(self):
        for i, r in enumerate(self.rows, start=2):
            if not (clean(r, "amount") and clean(r, "member")
                    and clean(r, "date")):
                tag = "payments.csv line %d:" % i
                self.assertTrue(any(x.startswith(tag) for x in self.report))

    def test_repeated_rows_are_rejected(self):
        for i, r in enumerate(self.rows):
            if r in self.rows[:i]:
                tag = "payments.csv line %d: REJECTED" % (i + 2)
                self.assertTrue(any(x.startswith(tag) for x in self.report))

    def test_one_pot_per_member(self):
        winners = [self.nj.beneficiary.get(str(r)).code
                   for r in range(1, self.nj.closed + 1)]
        for i, w in enumerate(winners):
            self.assertNotIn(w, winners[:i])


if __name__ == "__main__":
    unittest.main()
