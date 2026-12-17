"""Run on the real data:  python3 src/main.py [history CODE]"""
import os
import sys

from loader import load

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


def main():
    nj, report = load(DATA)
    print("== Data cleaning report ==")
    for line in report:
        print(" ", line)
    print("Active members:", nj.active_count, "| rounds closed:", nj.closed)
    for r in range(1, nj.closed + 1):
        print("Round %d -> %s, pot %d FCFA" %
              (r, nj.beneficiary.get(str(r)).code,
               nj.collected.get(str(r), 0)))
    current = nj.closed + 1
    if str(current) in nj.due:
        print("Unpaid for round %d:" % current, " ".join(nj.unpaid(current)))
    print("Next beneficiary:", nj.next_beneficiary())
    total_fines = 0
    for m in nj.order:
        for r in range(1, current + 1):
            acc = nj.account(m.code, r)
            if acc is not None:
                total_fines += acc.fine
    print("Fines recorded:", total_fines, "FCFA")
    if len(sys.argv) == 3 and sys.argv[1] == "history":
        for rnd, on, amount, method in nj.history(sys.argv[2].upper()):
            print("  round %s  %s  %d  %s" % (rnd, on or "no date",
                                              amount, method))


if __name__ == "__main__":
    main()
