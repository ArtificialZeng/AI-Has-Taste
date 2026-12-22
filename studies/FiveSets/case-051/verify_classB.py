#!/usr/bin/env python3
"""
Standalone, zero-float, stdlib-only exact integer verifier for Class B of Erdos 901 at n=23, M=37.

Verifies (with zero floating-point arithmetic):
  - Rebuilds all price tables from C++ sources:
      * piv23.cpp (1+1 at H=4, cap=9; One-end at H=4, cap=10)
      * direct23_one73_g4.cpp (exact IE for One-end (d=7, h=3) at n=23, H=4 -> 3756954)
      * piv23_2plus1.cpp (2+1 at H=4, D<=15, r=19, cap=7)
      * piv23_u4.cpp (unique-4-pair 2+1 at d<=10, g=3, r=19, cap=10)
  - Stage 1 (2 fixed-point rounds): excludes 31 / 35 Class B 4-pair degree pairs (ax, az),
    leaving only {(12,12), (13,13), (14,14), (15,15)}.
  - Stage 2 (One-end): excludes (15,15) with exact integer bound 99213973000 / 100000000000 < 1.
  - Stage 3 (Unique-4-pair + 4-round separated 2+1 fixed point):
      * Certifies d<=10, u,w<=3 for (12,12) (so {x,z} is the unique 4-pair, g=3),
      * Excludes all 105 vertex types in 4 rounds (105 -> 24 -> 20 -> 6 -> 0), eliminating (12,12).
  - Stage 4 (Unique-4-pair structural theorem for the 2 surviving pairs):
      * Certifies d<=10, u,w<=3 for both (13,13) and (14,14).

Total proved: 33 / 35 Class B 4-pair degree pairs excluded; any Class B counterexample
must have a UNIQUE 4-pair {x,z} with a_x = a_z = D in {13, 14}, and every v != x, z
satisfies 6 <= d_v <= 10 and c_{pq} <= 3 for all {p,q} != {x,z}.
"""

import json
import os
import subprocess
import sys
import tempfile
import time

SCALE = 100000000  # 10^8


def norm_pair(a, b):
    return (a, b) if a >= b else (b, a)


def find_source(base_dir, filename):
    for candidate in (
        os.path.join(base_dir, filename),
        os.path.join(base_dir, "..", "..", filename),
    ):
        if os.path.isfile(candidate):
            return os.path.abspath(candidate)
    raise FileNotFoundError(f"Required C++ source not found: {filename}")


