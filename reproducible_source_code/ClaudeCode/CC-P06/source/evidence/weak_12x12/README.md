# Weak solutions of fully clued 12 × 12 Slitherlink diagrams

**Zijian Zeng** · Supplement to [CC-P06, Proposition 4](../../../README.md) · 18 December 2026

The diagram with six single loops is unique up to symmetry among 12 × 12 diagrams with more than four **strong** solutions. Uniqueness fails for **weak** solutions, even if we require that at least one solution be strong.

[Illustrated note (PDF, three pages)](weak-solutions.pdf) · [One-file verifier](verify.py) · [Saved counts](logs/comparison.log)

## A counterexample that can be checked on its own

A diagram has 12 × 12 cells, so its grid has 13 × 13 vertices. Each digit specifies the number of selected sides of its cell. In a weak solution every vertex has degree zero or two. In a strong solution the selected edges also form a single cycle. Every strong solution counts as weak.

The following [diagram](examples/example-12-5-4.txt) has **five weak solutions, four of them strong**. Rotations and reflections preserve both counts, so it cannot be equivalent to the [six-loop example](examples/m6_12x12.txt).

```text
321222222223
222213222222
222211122222
212221122222
201222222222
211122221122
123222221132
122222222112
122221122222
122221112221
222232311222
322222222223
```

| Top edges, left to right (1 = selected) | Cycle lengths |
|---|---|
| 100011111101 | 148 |
| 100011111111 | 148 |
| 100110111101 | 8 + 8 + 26 + 30 + 76 |
| 110011111101 | 148 |
| 110011111111 | 148 |

**Why this short check suffices.** Try each of the 4,096 top rows. At a vertex let d be the number of selected edges entering from the left, right and above. The downward edge must be absent, present or absent for d = 0, 1 or 2, respectively. Reject d = 3. Subtract the two vertical edges and the upper horizontal edge from each cell's clue to obtain its lower edge. Reject values outside {0,1}. At the bottom boundary test all degrees directly. This procedure has no further choices. The five rows in the table are exactly those that survive, and following their cycles gives the listed lengths.

Run this from the directory containing this file. Only the Python standard library is needed.

```sh
python3 verify.py examples/example-12-5-4.txt
```

A separate [SAT check](crosscheck.py) uses a variable for each of the 312 edges and explicitly forbids all invalid local assignments. It recovers exactly the same edge sets. The [row-by-row output](logs/rows.log) also includes both earlier 13 × 13 examples. The disconnected solution of the one with five strong solutions has cycle lengths 10, 10, 18, 18 and 124.

## Census for clues 0, 1, 2, 3

Each entry counts diagrams up to all eight symmetries of the square. W counts weak solutions and S counts strong solutions. The column S = 0 includes diagrams for which no single loop realizes the clues.

| W / S | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 8,960,398 | 14,562 | 3,083 | 69 | 54 | 0 | 0 |
| 6 | 1,846,054 | 2,092 | 2,032 | 5 | 282 | 0 | 1 |
| 7 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| 8 | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| 9 | 60 | 0 | 0 | 0 | 0 | 0 | 0 |

There are **10,828,714 classes** with W ≥ 5. Exactly **22,180** admit at least one strong solution. Of these, 17,768 have W = 5 and 4,412 have W = 6. The unique class with S ≥ 5 has (W,S) = (6,6). None has W ≥ 10. The [examples](examples/) include a representative named `example-12-W-S.txt` for each of the 14 nonzero entries. See the [two counts side by side](logs/comparison.log) and [individual checks](logs/verified.log).

## Why the search covers every diagram

### 1. Differences and feasible families

