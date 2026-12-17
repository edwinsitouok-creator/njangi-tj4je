Anonymity code: TJ4JE

# Njangi manager

## Context
A rotating savings group: members pay each round, one member receives the pot,
latecomers are fined, and "who paid when" causes disputes.

## Model
Entities: Member, Round (due date), Receipt, Account (member x round), Pot, Turn.
Assumptions: docs/HYPOTHESES.md. Diagrams: docs/diagrams.md.
Success indicator: any "did X pay round r, and when?" question is answered from
the recorded receipts, and 0 duplicate receipts are counted.

## Structure
Hand-written hash table (separate chaining) + doubly linked queue of turns.

| Operation | Cost |
|---|---|
| find member / record payment / duplicate check | O(1) average |
| next beneficiary / close round | O(1) |
| swap two turns / join / remove a turn | O(1) average |
| history of one member (h receipts) | O(1 + h) |
| list unpaid for a round | O(n) |
| load N lines | O(N) average |
| memory | O(n + N) |

## Run
    python3 src/main.py
    python3 src/main.py history M01
    python3 -m unittest discover -s tests -v
    python3 src/bench.py

## Measurements (paste the output of bench.py)
[table]

Reading: naive work per payment is O(n) scan + O(n log n) re-sort, so it grows a
little more than 10 times when n grows 10 times. Ours is O(1) average, so it
should stay roughly flat (memory cache effects can raise it slightly).
Write what YOUR table shows.

## Results (paste the main points of main.py)
[results]

## Limits
- Hash worst case is O(n) if many keys collide.
- Data is kept in memory and rebuilt from CSV at each run.
- One group and one cycle at a time.
- A joiner's catch-up money is settled outside the program.
