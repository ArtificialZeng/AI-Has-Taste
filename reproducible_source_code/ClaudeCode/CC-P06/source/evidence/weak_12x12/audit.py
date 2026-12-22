import subprocess as sp
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from math import comb
import random
import os


def compile_job(k):
    sp.run(
        [
            os.environ.get("CXX", "clang++"),
            "-O3",
            "-std=c++17",
            f"-DSUBSET={k}",
            "audit.cpp",
            "-o",
            f"audit/run{k}",
        ],
        check=True,
    )


def task(job):
    k, i, rows = job
    s = sp.check_output([f"audit/run{k}"], input="".join(rows).encode())
    Path(f"audit/k{k}-{i}.log").write_bytes(s)
    return s.decode().splitlines()


def summarize(lines):
    pairs = [Counter(), Counter()]
    for line in lines:
        k, s, n, b = map(int, line.split())
        for t, count in zip(pairs, [n, b]):
            t[k, s] += count
    # Invert the triangular system of marked subsets, largest size first.
    for k in range(9, 4, -1):
        for s in range(k + 1):
            for t in pairs:
                for (w, r), num in list(t.items()):
                    if w > k:
                        t[k, s] -= comb(r, s) * comb(w - r, k - s) * num
                assert t[k, s] >= 0
            if pairs[0][k, s]:
                print(k, s, pairs[0][k, s], pairs[1][k, s], flush=True)


if __name__ == "__main__":
    Path("audit").mkdir(exist_ok=True)
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "6"))) as pool:
        list(pool.map(compile_job, range(5, 10)))
        jobs = []
        for k in range(5, 10):
            rows = Path(f"sets-12-3-{k}.txt").read_text().splitlines(True)
            random.Random(38).shuffle(rows)
            num = min(75, len(rows))
            jobs.extend([(k, i, rows[i::num]) for i in range(num)])
        summarize([s for result in pool.map(task, jobs) for s in result])
