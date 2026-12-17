import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from njangi import Njangi                      # noqa: E402
from structures import HashTable, LinkedList   # noqa: E402


def group(n=4):
    nj = Njangi(1000, 100)
    for i in range(1, n + 1):
        nj.join("M%02d" % i)
    for r in range(1, n + 1):
        nj.add_round(r, "2026-01-%02d" % (r * 7))
    return nj


class Structures(unittest.TestCase):
    def test_hash_grows_and_keeps_keys(self):
        h = HashTable(2)
        for i in range(200):
            h.put(str(i), i)
        self.assertEqual([h.get(str(i)) for i in range(200)], list(range(200)))
        self.assertIsNone(h.get("absent"))

    def test_empty_list(self):
        self.assertIsNone(LinkedList().pop_front())


class Rules(unittest.TestCase):
    def test_empty_group(self):
        nj = Njangi(1000, 100)
        self.assertIsNone(nj.next_beneficiary())

    def test_full_group(self):
        nj = group(40)
        with self.assertRaises(ValueError):
            nj.join("M99")

    def test_duplicate_member_and_receipt(self):
        nj = group()
        with self.assertRaises(ValueError):
            nj.join("M01")
        nj.pay("M01", 1, "2026-01-05", 500)
        with self.assertRaises(ValueError):
            nj.pay("M01", 1, "2026-01-05", 500)

    def test_partial_then_overpay(self):
        nj = group()
        nj.pay("M01", 1, "2026-01-05", 400)
        nj.pay("M01", 1, "2026-01-06", 600)
        with self.assertRaises(ValueError):
            nj.pay("M01", 1, "2026-01-07", 1)

    def test_tie_on_due_date_is_on_time(self):
        nj = group()
        nj.pay("M01", 1, "2026-01-07", 1000)
        nj.pay("M02", 1, "2026-01-08", 1000)
        self.assertEqual(nj.account("M01", 1).fine, 0)
        self.assertEqual(nj.account("M02", 1).fine, 100)

    def test_swap_and_rotation(self):
        nj = group()
        nj.swap("M01", "M03")
        self.assertEqual([nj.close_round() for _ in range(4)],
                         ["M03", "M02", "M01", "M04"])
        self.assertIsNone(nj.next_beneficiary())

    def test_cannot_swap_served(self):
        nj = group()
        nj.close_round()
        with self.assertRaises(ValueError):
            nj.swap("M01", "M02")

    def test_unpaid_and_arrears_reach_winner(self):
        nj = group()
        nj.pay("M02", 1, "2026-01-05", 1000)
        nj.close_round()
        self.assertEqual(list(nj.unpaid(1)), ["M01", "M03", "M04"])
        nj.pay("M03", 1, "2026-01-09", 1000)
        self.assertEqual(nj.member("M01").received, 2000)


if __name__ == "__main__":
    unittest.main()
