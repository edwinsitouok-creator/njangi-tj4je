"""Figures to copy into the booklet (A1, A3):  python3 src/stats.py"""
import math
import os

from loader import load, read, clean

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


def main():
    nj, report = load(DATA)
    rows = sum(1 for _ in read(DATA, "payments.csv"))
    accepted = sum(m.history.size for m in nj.order)
    rounds = sum(1 for _ in read(DATA, "rounds.csv"))
    late = partial = 0
    for _, row in read(DATA, "payments.csv"):
        d, r = clean(row, "date"), clean(row, "round")
        a = clean(row, "amount")
        if d and r and nj.due.get(r) and d > nj.due.get(r):
            late += 1
        if a.isdigit() and int(a) < nj.contribution:
            partial += 1
    n = nj.order.size
    per_round = accepted / max(rounds, 1)
    print("n (members)                 :", n)
    print("payment rows / accepted     :", rows, "/", accepted)
    print("rejected lines              :", sum("REJECTED" in x for x in report))
    print("lines without date          :", sum("WARNING" in x for x in report))
    print("late rows                   :", late)
    print("partial rows                :", partial)
    print("rounds listed               :", rounds)
    print("payments per round (mean)   : %.1f" % per_round)
    print("A3, one round of the intern's solution:")
    scan = per_round * n
    sort = per_round * n * math.log2(max(n, 2))
    print("  full scans : %.1f x %d = %.0f elements" % (per_round, n, scan))
    print("  re-sorts   : %.1f x %d x log2(%d) = about %.0f comparisons"
          % (per_round, n, n, sort))
    print("  our design : about %.0f hash look-ups" % per_round)
    print("Turn order in members.csv:",
          " ".join(m.code for m in nj.order))
    letters = [m.code for m in nj.order]
    print("First in turn order:", letters[0] if letters else "-")


if __name__ == "__main__":
    main()
