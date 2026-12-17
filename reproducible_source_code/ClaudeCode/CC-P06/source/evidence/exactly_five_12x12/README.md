# No 12×12 diagram has exactly five solutions

Computed on 18 December 2026. This is Proposition 4 of the revised manuscript. Sizes are in cells.

**Result.** Up to rotation and reflection, `../found/m6_12x12.txt` (six solutions) is the only fully clued 12×12 diagram
with five or more solutions. So no 12×12 diagram has exactly five, and the least area of a diagram with exactly five
solutions is **169**, attained by `../found/m5_13x13.txt`.

| | `xsearch.c` (threshold 5) | `../referee/msearch4.c` (P = 4) |
|---|---|---|
| Completed | 16,442,455 of 16,442,455 subtasks | 120 of 120 jobs |
| Nodes | 300,582,493,582 | 184,722,157,494, counting nodes repeated across jobs |
| Closed loops reached | 226,536 | 226,536 |
| Diagrams with five or more solutions | 4, each with exactly 6 | the same 4, each with exactly 6 |
| Wall time on an Apple M3 Pro, 12 threads or processes | 2853 s | 1016 s |

The 4 diagrams are the six-solution diagram and its images under symmetry. Each solution of a diagram is reached once, so
the logs contain 24 hits.

## Why the search is complete

Two solutions of one diagram differ by a totally even set, and these sets form a space T of dimension 12 here. The program
builds a loop L edge by edge and keeps the sets E in T for which L△E can still have the same clues and degrees 0 or 2.
If a diagram has k ≥ 5 solutions, then for each of them at least k sets (with E = 0) survive along the whole path to it.
So cutting a branch when fewer than 5 survive loses nothing. The only other cut is when L closes a cycle while another
path is still open, which cannot become a single loop. At each complete loop, every surviving L△E is checked in full.
There are no time or node limits.

## Why 169

Five or more solutions require gcd(m+1, n+1) ≥ 4. Below 144 cells they are excluded by Proposition 3 of the manuscript.
From 144 to 168 cells the shapes with gcd ≥ 4 are 12×12 and 3×51, 3×55, 4×39, 5×29, 6×27, 7×23, 11×15. The seven
non-square shapes have no diagram with five or more solutions: see `logs/shapes_144_to_171.log`, and
`../referee/rect/` for the referee's earlier runs.

## Files

| File | Purpose |
|---|---|
| `xsearch.c`, `run.sh` | The search: `./run.sh 12 12 5` (about 50 minutes on 12 threads) |
| `run_referee.sh` | The same search with the referee's program |
| `shapes_144_to_171.sh` | The non-square shapes with 144 to 171 cells, in both sweep directions |
| `brute.cpp`, `validate.sh` | Validation of `xsearch.c` against an enumeration of all loops, up to 6×6 (487,150,335 loops) |
| `recount.py`, `recount_hits.py` | Recounts by backtracking and by a scan of all totally even sets |
| `orb.py` | Counts symmetry classes in a square search output, e.g. `o_12_12_5.txt` |
| `logs/` | The outputs; the 120 jobs are concatenated in job order |

## Limitations

This is a computer-assisted result, and no human expert has checked it. `xsearch.c` was written by Claude (Anthropic) in a
later session, before it opened the other programs but after it had been given a description of the referee's method. It
shares no code with `msearch4.c`, but both prune by the same idea, described above. The brute-force validation does not use that idea, but it reaches only 36 cells.
