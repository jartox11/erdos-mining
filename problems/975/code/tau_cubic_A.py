#!/usr/bin/env python3
"""Erdos #975 -- program A: exact T(X) = sum_{1<=n<=X} tau(n^3+2) by a root sieve.

Method.  For every prime p <= X the residues r with r^3+2 == 0 (mod p) are computed
(cubic-residue formulas; every root is checked by substitution).  Each n in a block has
every prime p <= X divided out of f(n) = n^3+2 with its exact multiplicity.  The remaining
cofactor c has all prime factors > X and c <= X^3+2 < (X+1)^3, so c is 1, a prime,
the square of a prime, or a product of two distinct primes:
    c == 1          -> factor 1
    c < (X+1)^2     -> c is prime (a composite with all prime factors > X is >= (X+1)^2)
    c == s^2        -> factor 3 (s has all prime factors > X and s < (X+1)^2, so s is prime)
    c prime         -> factor 2
    otherwise       -> factor 4
Primality of c is decided by the strong probable-prime test to the bases 2..41 (first 13
primes), which is a proof for c < 3317044064679887385961981 (Sorenson-Webster, Math. Comp.
86 (2017) 985-1003).  The program refuses X with X^3+2 above that bound.

Needs numpy.  Usage:
    python tau_cubic_A.py --X 100000000 --procs 4 --tmp <scratch dir> --out <results json>
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

SW13 = 3317044064679887385961981          # Sorenson-Webster bound for the first 13 prime bases
BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
BLOCK = 10 ** 6


# ---------------------------------------------------------------- roots of x^3 + 2 mod p
def mulmod3(u, v, a, p):
    """(u0+u1 x+u2 x^2)(v0+v1 x+v2 x^2) mod (x^3 - a, p)."""
    u0, u1, u2 = u
    v0, v1, v2 = v
    c0 = u0 * v0
    c1 = u0 * v1 + u1 * v0
    c2 = u0 * v2 + u1 * v1 + u2 * v0
    c3 = u1 * v2 + u2 * v1
    c4 = u2 * v2
    return ((c0 + a * c3) % p, (c1 + a * c4) % p, c2 % p)


def cube_root_cz(a, p):
    """One cube root of a mod p, p == 1 (mod 3), a a nonzero cube.  Cantor-Zassenhaus."""
    e = (p - 1) // 3
    t = 0
    while True:
        t += 1
        res = (1, 0, 0)
        base = (t % p, 1, 0)
        k = e
        while k:
            if k & 1:
                res = mulmod3(res, base, a, p)
            base = mulmod3(base, base, a, p)
            k >>= 1
        c0, c1, c2 = (res[0] - 1) % p, res[1], res[2]
        if c2:
            r = c1 * pow(c2, -1, p) % p          # third root = -(sum of the two roots of the quadratic)
        elif c1:
            r = (-c0) * pow(c1, -1, p) % p
        else:
            continue
        if pow(r, 3, p) == a:
            return r


def roots_mod_p(p):
    """All r in [0,p) with r^3 + 2 == 0 (mod p)."""
    if p == 2:
        return [0]
    if p == 3:
        return [1]
    a = p - 2
    if p % 3 == 2:
        rs = [pow(a, (2 * p - 1) // 3, p)]
    else:
        if pow(a, (p - 1) // 3, p) != 1:
            return []
        m = p % 9
        if m == 4:
            r = pow(a, (2 * p + 1) // 9, p)
        elif m == 7:
            r = pow(a, (p + 2) // 9, p)
        else:
            r = cube_root_cz(a, p)
        g = 2
        while True:
            w = pow(g, (p - 1) // 3, p)
            if w != 1:
                break
            g += 1
        rs = [r, r * w % p, r * w * w % p]
        assert len(set(rs)) == 3
    for r in rs:
        assert (r * r * r + 2) % p == 0
    return rs


def roots_chunk(primes):
    ps, rs = [], []
    for p in primes:
        for r in roots_mod_p(p):
            ps.append(p)
            rs.append(r)
    return ps, rs


def primes_upto(n):
    s = np.ones(n // 2 + 1, dtype=np.bool_)      # index i <-> 2i+1
    s[0] = False
    for i in range(1, (math.isqrt(n) - 1) // 2 + 1):
        if s[i]:
            s[2 * i * (i + 1)::2 * i + 1] = False
    odd = 2 * np.nonzero(s)[0] + 1
    odd = odd[odd <= n]
    return np.concatenate(([2], odd)).astype(np.int64)


# ---------------------------------------------------------------- primality (proof below SW13)
def is_prime13(n):
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for b in BASES:
        x = pow(b, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


# ---------------------------------------------------------------- block worker
G = {}


def init(tmp, X, checkpoints):
    try:                                          # below-normal priority on Windows
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        try:
            os.nice(10)
        except Exception:
            pass
    P = np.load(os.path.join(tmp, f"A_p_{X}.npy"))
    R = np.load(os.path.join(tmp, f"A_r_{X}.npy"))
    k = int(np.searchsorted(P, BLOCK, side="right"))
    G["small"] = list(zip(P[:k].tolist(), R[:k].tolist()))
    G["PL"] = P[k:]
    G["RL"] = R[k:]
    G["X"] = X
    G["cp"] = checkpoints


def work(a):
    X = G["X"]
    b = min(a + BLOCK, X + 1)
    S = b - a
    vals = [n * n * n + 2 for n in range(a, b)]
    tau = [1] * S
    for p, r in G["small"]:
        for i in range((r - a) % p, S, p):
            v, rem = divmod(vals[i], p)
            assert rem == 0
            e = 1
            while v % p == 0:
                v //= p
                e += 1
            vals[i] = v
            tau[i] *= e + 1
    PL, RL = G["PL"], G["RL"]
    if len(PL):
        idx = (RL - a) % PL
        sel = np.nonzero(idx < S)[0]
        for i, p in zip(idx[sel].tolist(), PL[sel].tolist()):
            v, rem = divmod(vals[i], p)
            assert rem == 0
            e = 1
            while v % p == 0:
                v //= p
                e += 1
            vals[i] = v
            tau[i] *= e + 1
    lim = (X + 1) ** 2
    st = [0, 0, 0, 0, 0]          # cofactor 1 / prime below lim / prime square / prime (tested) / two primes
    for i in range(S):
        c = vals[i]
        if c == 1:
            st[0] += 1
        elif c < lim:
            tau[i] *= 2
            st[1] += 1
        else:
            s = math.isqrt(c)
            if s * s == c:
                tau[i] *= 3
                st[2] += 1
            elif is_prime13(c):
                tau[i] *= 2
                st[3] += 1
            else:
                tau[i] *= 4
                st[4] += 1
    arr = np.array(tau, dtype="<u4")
    cps = {}
    for x in G["cp"]:
        if a <= x < b:
            cps[x] = int(arr[:x - a + 1].sum())
    m = int(arr.argmax())
    return (a, b - 1, int(arr.sum()), hashlib.sha256(arr.tobytes()).hexdigest(), st, cps,
            int(arr[m]), a + m)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--X", type=int, default=10 ** 8)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--tmp", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    X = args.X
    assert X ** 3 + 2 < SW13, "X too large for the proven 13-base primality test"
    os.makedirs(args.tmp, exist_ok=True)
    t0 = time.time()
    cps = sorted({m * 10 ** k for k in range(0, 10) for m in (1, 2, 3, 5)} | {X})
    cps = [x for x in cps if x <= X]
    pfile = os.path.join(args.tmp, f"A_p_{X}.npy")
    rfile = os.path.join(args.tmp, f"A_r_{X}.npy")
    with Pool(args.procs, initializer=None) as pool:
        if not os.path.exists(pfile):
            pr = primes_upto(X).tolist()
            chunks = [pr[i:i + 20000] for i in range(0, len(pr), 20000)]
            ps, rs = [], []
            for cp_, cr_ in pool.imap(roots_chunk, chunks, chunksize=1):
                ps += cp_
                rs += cr_
            np.save(rfile, np.array(rs, dtype=np.int64))
            np.save(pfile, np.array(ps, dtype=np.int64))
            print(f"roots: {len(pr)} primes, {len(ps)} (p,r) pairs, {time.time()-t0:.0f}s", flush=True)
    P = np.load(pfile)
    R = np.load(rfile)
    h = hashlib.sha256()
    order = np.lexsort((R, P))                    # sorted by p, then r
    h.update(P[order].astype("<i8").tobytes())
    h.update(R[order].astype("<i8").tobytes())
    roots_hash = h.hexdigest()
    npairs = len(P)
    del P, R
    blocks, T, total = [], {}, 0
    stats = [0] * 5
    best = (0, 0)
    with Pool(args.procs, initializer=init, initargs=(args.tmp, X, cps)) as pool:
        for a, b, s, hx, st, c, mt, mn in pool.imap(work, range(1, X + 1, BLOCK), chunksize=1):
            for x, v in c.items():
                T[x] = total + v
            total += s
            stats = [u + v for u, v in zip(stats, st)]
            if mt > best[0]:
                best = (mt, mn)
            blocks.append({"from": a, "to": b, "sum": s, "T_to": total, "sha256_tau_u32le": hx})
            if len(blocks) % 10 == 0:
                print(f"n<={b}: T={total}  {time.time()-t0:.0f}s", flush=True)
    out = {"program": "A", "f": "n^3+2", "X": X, "T_X": total, "pairs_p_r": npairs,
           "roots_sha256": roots_hash,
           "cofactor_stats": dict(zip(["one", "prime_below_(X+1)^2", "prime_square", "prime_tested",
                                       "two_primes"], stats)),
           "max_tau": {"tau": best[0], "n": best[1]},
           "checkpoints": {str(k): T[k] for k in sorted(T)}, "blocks": blocks,
           "seconds": round(time.time() - t0)}
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    print("T(X) =", total, "time", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
