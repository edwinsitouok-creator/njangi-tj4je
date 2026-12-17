"""Naive vs our design:  python3 src/bench.py [1 10 100]
n = number of members in data/members.csv; larger sizes are synthetic copies.
Reports the mean time of ONE payment, over at most SAMPLE payments."""
import os
import sys
import time

from loader import read, clean
from naive import Naive
from njangi import Njangi

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
SAMPLE = 100


def measure(n, contribution):
    codes = ["M%07d" % i for i in range(n)]
    picks = [codes[(i * 7919) % n] for i in range(min(SAMPLE, n))]
    best_naive = best_ours = float("inf")
    for _ in range(3):                        # best of 3
        naive = Naive(codes)
        t = time.perf_counter()
        for c in picks:
            naive.pay(c, contribution)
        best_naive = min(best_naive, time.perf_counter() - t)
        nj = Njangi(contribution, 0, max_members=n)
        for c in codes:
            nj.join(c)
        nj.add_round(1, "2026-01-01")
        t = time.perf_counter()
        for c in picks:
            nj.pay(c, 1, "2026-01-01", contribution, "cash")
            nj.next_beneficiary()
        best_ours = min(best_ours, time.perf_counter() - t)
    k = len(picks)
    return best_naive / k * 1e6, best_ours / k * 1e6


def main():
    base = sum(1 for _ in read(DATA, "members.csv"))
    if base == 0:
        raise SystemExit("Fill data/members.csv first.")
    contribution = 0
    for _, row in read(DATA, "config.csv"):
        contribution = int(clean(row, "contribution"))
    factors = [int(x) for x in sys.argv[1:]] or [1, 10, 100]
    print("| factor | n | naive (us/payment) | ours (us/payment) | speed-up |")
    print("|---|---|---|---|---|")
    for f in factors:
        a, b = measure(base * f, contribution)
        print("| %dn | %d | %.1f | %.2f | x%.1f |" % (f, base * f, a, b, a / b))


if __name__ == "__main__":
    main()