def compile_and_run_tables(base_dir, work_dir):
    t0 = time.time()
    sources = {
        "piv23": find_source(base_dir, "piv23.cpp"),
        "direct23_one73_g4": find_source(base_dir, "direct23_one73_g4.cpp"),
        "piv23_2plus1": find_source(base_dir, "piv23_2plus1.cpp"),
        "piv23_u4": find_source(base_dir, "piv23_u4.cpp"),
    }
    bins = {}
    for name, src in sources.items():
        out_bin = os.path.join(work_dir, name)
        cmd = ["g++", "-O3", "-std=c++20", src, "-o", out_bin]
        subprocess.run(cmd, check=True)
        bins[name] = out_bin
    print(f"[compile] Compiled 4 C++ price generators in {time.time() - t0:.2f}s")

    # 1) 1+1 table at H=4, cap=9 (piv23 4 9)
    t1 = time.time()
    out = subprocess.check_output([bins["piv23"], "9", "23", "4", "15", "2"], text=True, stderr=subprocess.DEVNULL)
    p11_c9 = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 5:
            d, u, w, c, val = map(int, parts)
            p11_c9[(d, u, w, c)] = val
            p11_c9[(d, w, u, c)] = val
    print(f"[table] piv23(H=4, cap=9): {len(p11_c9)} entries in {time.time() - t1:.2f}s")

    # 2) One-end table at H=4, cap=10 (piv23 4 10 1) + exact IE for (7, 3)
    t1 = time.time()
    out = subprocess.check_output([bins["piv23"], "10", "23", "4", "15", "1"], text=True, stderr=subprocess.DEVNULL)
    one_c10 = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3:
            d, h, val = map(int, parts)
            one_c10[(d, h)] = val
    out73 = subprocess.check_output([bins["direct23_one73_g4"]], text=True, stderr=subprocess.DEVNULL)
    ie73_val = None
    for line in out73.splitlines():
        if "Exact max price" in line:
            ie73_val = int(line.split(":")[-1].strip())
    if ie73_val is None:
        # Fallback: parse last integer token in output
        toks = out73.strip().split()
        ie73_val = int(toks[-1])
    assert ie73_val == 3756954, f"Unexpected exact IE (7,3) value: {ie73_val}"
    one_c10[(7, 3)] = ie73_val
    print(f"[table] One-end(H=4, cap=10) + exact IE(7,3)={ie73_val}: {len(one_c10)} entries in {time.time() - t1:.2f}s")

    # 3) 2+1 table at H=4, D<=15, r=19, cap=7 (piv23_2plus1 7)
    t1 = time.time()
    out = subprocess.check_output([bins["piv23_2plus1"], "7"], text=True, stderr=subprocess.DEVNULL)
    p21_c7 = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 5:
            n4, e3, e2, l3, val = map(int, parts)
            p21_c7[(n4, e3, e2, l3)] = val
    print(f"[table] piv23_2plus1(H=4, D<=15, cap=7): {len(p21_c7)} entries in {time.time() - t1:.2f}s")

    # 4) Unique-4-pair 2+1 table at d<=10, g=3, r=19, cap=10 (piv23_u4 10 2)
    t1 = time.time()
    out = subprocess.check_output([bins["piv23_u4"], "10", "2"], text=True, stderr=subprocess.DEVNULL)
    p21_u4 = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 5:
            n4, e3, e2, l3, val = map(int, parts)
            p21_u4[(n4, e3, e2, l3)] = val
    print(f"[table] piv23_u4(d<=10, g=3, 2+1, cap=10): {len(p21_u4)} entries in {time.time() - t1:.2f}s")

    return p11_c9, one_c10, p21_c7, p21_u4


def verify_dual_or_farkas(kind, w, A_rows, vals, b_eq, Q):
    if kind == "empty":
        assert len(A_rows) == 0, f"Expected empty feasible row set, got {len(A_rows)}"
        return 0
    k = len(b_eq)
    assert len(w) == k, f"Dual vector length mismatch: {len(w)} != {k}"
    if kind == "farkas":
        for row in A_rows:
            lhs = sum(w[j] * row[j] for j in range(k))
            assert lhs >= 0, f"Farkas constraint failed: lhs={lhs} < 0"
        rhs = sum(w[j] * b_eq[j] for j in range(k))
        assert rhs < 0, f"Farkas RHS failed: rhs={rhs} >= 0"
        return rhs
    elif kind == "dual":
        for row, val in zip(A_rows, vals):
            lhs = sum(w[j] * row[j] for j in range(k))
            assert lhs >= Q * val, f"Dual constraint failed: lhs={lhs} < {Q * val}"
        rhs = sum(w[j] * b_eq[j] for j in range(k))
        assert rhs < Q * SCALE, f"Dual RHS failed: rhs={rhs} >= {Q * SCALE}"
        return rhs
    else:
        raise ValueError(f"Unknown certificate kind: {kind}")


def build_rows_21_all(p21_c7):
    rows = []
    for (n4, e3, e2, l3), val in p21_c7.items():
        for k in range(0, 5 - l3):
            d = n4 + e3 + e2 + l3 + k
            if d < 6 or d > 15:
                continue
            if l3 + k < 1 or l3 + k > 4:
                continue
            if e3 + 2 * e2 + k > 8:
                continue
            if e3 + 2 * e2 + 2 * k < 2:
                continue
            if 4 * n4 + 3 * e3 + 2 * e2 + 3 * l3 + 3 * k < 19:
                continue
            rows.append((n4, e3, e2, l3, k, d, val))
    return rows


