"""verify23.py: Standalone, zero-float, stdlib-only exact integer verifier for the 6 new
exclusions at order n=23, M=37, pair-covered (Erdős 901).

Compiles piv23.cpp and direct23_one73.cpp (ISO C++17, exact __int128_t), regenerates all
endpoint tables from scratch, and verifies all 6 affine integer certificates in pure integer arithmetic:
  1. Pair H=6, D<=19, all s in [12, 38]       -> 96,197,524 / 10^8 < 1
  2. Pair H=5, D<=19, all s in [12, 38]       -> 99,675,333 / 10^8 < 1
  3. One-end D in [17, 19], H<=5              -> 98,868,974 / 10^8 < 1
  4. One-end D=16, H<=4                       -> 99,758,831 / 10^8 < 1
  5. One-end D=15, H<=3 (with exact (7,3))    -> 99,735,314 / 10^8 < 1
  6. Pair H=4, D<=15, all s in [12, 19]       -> 99,738,563 / 10^8 < 1
"""
import subprocess
import sys
import os
import time

U = 100_000_000

def need(cond, msg):
    if not cond:
        raise RuntimeError(f"VERIFICATION FAILED: {msg}")

def run_cmd(cmd):
    return subprocess.check_output(cmd, stderr=subprocess.DEVNULL).decode()

def check_pair(name, cap, H, D, s_lo, s_hi, coeffs):
    I, X, Y, Z = coeffs
    out = run_cmd(['/tmp/piv23_v', str(cap), '23', str(H), str(D), '2'])
    rows = [tuple(map(int, l.split())) for l in out.splitlines() if l.strip()]
    need(len(rows) > 0, f"{name}: empty output")
    max_excess = -10**30
    for d, x, y, c, val in rows:
        rhs = I + X * d + Y * (x + y) + Z * c
        need(val <= rhs, f"{name}: violation at {(d,x,y,c)}: {val} > {rhs}")
        max_excess = max(max_excess, val - rhs)
    worst_s = max(21 * I + (185 - s) * X + (4 * s - 2 * H) * Y + 3 * H * Z for s in range(s_lo, s_hi + 1))
    need(worst_s < U, f"{name}: global sum {worst_s} >= {U}")
    print(f"[PASS] {name:38s} | rows={len(rows):3d} | max(val-rhs)={max_excess:2d} | sum={worst_s:,} / 10^8 ({worst_s/U:.6f})")

def check_one(name, cap, H, D_lo, D_hi, coeffs, override=None):
    I, X, Y = coeffs
    out = run_cmd(['/tmp/piv23_v', str(cap), '23', str(H), str(D_hi), '1'])
    rows = [tuple(map(int, l.split())) for l in out.splitlines() if l.strip()]
    need(len(rows) > 0, f"{name}: empty output")
    max_excess = -10**30
    for d, x, val in rows:
        if override and (d, x) in override:
            val = min(val, override[(d, x)])
        rhs = I + X * d + Y * x
        need(val <= rhs, f"{name}: violation at {(d,x)}: {val} > {rhs}")
        max_excess = max(max_excess, val - rhs)
    worst_D = max(22 * I + (185 - D) * X + 4 * D * Y for D in range(D_lo, D_hi + 1))
    need(worst_D < U, f"{name}: global sum {worst_D} >= {U}")
    print(f"[PASS] {name:38s} | rows={len(rows):3d} | max(val-rhs)={max_excess:2d} | sum={worst_D:,} / 10^8 ({worst_D/U:.6f})")

def main():
    t0 = time.time()
    subprocess.check_call(['g++', '-O3', '-std=c++17', 'piv23.cpp', '-o', '/tmp/piv23_v'])
    subprocess.check_call(['g++', '-O3', '-std=c++17', 'direct23_one73.cpp', '-o', '/tmp/direct23_v'])

    ex_out = run_cmd(['/tmp/direct23_v']).strip().split()
    pats, ex73 = int(ex_out[0]), int(ex_out[1])
    need(pats == 18966 and ex73 == 3756954, f"unexpected exact (7,3): {pats}, {ex73}")
    print(f"[PASS] Exact inclusion-exclusion (7,3) g=3     | patterns={pats:,} | price={ex73:,}")

    check_pair("1. Pair H=6, D<=19, s in [12,38]", 6, 6, 19, 12, 38, (-2029015, 884345, 221086, -1230219))
    check_pair("2. Pair H=5, D<=19, s in [12,38]", 6, 5, 19, 12, 38, (-2005960, 881051, 220263, -1266090))
    check_one("3. One-end D in [17,19], H<=5",     7, 5, 17, 19, (-1849899, 921885, -225146))
    check_one("4. One-end D=16, H<=4",             8, 4, 16, 16, (-1681345, 889149, -211215))
    check_one("5. One-end D=15, H<=3 (+ex 7,3)",  10, 3, 15, 15, (-1411173, 848764, -225146), override={(7, 3): ex73})
    check_pair("6. Pair H=4, D<=15, s in [12,19]", 9, 4, 15, 12, 19, (-1744609, 784950, 299077, -1188632))

    for p in ['/tmp/piv23_v', '/tmp/direct23_v']:
        if os.path.exists(p):
            os.remove(p)
    print(f"=== ALL 6 ORDER-23 EXACT INTEGER EXCLUSIONS PASSED IN {time.time()-t0:.2f}s ===")

if __name__ == '__main__':
    main()
