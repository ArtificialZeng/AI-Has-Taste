"""Exhaustive search for possible relative top rows of k weak solutions.
For each XOR pattern, we make all vertex and face degree/count constraints on
the edges of one reference solution. These are clauses of at most 4 literals.
All other solutions are obtained by XORing their respective differences.
"""

import sys
import itertools
from pysat.solvers import Solver


def grid(n):
    # One-based literal IDs, order is row by row, H then V
    H = lambda i, j: 1 + i * (2 * n + 1) + j
    V = lambda i, j: H(i, n + j)
    inc = [
        [
            e
            for e in [
                H(i, j - 1) if j else 0,
                H(i, j) if j < n else 0,
                V(i - 1, j) if i else 0,
                V(i, j) if i < n else 0,
            ]
            if e
        ]
        for i in range(n + 1)
        for j in range(n + 1)
    ]
    cells = [
        [H(i, j), H(i + 1, j), V(i, j), V(i, j + 1)] for i in range(n) for j in range(n)
    ]
    return inc, cells


def mask(n, t):
    # Represent as a bit vector, least significant bit = first horizontal edge
    h = t
    v = 0
    out = 0
    for i in range(n + 1):
        out |= h << (i * (2 * n + 1))
        v ^= h ^ (h << 1)
        if i == n:
            assert v == 0
            return out
        out |= v << (i * (2 * n + 1) + n)
        h ^= (v ^ (v >> 1)) & ((1 << n) - 1)


def run(n, upto, cap=3):
    inc, cells = grid(n)
    vs, cs = [], []
    for tables, fields in [(vs, inc), (cs, cells)]:
        for f in fields:
            opts = list(itertools.product((0, 1), repeat=len(f)))
            clauses = {b: tuple(-e if x else e for x, e in zip(b, f)) for b in opts}
            tab = {}
            for b in opts:
                if sum(b) % 2:
                    continue
                idx = sum(1 << (e - 1) for x, e in zip(b, f) if x)
                if tables is vs:
                    tab[idx] = [
                        clauses[p]
                        for p in opts
                        if (sum(p) in (0, 2) and sum(x ^ y for x, y in zip(p, b)) == 4)
                        or (not idx and sum(p) not in (0, 2))
                    ]
                elif not idx:
                    tab[idx] = [clauses[p] for p in opts if sum(p) > cap]
                else:
                    # Equal cell count iff exactly half the flipped edges were selected.
                    flipped = [e for x, e in zip(b, f) if x]
                    tab[idx] = [
                        tuple(-e if x else e for e, x in zip(flipped, p))
                        for p in itertools.product((0, 1), repeat=len(flipped))
                        if sum(p) * 2 != len(flipped)
                    ]
            tables.append((sum(1 << (e - 1) for e in f), tab))

    def clauses(t):
        a = mask(n, t)
        return list(
            itertools.chain.from_iterable(
                tab[a & idx] for idx, tab in vs + cs if (a & idx) or t == 0
            )
        )

    cache = {0: clauses(0)}

    def possible(t):
        with Solver(name="cadical195", bootstrap_with=cache[0]) as s:
            for x in t:
                s.append_formula(cache[x])
            return s.solve()

    def reverse(t):
        return int(format(t, "0%db" % n)[::-1], 2)

    rev = list(map(reverse, range(1 << n)))

    # Choose each solution in turn as the reference. Also allow a
    # left-right reflection, which reverses each word.
    def canon(t):
        return min(
            tuple(sorted(i ^ x for i in w))
            for w in (t, tuple(rev[j] for j in t))
            for x in w
        )

    prev = {(0,)}
    pairs = None
    for k in range(2, upto + 1):
        todo = set()
        for t in prev:
            opts = range(1, 1 << n) if pairs is None else pairs
            for x in opts:
                if x in t:
                    continue
                if k >= 3 and any((y ^ x) not in pairs for y in t):
                    continue
                w = t + (x,)
                if k >= 4 and any(
                    canon(w[:i] + w[i + 1 :]) not in prev for i in range(k - 1)
                ):
                    continue
                todo.add(canon(w))
        print(n, k, len(todo), "to test", flush=True)
        found = set()
        for t in sorted(todo):
            if k == 2:
                cache[t[1]] = clauses(t[1])
            if possible(t[1:]):
                found.add(t)
            elif k == 2:
                del cache[t[1]]
        if k == 2:
            pairs = {i for t in found for i in [t[1], rev[t[1]]]}
            print("nonzero differences", len(pairs))
            for x in pairs:
                if x not in cache:
                    cache[x] = clauses(x)
        print(n, k, len(found), "feasible up to translation and reversal", flush=True)
        with open(f"sets-{n}-{cap}-{k}.txt", "w") as f:
            for t in sorted(found):
                print(*t, file=f)
        if not found:
            break
        prev = found


if __name__ == "__main__":
    run(*map(int, sys.argv[1:]))
