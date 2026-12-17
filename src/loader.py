"""CSV loading and cleaning. Every rejected line is reported with its reason."""
import csv
import os
from datetime import date

from njangi import Njangi


def read(folder, name):
    with open(os.path.join(folder, name), newline="", encoding="utf-8-sig") as f:
        for line, row in enumerate(csv.DictReader(f), start=2):
            yield line, row


def clean(row, field):
    return (row.get(field) or "").strip()


def iso(text):
    """Return text if it is a valid YYYY-MM-DD date, else raise."""
    date.fromisoformat(text)
    return text


def load(folder, **options):
    config = None
    for _, row in read(folder, "config.csv"):
        config = row
    if config is None or not clean(config, "contribution"):
        raise SystemExit("Fill data/config.csv first.")
    nj = Njangi(int(config["contribution"]), int(config["fine"]), **options)
    report = []
    for line, row in read(folder, "members.csv"):     # file order = turn order
        try:
            nj.join(clean(row, "member").upper())
        except ValueError as e:
            report.append("members.csv line %d: %s" % (line, e))
    for _, row in read(folder, "rounds.csv"):
        nj.add_round(int(row["round"]), iso(clean(row, "due_date")))
    for line, row in read(folder, "payments.csv"):
        try:
            code = clean(row, "member").upper()
            rnd, amount = clean(row, "round"), clean(row, "amount")
            if not code or not amount:
                raise ValueError("missing member or amount")
            paid_on = clean(row, "date")
            if paid_on:
                iso(paid_on)
            else:
                report.append("payments.csv line %d: WARNING no date, kept "
                              "without fine" % line)
            apply_payment(nj, code, rnd, paid_on, int(amount),
                          clean(row, "method").lower() or "unknown")
        except ValueError as e:
            report.append("payments.csv line %d: REJECTED %s" % (line, e))
    for _ in range(int(clean(config, "rounds_closed") or 0)):
        nj.close_round()
    return nj, report


def apply_payment(nj, code, rnd, paid_on, amount, method):
    if not rnd:
        raise ValueError("missing round")
    nj.pay(code, int(rnd), paid_on, amount, method)
