# Data sources  (replace every [ ] with the truth)
- Supplied by (role only): [e.g. the secretary of a neighbourhood njangi]
- Where: [town / quarter]        - When: [date collected]
- How: [copied from the notebook / photos of pages transcribed by hand (photos not stored here) / interview]
- Agreement: the person agreed to the anonymised use of these figures: [yes, date]
- Anonymisation: names replaced by codes M01, M02, ...; no phone numbers or
  Mobile Money IDs copied; the code/name table is not stored in this repository.
  Codes were given in alphabetical order of the real names (done offline);
  the turn order is the order of the lines in members.csv.

## Files
- config.csv: contribution (FCFA), fine (FCFA), rounds_closed (pots already handed out)
- members.csv: one code per line, IN TURN ORDER
- rounds.csv: round number, due date (YYYY-MM-DD)
- payments.csv: member, round, date, amount, method (cash/momo)
  Copy the flaws as they are in the notebook (empty cells, repeated lines).

## Flaws found and handling  (fill from `python3 src/main.py`)
| Flaw | Line(s) | Handling |
|---|---|---|
| Missing amount or member | | rejected, reported |
| Missing round | | rejected, reported |
| Missing date | | kept, no fine (lateness cannot be proved) |
| Repeated receipt | | second copy rejected |
| Amount above contribution | | rejected (see ADAPTATION.md) |
| Code typed with spaces / lower case | | normalised |
