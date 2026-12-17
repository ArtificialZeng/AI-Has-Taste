#!/usr/bin/env python3
"""Checks for the QRCP research note in README.md (two groups, arbitrary exact tie-breaking).

Python 3.10+. The default uses NumPy. Examples:
  python qrcp_check.py
  python qrcp_check.py --exact-only --t 17 20 40 80    # standard library only
  python qrcp_check.py --dense 1

Fraction checks certify scalar inequalities at the requested sizes. Dense
checks verify structural identities and particular proposed paths up to roundoff.
The note supplies the argument for all paths.
"""
from fractions import Fraction as F
from math import log10, sqrt
import os
import argparse

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"


def require(test, msg):
    if not test:
        raise ArithmeticError(msg)


def params(t):
    if t < 1:
        raise ValueError("t must be positive")
    s = 16*t
    m = t*s
    D = 12*m
    L = 13*m + 1
    k = 4*D + 2*m + 2
    eps = F(1, 1000*t*t*4**t)
    d2 = [1 - F(j, 4*t-2) for j in range(t)]
    return s, m, D, L, k, eps, d2


def certificate(t):
    s, m, D, L, k, eps, d2 = params(t)
    require(k == 800*t*t+2 and 2*k == 4*(D+L), "dimensions")
    require(d2[-1] > F(3, 4), "diagonal")
    gap = F(1, 36*t*(2*t-1))
    require(d2[-1]/9 - F(1, 12) >= gap, "filler margin")
    for x, y in zip(d2, d2[1:]):
        require((x-y-F(4, s))/9 == gap, "adjacent block margin")
    require(eps**2 < gap and 4*eps**2 < d2[-1]/9, "perturbation")
    require((eps*(1 + 3*4**t))**2 * k < 1, "post-selection floor")
    numerator = 18*4**(t-1)
    denom = k*(k+1)
    value = (log10(numerator)-log10(denom))/2
    print(f"t={t:3d}  k={k:9d}  n={2*k:9d}  log10(bound/baseline)={value:9.5f}"
          f"  beats baseline: {numerator > denom}")
    if t == 20:
        require(numerator > 36*denom, "example ratio")
        print(f"  exact squares: {numerator} versus {denom}, ratio >= {sqrt(numerator/denom):.7f}")


def construct(t):
    """Return dense F=sqrt(2)*Q.T with guards first and then four lifted families."""
    import numpy as np
    s, m, D, L, k, eps, d2 = params(t)
    if t > 2:
        raise ValueError("Please use --exact-only for t>2 to avoid dense memory use.")
    d = np.sqrt([float(x) for x in d2])
    B = np.kron(np.diag(d), np.eye(s))
    B -= np.kron(np.eye(t, k=1), (2.0/s)*np.ones((s, s)))
    C = np.linalg.cholesky((np.eye(m) - (B@B.T)/9)/12)
    Y = np.hstack([B/3] + [C]*12)
    # Explicit nonzero null vector from the note.
    r = -np.linalg.solve(C, B@np.ones(m))/3
    a = 1 + np.max(abs(r))
    h = np.r_[np.ones(m), r-11*a, np.full(11*m, a)]
    h /= np.linalg.norm(h)
    e = float(eps)
    b = sqrt(1-e*e)
    w = np.r_[e*h, b]
    require(np.min(abs(w)) > 0, "shared-plane coupling")
    # Construct Z with last row (b h^T, -epsilon). This choice makes
    # the second sample path below particularly easy to specify.
    tmp = np.linalg.qr(np.vstack([Y, h]).T, mode="complete")[0][:, m+1:].T
    Z = np.zeros((D, L))
    Z[:-1, :-1] = tmp
    Z[-1] = np.r_[b*h, -e]
    Fm = np.zeros((k, 2*k))
    np.fill_diagonal(Fm[:4*D, :4*D], 1)
    directions = np.array([[1.,0.], [0.,1.], [1.,1.], [1.,-1.]])
    directions[2:] /= sqrt(2)
    for i in range(4):
        o = 4*D+i*L
        core = 4*D+(i//2)*m
        Fm[i*D:(i+1)*D, o:o+L] = Z
        Fm[core:core+m, o:o+L-1] = Y
        Fm[-2:, o:o+L] = np.outer(directions[i], w)
    return Fm, B, w


def path_check(Fm, order, t, name):
    """One QR, then every trailing squared residual by suffix sums in blocks."""
    import numpy as np
    s, m, D, L, k, eps, d2 = params(t)
    require(len(set(order)) == len(order) == k, "pivot labels")
    T = Fm[:, order]
    W, R = np.linalg.qr(T)
    require(min(abs(np.diag(R))) > 1e-6, "rank in small test")
    maxima = np.zeros(k)
    # Prior pivots have zero residual and do not affect any maximum.
    for start in range(0, 2*k, 256):
        H = W.T@Fm[:, start:start+256]
        H **= 2
        suffix = np.cumsum(H[::-1], axis=0)[::-1]
        maxima = np.maximum(maxima, suffix.max(axis=1))
    error = float(np.max(abs(maxima - np.diag(R)**2)))
    require(error < 1e-10, "non-maximal prescribed pivot")
    # Test vector supported in the second core, solving B^T x = (u,0,...).
    x = np.zeros(k)
    coeff = 1.
    for j, dj2 in enumerate(d2):
        coeff *= (2 if j else 1)/sqrt(float(dj2))
        begin = 4*D+m+j*s
        x[begin:begin+s] = coeff/sqrt(s)
    observed = np.linalg.norm(T.T@x)/sqrt(2)
    require(abs(observed-1/sqrt(18)) < 1e-11, "test vector image")
    require(np.linalg.norm(x)/observed >= sqrt(18)*2**(t-1)*(1-1e-12), "amplification")
    print(f"  {name}: max squared pivot deviation={error:.3e}, "
          f"test-vector inverse bound={np.linalg.norm(x)/observed:.9f}")


def dense(t):
    import numpy as np
    s, m, D, L, k, eps, d2 = params(t)
    Fm, B, w = construct(t)
    E = Fm@Fm.T/2
    E.flat[::k+1] -= 1
    err = np.max(abs(E))
    del E
    lev_err = np.max(abs(np.einsum('ij,ij->j', Fm, Fm)/2 - .5))
    print(f"Dense t={t}   F shape={Fm.shape}   max |Q^T Q-I|={err:.3e}   "
          f"max leverage error={lev_err:.3e}")
    print(f"  min abs(cross-group dot) from factors={min(abs(w))**2/sqrt(2):.3e}")
    require(max(err, lev_err) < 1e-10, "frame normalization")
    g = 4*D
    # All guards, two pure shared-plane directions, then alternating blocks.
    order = list(range(g)) + [g+L-1, g+2*L-1]
    for j in range(t):
        for group in (0, 1):
            begin = g+2*group*L + j*s
            order.extend(range(begin, begin+s))
    path_check(Fm, order, t, "guards first")
    # A whole lifted family followed by the opposite group's guards.
    # The second family special column and D guards then complete group one.
    order = list(range(g, g+L)) + list(range(2*D, 4*D))
    order += [g+2*L-1] + list(range(D, 2*D))
    order += [g + (2+(i % 2))*L+i for i in range(m)]
    path_check(Fm, order, t, "lifted first")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--t", type=int, nargs="+", default=[1, 2, 16, 17, 20, 40, 80])
    parser.add_argument("--exact-only", action="store_true")
    parser.add_argument("--dense", type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    for t in args.t:
        certificate(t)
    if not args.exact_only:
        dense(args.dense)
    print("All requested checks passed.")