The symmetric difference of two weak solutions to the same diagram has even parity at every vertex and around every cell. These are the totally even sets of [Beluhov, *Slitherlink Signatures*](https://arxiv.org/abs/2308.08798). For differences, the propagation above works modulo two, now also at the cells. Thus a difference is determined by its top row. The program checks the bottom boundary. The map from the top word to the corresponding edge mask is linear over the two-element field.

For any k distinct solutions, record their top words after XOR with one of them. The resulting set T contains 0. Changing the reference translates T by XOR with one of its members. Reflecting left to right reverses all words. Use the lexicographically least sorted representative under these operations. Internally bit 0 is the leftmost edge in the difference search. In the printed solutions the leftmost digit always denotes the leftmost edge.

[diffsets.py](diffsets.py) extends each feasible family of size k − 1 by one new word. It checks pair differences and requires every deletion to be feasible. These tests cannot lose a valid family. Given any such family, normalize a deletion, apply the same transformation to its omitted word and add that word back. This is one of the extensions tested.

For each candidate the SAT variables describe a reference edge set. XOR with every difference must give degrees 0 or 2. On a cell whose boundary contains r flipped edges the clue stays equal exactly when r/2 of those edges were selected. These clauses together with the clue bound on the reference are necessary and sufficient. The [candidate log](logs/candidates.log) gives 1,029, 718, 279, 72, 8 and 0 feasible families for k = 5 through 10, respectively. A diagram with ten or more weak solutions would yield a feasible ten-element family.

### 2. Direct count by extension

For each feasible five-element family, [survey.cpp](survey.cpp) tabulates the allowed patterns on the incident edges of every vertex and cell, including the boundary conditions. Propagate all forced bits, reject empty tables and branch on both values of the next free bit. Every complete assignment specifies a reference edge set and hence a diagram and five marked solutions.

A nonzero XOR translation fixes no five-element set since it pairs all elements. Each marked set therefore has exactly one reference giving its chosen representative before reversal. A family with a distinct reflected translation class gets weight two. All additional solutions occur among extensions obtained from the six-element families by considering every reference, omission and reversal. Each extension is checked on the actual edges. A union-find test counts the strong solutions.

A diagram with W solutions occurs once per five-element subset after these weights, so divide by C(W,5). To count symmetry classes, also multiply each contribution by the number of symmetries preserving the clue array and divide by eight. This gives unit total weight to each orbit, even for symmetric diagrams. Both remainders in [the direct log](logs/survey.log) vanish in every row.

### 3. Second count by subset inversion

[audit.cpp](audit.cpp) and [subset.inc](subset.inc) count marked k-subsets for k = 5 through 9 without testing extensions. They visit the distinct reversal classes explicitly and divide by the number of XOR translations preserving each family. They trace cycles to test connectedness. For the symmetry count they retain only lexicographically minimal clue arrays, keeping all marked subsets of each retained array.

If N(W,S) is the number of diagrams in a bin, its contribution to the count of k-subsets containing exactly s strong solutions is

```text
N(W,S) × C(S,s) × C(W−S,k−s).
```

For W = k the factor is one when S = s and zero otherwise. [audit.py](audit.py) therefore recovers the counts by descending from k = 9 to 5 and subtracting the contributions already known. The [inverted counts](logs/audit.log) agree with the direct count for both labelled arrays and symmetry classes. Weighting the labelled counts by S gives 226,536 loops, the number of closed leaves in the [earlier strong-solution search](../exactly_five_12x12/logs/own_search.log).

**Scope of verification.** The two tallies share the candidate search and the local constraint enumerator. They check the treatment of multiplicities, connectivity and symmetry in different ways. The SAT exclusions have no archived proof certificates. The census is computer-assisted and has not been independently peer reviewed. The five-solution example can be verified without trusting the census. OpenAI Codex produced this supplement and its computations under the author's direction.

## Reproduction

Run the following commands from this directory. The first two use the standard library and the saved logs. The SAT checks and full rerun use Python 3.9 or later, python-sat with Glucose 4 and CaDiCaL 1.9.5, and a C++17 compiler (Clang or GCC). Use ordinary Python with assertions enabled. Tested with Python 3.13.5 and python-sat 1.9.dev15.

```sh
python3 verify.py
python3 compare.py
python3 -m pip install python-sat
python3 crosscheck.py
sh reproduce.sh
```

The script uses a fresh temporary directory and compares the outputs with the saved logs and all 14 representative diagrams. It prints the directory so the intermediate files can be inspected. Set `CXX=g++` to use GCC and `JOBS=2` to limit the audit to two workers. The default is clang++ and six workers. The first two columns in the raw tallies are W and S, followed by the labelled and orbit counts.

To rebuild the illustrated note, run `python3 make_note.py` with ReportLab installed (tested with 5.1.3). The drawings are generated from the computed edge sets. The PDF links to a fixed revision of the code and data.

## A local modification of the six-loop example

On each of the original six loops, toggle the four sides of cells (2,8), (2,9), (3,7), (3,10) and (4,11), using one-based row and column numbers from the upper left. A shared edge toggled twice cancels. All six yield the same [new clues](examples/case5_3_10_12x12.txt). The top row 110011000011 now gives degree four at two vertices. The other five yield three single loops and two unions of three cycles. A fresh top-row check shows these are all the weak solutions. The two diagrams agree in their last seven rows.
