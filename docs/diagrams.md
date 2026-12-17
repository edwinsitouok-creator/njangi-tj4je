# System
```mermaid
flowchart LR
  S[Secretary] -->|payment, join, swap, query| P[Program]
  N[(CSV notebook)] --> L[Loader and cleaning] --> P
  P --> H1[Hash: code to Member]
  P --> H2[Hash: member+round to Account]
  P --> H3[Hash: receipt fingerprints]
  P --> Q[Linked queue: waiting turns]
  Q -->|pop head at round close| D[Served list]
```
# Structure
```mermaid
flowchart LR
  head((head)) --> A[M01] <--> B[M02] <--> C[M03] <--- tail((tail))
  T["members table"] -. "M02.node" .-> B
```