def check_fast_21(a1, a2, az, c1z, c2z, c12, c12z, fast_duals_by_E12, Q):
    E12z = c12z
    E1z = c1z - c12z
    E2z = c2z - c12z
    E12 = c12 - c12z
    E1 = a1 - c12 - c1z + c12z
    E2 = a2 - c12 - c2z + c12z
    Ez = az - c1z - c2z + c12z
    if min(E12z, E1z, E2z, E12, E1, E2, Ez) < 0:
        return True
    S_n4 = 5 * (37 - (a1 + a2 + az - c12 - c1z - c2z + c12z))
    if S_n4 < 0:
        return True
    b = (20, S_n4, 4 * (E1 + E2), 3 * E12, 4 * Ez, 3 * (E1z + E2z) + 2 * E12z)
    for w in fast_duals_by_E12[E12]:
        rhs = sum(w[j] * b[j] for j in range(6))
        if rhs < Q * SCALE:
            return True
    return False


def verify_exact_21_S(a1, a2, az, c1z, c2z, c12, c12z, S_alive, rows_21_all, cert, Q):
    E12z = c12z
    E1z = c1z - c12z
    E2z = c2z - c12z
    E12 = c12 - c12z
    E1 = a1 - c12 - c1z + c12z
    E2 = a2 - c12 - c2z + c12z
    Ez = az - c1z - c2z + c12z
    if cert["kind"] == "infeas_edge":
        assert min(E12z, E1z, E2z, E12, E1, E2, Ez) < 0 or (37 - (a1 + a2 + az - c12 - c1z - c2z + c12z)) < 0
        return
    assert min(E12z, E1z, E2z, E12, E1, E2, Ez) >= 0
    S_n4 = 5 * (37 - (a1 + a2 + az - c12 - c1z - c2z + c12z))
    assert S_n4 >= 0
    max_k = E1z + E2z + E12z
    bad_d_z = {dv for dv in range(6, 16) if norm_pair(dv, az) not in S_alive}
    bad_d_12 = {dv for dv in range(6, 16) if (norm_pair(dv, a1) not in S_alive) or (norm_pair(dv, a2) not in S_alive)}
    A_rows = []
    vals = []
    for (n4, e3, e2, l3, k, d, val) in rows_21_all:
        if e2 > E12 or k > max_k:
            continue
        if (l3 + k == 4) and (d in bad_d_z):
            continue
        if (e3 + 2 * e2 + k == 8) and (d in bad_d_12):
            continue
        A_rows.append((1, n4, e3, e2, l3, k))
        vals.append(val)
    b_eq = (20, S_n4, 4 * (E1 + E2), 3 * E12, 4 * Ez, 3 * (E1z + E2z) + 2 * E12z)
    verify_dual_or_farkas(cert["kind"], cert["w"], A_rows, vals, b_eq, Q)


def verify_21_sep(a, d_y, u_y, w_y, c_y, V_alive, p21_u4, cert, Q):
    c1z, c2z, c12, c12z = 4, w_y, u_y, c_y
    E12z = c12z
    E1z = c1z - c12z
    E2z = c2z - c12z
    E12 = c12 - c12z
    E1 = a - c12 - c1z + c12z
    E2 = d_y - c12 - c2z + c12z
    Ez = a - c1z - c2z + c12z
    E_n4 = 37 - (a + d_y + a - c12 - c1z - c2z + c12z)
    if cert["kind"] == "infeas_edge":
        assert min(E12z, E1z, E2z, E12, E1, E2, Ez, E_n4) < 0
        return
    assert min(E12z, E1z, E2z, E12, E1, E2, Ez, E_n4) >= 0
    A_rows = []
    vals = []
    for (d, u, w, c) in V_alive:
        for k12z in range(0, min(c, E12z) + 1):
            k1z = c - k12z
            if k1z > E1z:
                continue
            for k2z in range(0, min(w - c, E2z) + 1):
                l3 = w - c - k2z
                for e2 in range(0, min(u - c, E12) + 1):
                    e3x = u - c - e2
                    min_u2 = max(1, e2 + k2z + k12z)
                    for u2 in range(min_u2, 4):
                        e3y = u2 - e2 - k2z - k12z
                        e3 = e3x + e3y
                        k = k1z + k2z + k12z
                        n4 = d - e3 - e2 - l3 - k
                        if n4 < 0:
                            continue
                        if 4 * n4 + 3 * e3 + 2 * e2 + 3 * l3 + 3 * (k1z + k2z) + 2 * k12z < 19:
                            continue
                        val = 0 if (n4 + e3 + e2 == 0 or n4 + l3 == 0) else p21_u4[(n4, e3, e2, l3)]
                        A_rows.append((1, n4, e3x, e3y, e2, l3, k1z, k2z, k12z))
                        vals.append(val)
    b_eq = (20, 5 * E_n4, 4 * E1, 4 * E2, 3 * E12, 4 * Ez, 3 * E1z, 3 * E2z, 2 * E12z)
    verify_dual_or_farkas(cert["kind"], cert["w"], A_rows, vals, b_eq, Q)


