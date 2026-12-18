"""Count weak and strong solutions by reconstructing from the top row.
Python 3 standard library. Rows and columns in printed clues start at one.
"""

from pathlib import Path
import sys
from collections import defaultdict


def read(name):
    path = Path(name)
    if not path.exists():
        path = Path(__file__).resolve().parent / "examples" / path
    rows = path.read_text().split()
    assert len({len(r) for r in rows}) == 1
    return tuple(tuple(map(int, r)) for r in rows)


def solve(a):
    m, n = len(a), len(a[0])
    for seed in range(1 << n):
        h = [(seed >> (n - 1 - j)) & 1 for j in range(n)]
        v = [0] * (n + 1)
        edges = set()
        for i in range(m + 1):
            for j, x in enumerate(h):
                if x:
                    edges.add(((i, j), (i, j + 1)))
            # Enforce even vertex degree. Only one outgoing edge is undecided.
            d = [x + y + z for x, y, z in zip([0] + h, h + [0], v)]
            if 3 in d:
                break
            if i == m:
                if all(x % 2 == 0 for x in d):
                    yield format(seed, "0%db" % n), frozenset(edges)
                break
            v = [x % 2 for x in d]
            for j, x in enumerate(v):
                if x:
                    edges.add(((i, j), (i + 1, j)))
            h = [c - x - y - z for c, x, y, z in zip(a[i], h, v, v[1:])]
            if min(h) < 0 or max(h) > 1:
                break


def lengths(edges):
    adj = defaultdict(set)
    for x, y in edges:
        adj[x].add(y)
        adj[y].add(x)
    if any(len(v) != 2 for v in adj.values()):
        return None
    sizes = []
    while adj:
        v = next(iter(adj))
        l = 0
        while v in adj:
            ns = adj.pop(v)
            l += 1
            v = next((x for x in ns if x in adj), None)
        sizes.append(l)
    return tuple(sorted(sizes))


def signature(edges, m, n):
    a = [[0] * n for _ in range(m)]
    for (i, j), (k, l) in edges:
        assert i <= k and j <= l and k - i + l - j == 1
        for r, c in [(i, j), (i - (i == k), j - (j == l))]:
            if 0 <= r < m and 0 <= c < n:
                a[r][c] += 1
    return tuple(map(tuple, a))


def orbit(a):
    s = set()
    for _ in range(4):
        s.update([a, a[::-1]])
        a = tuple(zip(*a[::-1]))
    return s


def show(a):
    return "\n".join("".join(map(str, row)) for row in a)


def check(a):
    data = {}
    for seed, edges in solve(a):
        assert signature(edges, len(a), len(a[0])) == a
        sizes = lengths(edges)
        assert sizes is not None
        data[seed] = sizes
    print(
        "weak",
        len(data),
        "strong",
        sum(len(l) == 1 for l in data.values()),
        "component lengths by top row",
    )
    for seed, sizes in data.items():
        print(seed, "+".join(map(str, sizes)))
    return data


if __name__ == "__main__":
    for f in sys.argv[1:] or [
        "example-12-5-4.txt",
        "m6_12x12.txt",
        "m5_13x13.txt",
        "m6_13x13.txt",
        "case5_3_10_12x12.txt",
    ]:
        print(f)
        check(read(f))
