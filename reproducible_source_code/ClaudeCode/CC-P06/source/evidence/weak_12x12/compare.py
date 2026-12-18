"""Check both counts, and the number of loops reached by the older search."""

from pathlib import Path
from verify import read, orbit
import sys


def compare(first="logs/survey.log", second="logs/audit.log"):
    results = {}
    for l in Path(first).read_text().splitlines()[2:]:
        w, s, n, c, rem, i, j = l.split()
        assert (rem, i, j) == ("rem", "0", "0")
        results[int(w), int(s)] = (int(n), int(c))
    check = {}
    for line in Path(second).read_text().splitlines():
        w, s, n, c = map(int, line.split())
        check[w, s] = n, c
    assert results == check and len(results) == 14
    assert {
        tuple(map(int, p.stem.split("-")[-2:]))
        for p in Path("examples").glob("example-12-*.txt")
    } == set(results)
    print("The two tallies agree for all", len(results), "nonempty bins.")
    print("Weak / strong   " + " ".join(f"{i:>9}" for i in range(7)))
    for w in range(5, 10):
        print(
            f"{w:>13}   "
            + " ".join(f"{results.get((w,i),(0,0))[1]:>9}" for i in range(7))
        )
    for t in [0, 1, 5]:
        print(
            "At least",
            t,
            "strong:",
            sum(c for (w, s), (n, c) in results.items() if s >= t),
            "classes,",
            sum(n for (w, s), (n, c) in results.items() if s >= t),
            "labelled",
        )
    nloops = sum(s * n for (w, s), (n, c) in results.items())
    assert nloops == 226536
    print(nloops, "strong loops counted with orientation of the board retained.")
    assert read("example-12-6-6.txt") in orbit(read("m6_12x12.txt"))
    print("Unique (6,6) orbit matches the original grid.")


if __name__ == "__main__":
    compare(*sys.argv[1:])