def main():
    t_start = time.time()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    cert_path = os.path.join(base_dir, "certs_classB.json")
    with open(cert_path, "r") as f:
        certs = json.load(f)
    Q = int(certs["scale_Q"])
    assert Q > 0

    with tempfile.TemporaryDirectory(prefix="verify_classB_") as work_dir:
        p11_c9, one_c10, p21_c7, p21_u4 = compile_and_run_tables(base_dir, work_dir)

    rows_21_all = build_rows_21_all(p21_c7)
    print(f"[rows] Built {len(rows_21_all)} admissible 2+1 rows (H=4, D<=15, r=19)")

    # Verify reusable fast duals for 2+1 per E12
    fast_duals_by_E12 = {}
    for E12 in range(5):
        duals = certs["fast_duals_by_E12"][str(E12)]
        sub_rows = [r for r in rows_21_all if r[2] <= E12]
        for w in duals:
            assert len(w) == 6
            for (n4, e3, e2, l3, k, d, val) in sub_rows:
                lhs = w[0] + w[1] * n4 + w[2] * e3 + w[3] * e2 + w[4] * l3 + w[5] * k
                assert lhs >= Q * val, f"Fast dual E12={E12} failed: {lhs} < {Q * val}"
        fast_duals_by_E12[E12] = duals
    print("[check] All reusable fast 2+1 duals verified (exact integer).")

    # Initial Class B 4-pair degree pairs: 15 >= ax >= az >= 6, ax + az >= 20
    S_alive = set()
    for s in range(20, 31):
        for ax in range((s + 1) // 2, min(15, s - 6) + 1):
            S_alive.add((ax, s - ax))
    assert len(S_alive) == 35
    print(f"[init] Class B total 4-pair degree pairs: {len(S_alive)}")

    # ========== STAGE 1 ==========
    for r_idx, rnd in enumerate(certs["stage1_rounds"], 1):
        removed = []
        for entry in rnd:
            ax, az = entry["pair"]
            assert (ax, az) in S_alive
            s = ax + az
            extra_21 = entry["extra_21"]
            A_rows = []
            vals = []
            for d in range(6, 16):
                for u in range(1, min(4, d) + 1):
                    if u == 4 and norm_pair(d, ax) not in S_alive:
                        continue
                    for w_cnt in range(1, min(4, d) + 1):
                        if w_cnt == 4 and norm_pair(d, az) not in S_alive:
                            continue
                        if u + w_cnt > 4 * d - 20:
                            continue
                        for c in range(max(0, u + w_cnt - d), min(u, w_cnt) + 1):
                            if check_fast_21(ax, d, az, 4, w_cnt, u, c, fast_duals_by_E12, Q):
                                continue
                            if check_fast_21(az, d, ax, 4, u, w_cnt, c, fast_duals_by_E12, Q):
                                continue
                            key_str = f"{d},{u},{w_cnt},{c}"
                            if key_str in extra_21:
                                ec = extra_21[key_str]
                                if ec["orient"] == 1:
                                    verify_exact_21_S(ax, d, az, 4, w_cnt, u, c, S_alive, rows_21_all, ec, Q)
                                else:
                                    assert ec["orient"] == 2
                                    verify_exact_21_S(az, d, ax, 4, u, w_cnt, c, S_alive, rows_21_all, ec, Q)
                                continue
                            A_rows.append((1, d, u, w_cnt, c))
                            vals.append(p11_c9[(d, u, w_cnt, c)])
            c11 = entry["cert_11"]
            b_eq = (21, 185 - s, 4 * ax - 4, 4 * az - 4, 12)
            verify_dual_or_farkas(c11["kind"], c11["w"], A_rows, vals, b_eq, Q)
            removed.append((ax, az))
        for p in removed:
            S_alive.remove(p)
        print(f"[stage1] Round {r_idx}: VERIFIED elimination of {len(removed)} pairs -> {len(S_alive)} left: {sorted(S_alive)}")

    assert S_alive == {(12, 12), (13, 13), (14, 14), (15, 15)}

    # ========== STAGE 2: One-end elimination of (15, 15) ==========
    s2 = certs["stage2_15_15"]
    extra_s2 = s2["extra_21"]
    surv_du = set()
    for d in range(6, 16):
        for u in range(1, min(4, d) + 1):
            if u == 4 and norm_pair(d, 15) not in S_alive:
                continue
            ok_du = False
            for w_cnt in range(1, min(4, d) + 1):
                if w_cnt == 4 and norm_pair(d, 15) not in S_alive:
                    continue
                if u + w_cnt > 4 * d - 20:
                    continue
                for c in range(max(0, u + w_cnt - d), min(u, w_cnt) + 1):
                    if check_fast_21(15, d, 15, 4, w_cnt, u, c, fast_duals_by_E12, Q):
                        continue
                    if check_fast_21(15, d, 15, 4, u, w_cnt, c, fast_duals_by_E12, Q):
                        continue
                    key_str = f"{d},{u},{w_cnt},{c}"
                    if key_str in extra_s2:
                        ec = extra_s2[key_str]
                        if ec["orient"] == 1:
                            verify_exact_21_S(15, d, 15, 4, w_cnt, u, c, S_alive, rows_21_all, ec, Q)
                        else:
                            assert ec["orient"] == 2
                            verify_exact_21_S(15, d, 15, 4, u, w_cnt, c, S_alive, rows_21_all, ec, Q)
                        continue
                    ok_du = True
            if ok_du:
                surv_du.add((d, u))
    w_one = s2["w_one"]
    assert len(w_one) == 3
    for (d, u) in surv_du:
        lhs = w_one[0] + w_one[1] * d + w_one[2] * u
        rhs_val = Q * one_c10[(d, u)]
        assert lhs >= rhs_val, f"Stage 2 One-end failed at {(d, u)}: {lhs} < {rhs_val}"
    b_one = (21, 185 - 30, 4 * 15 - 4)
    tot_one = Q * one_c10[(15, 4)] + sum(w_one[j] * b_one[j] for j in range(3))
    assert tot_one < Q * SCALE, f"Stage 2 One-end total >= 1: {tot_one}"
    S_alive.remove((15, 15))
    print(f"[stage2] (15,15) One-end VERIFIED: {tot_one} / {Q * SCALE} < 1 (surv_du={len(surv_du)}) -> {len(S_alive)} left: {sorted(S_alive)}")

    # ========== STAGE 3: Unique-4-pair elimination of (12, 12) ==========
    s3 = certs["stage3_12_12"]
    prep_12 = s3["prep_21"]
    for d in range(6, 16):
        for u in range(1, min(4, d) + 1):
            if u == 4 and norm_pair(d, 12) not in S_alive:
                continue
            for w_cnt in range(1, min(4, d) + 1):
                if w_cnt == 4 and norm_pair(d, 12) not in S_alive:
                    continue
                if u + w_cnt > 4 * d - 20:
                    continue
                if d <= 10 and u <= 3 and w_cnt <= 3:
                    continue
                for c in range(max(0, u + w_cnt - d), min(u, w_cnt) + 1):
                    if check_fast_21(12, d, 12, 4, w_cnt, u, c, fast_duals_by_E12, Q):
                        continue
                    if check_fast_21(12, d, 12, 4, u, w_cnt, c, fast_duals_by_E12, Q):
                        continue
                    key_str = f"{d},{u},{w_cnt},{c}"
                    assert key_str in prep_12, f"Missing Stage 3 prep cert for {key_str}"
                    ec = prep_12[key_str]
                    if ec["orient"] == 1:
                        verify_exact_21_S(12, d, 12, 4, w_cnt, u, c, S_alive, rows_21_all, ec, Q)
                    else:
                        assert ec["orient"] == 2
                        verify_exact_21_S(12, d, 12, 4, u, w_cnt, c, S_alive, rows_21_all, ec, Q)
    print(f"[stage3] Prep (12,12) VERIFIED: every v != x,z has d<=10, u,w<=3 (unique 4-pair, g=3)")

    V_alive_12 = set()
    for d in range(6, 11):
        for u in range(1, min(3, d) + 1):
            for w_cnt in range(1, min(3, d) + 1):
                if u + w_cnt > 4 * d - 20:
                    continue
                for c in range(max(0, u + w_cnt - d), min(u, w_cnt) + 1):
                    V_alive_12.add((d, u, w_cnt, c))
    assert len(V_alive_12) == 105
    for r_idx, rnd_certs in enumerate(s3["rounds"], 1):
        new_V = set()
        for (d, u, w_cnt, c) in sorted(V_alive_12):
            key_str = f"{d},{u},{w_cnt},{c}"
            if key_str in rnd_certs:
                rc = rnd_certs[key_str]
                if rc["orient"] == 1:
                    verify_21_sep(12, d, u, w_cnt, c, V_alive_12, p21_u4, rc, Q)
                else:
                    assert rc["orient"] == 2
                    verify_21_sep(12, d, w_cnt, u, c, V_alive_12, p21_u4, rc, Q)
            else:
                new_V.add((d, u, w_cnt, c))
        print(f"[stage3] (12,12) Round {r_idx}: VERIFIED {len(V_alive_12)} -> {len(new_V)}")
        V_alive_12 = new_V
    assert len(V_alive_12) == 0, f"Stage 3 did not reach 0: {len(V_alive_12)} left"
    S_alive.remove((12, 12))
    print(f"[stage3] (12,12) ELIMINATED -> {len(S_alive)} left: {sorted(S_alive)}")

    # ========== STAGE 4: Certify d<=10, u,w<=3 (unique 4-pair) for (13,13) and (14,14) ==========
    s4 = certs["stage4_unique_13_14"]
    for a in (13, 14):
        extra = s4[str(a)]
        for d in range(6, 16):
            for u in range(1, min(4, d) + 1):
                if u == 4 and norm_pair(d, a) not in S_alive:
                    continue
                for w_cnt in range(1, min(4, d) + 1):
                    if w_cnt == 4 and norm_pair(d, a) not in S_alive:
                        continue
                    if u + w_cnt > 4 * d - 20:
                        continue
                    if d <= 10 and u <= 3 and w_cnt <= 3:
                        continue
                    for c in range(max(0, u + w_cnt - d), min(u, w_cnt) + 1):
                        if check_fast_21(a, d, a, 4, w_cnt, u, c, fast_duals_by_E12, Q):
                            continue
                        if check_fast_21(a, d, a, 4, u, w_cnt, c, fast_duals_by_E12, Q):
                            continue
                        key_str = f"{d},{u},{w_cnt},{c}"
                        assert key_str in extra, f"Missing Stage 4 cert for ({a},{a}) {key_str}"
                        ec = extra[key_str]
                        if ec["orient"] == 1:
                            verify_exact_21_S(a, d, a, 4, w_cnt, u, c, S_alive, rows_21_all, ec, Q)
                        else:
                            assert ec["orient"] == 2
                            verify_exact_21_S(a, d, a, 4, u, w_cnt, c, S_alive, rows_21_all, ec, Q)
        print(f"[stage4] ({a},{a}) VERIFIED: every v != x,z has d<=10, u,w<=3 (unique 4-pair, g=3)")

    assert S_alive == {(13, 13), (14, 14)}
    print(f"\nALL CHECKS PASSED (ZERO FLOATS) in {time.time() - t_start:.2f}s!")
    print("PROVED: 33 / 35 Class B 4-pair degree pairs EXCLUDED.")
    print("SURVIVING (2 / 35): unique 4-pair {x,z} with a_x = a_z = D in {13, 14}, all v != x,z have 6 <= d_v <= 10 and max pair mult <= 3.")


if __name__ == "__main__":
    main()
