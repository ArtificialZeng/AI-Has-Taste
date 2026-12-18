"""Second count for each individual diagram, by Boolean satisfiability.
Make one variable per edge, with the vertex degree and cell count constraints.
No use of top-row propagation or of conditions linking different solutions.
"""

from pathlib import Path
from pysat.solvers import Solver
from itertools import product
from collections import Counter
from verify import solve, read, lengths, signature, orbit
import sys


def sat(board):
    m, n = len(board), len(board[0])
    around = {}
    ids = {}
    for i, j in product(range(m + 1), range(n + 1)):
        v = i, j
        around[v] = []
        for r, c in [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]:
            if 0 <= r <= m and 0 <= c <= n:
                e = tuple(sorted([v, (r, c)]))
                around[v].append(ids.setdefault(e, len(ids) + 1))

    def require(s, variables, valid):
        for bits in product((0, 1), repeat=len(variables)):
            if sum(bits) not in valid:
                s.add_clause([-x if b else x for b, x in zip(bits, variables)])

    with Solver(name="glucose4") as s:
        for incident in around.values():
            require(s, incident, {0, 2})
        for i, j in product(range(m), range(n)):
            a, b, c, d = (i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)
            require(s, [ids[a, b], ids[c, d], ids[a, c], ids[b, d]], {board[i][j]})
        while s.solve():
            x = s.get_model()
            s.add_clause([-i for i in x])
            yield frozenset(e for e, index in ids.items() if x[index - 1] > 0)


def cycles(es):
    # Count edges per connected component by merging vertex labels.
    groups = {}
    for a, b in es:
        u = groups.get(a, {a})
        v = groups.get(b, {b})
        w = u | v
        for x in w:
            groups[x] = w
    return tuple(sorted(len(g) for g in set(map(frozenset, groups.values()))))


def check(a):
    rows = dict(solve(a))
    assert set(rows.values()) == set(sat(a))
    assert all(
        signature(e, len(a), len(a[0])) == a and cycles(e) == lengths(e)
        for e in rows.values()
    )
    return rows


def toggle():
    a = read("m6_12x12.txt")
    b = read("case5_3_10_12x12.txt")
    assert b[5:] == a[5:] and b not in orbit(a)
    src, dest = check(a), check(b)
    change = set()
    for i, j in [(2, 8), (2, 9), (3, 7), (3, 10), (4, 11)]:
        w, x, y, z = (i - 1, j - 1), (i - 1, j), (i, j - 1), (i, j)
        change ^= {(w, x), (y, z), (w, y), (x, z)}
    assert len(change) == 18
    assert len(src) == 6 and len(dest) == 5
    for seed, e in src.items():
        p = e ^ change
        assert signature(p, 12, 12) == b
        if seed in dest:
            assert p == dest[seed]
            print("toggle", seed, cycles(p))
        else:
            deg = Counter(x for edge in p for x in edge)
            assert {v for v, d in deg.items() if d == 4} == {(3, 7), (4, 10)}
            print("toggle", seed, "degree 4 at (3,7) and (4,10) [vertices from 0]")


if __name__ == "__main__":
    toggle()
    for name in sys.argv[1:] or sorted(Path("examples").glob("*.txt")):
        a = read(name)
        rows = check(a)
        w, s = len(rows), sum(len(cycles(e)) == 1 for e in rows.values())
        print(name, "weak", w, "strong", s, "OK, identical edge sets")
        if Path(name).name.startswith("example-"):
            assert (w, s) == tuple(map(int, Path(name).stem.split("-")[-2:]))
