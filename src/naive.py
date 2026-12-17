"""The intern's solution, kept only as a baseline for the measurements."""


def merge_sort(a):
    if len(a) < 2:
        return a
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i][0] <= right[j][0]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:]


class Naive:
    def __init__(self, codes):
        # record = [name, amount paid, turn number]
        self.a = merge_sort([[c, 0, t] for t, c in enumerate(codes)])

    def pay(self, code, amount):
        found = None
        for rec in self.a:            # full scan, no early stop
            if rec[0] == code:
                found = rec
        found[1] += amount
        by_turn = merge_sort([[r[2], r] for r in self.a])   # re-sort by turn
        return by_turn[0][1][0]
