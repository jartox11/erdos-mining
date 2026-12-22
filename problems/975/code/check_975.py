#!/usr/bin/env python3
"""Erdos #975 -- program B / checker.  Python standard library only.

Recomputes tau(n^3+2) independently of tau_cubic_A.py and compares with a results file:
block sums, checkpoints T(x) and the SHA-256 of the per-n tau values of each block
(little-endian uint32), so agreement means agreement for every single n.

What is different from program A:
  * roots of x^3+2 mod p come from gcd(x^p - x, x^3+2) and equal-degree splitting with
    (x+t)^((p-1)/2); no cubic-residue criterion is used, and the number of roots is the
    degree of that gcd;
  * the sieve accumulates the smooth part of f(n) and divides once at the end;
  * the cofactor is classified with a Baillie-PSW test (strong base 2 + strong Lucas,
    Selfridge parameters) and no size shortcut.  BPSW is not a proof above 2^64; the proof
    is in program A (13 Miller-Rabin bases, Sorenson-Webster).  Here it is an independent
    cross-check.
  * for n <= 1000, tau is also obtained by counting the divisors d <= sqrt(f(n)) one by one.

Usage:
  python check_975.py                       quick check: n <= 10^6 from scratch (about 2 min)
  python check_975.py --blocks 37,99        recompute blocks 37 and 99 of the 10^8 run
  python check_975.py --blocks all --procs 4   full independent recomputation
Options: --results FILE (default ../results/T_n3p2_1e8.json), --tmp DIR.
Block k covers k*10^6 < n <= (k+1)*10^6.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import tempfile
import time
from array import array
from multiprocessing import Pool

BLOCK = 10 ** 6


# ------------------------------------------------------------------ primes
def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, math.isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, n + 1, i)))
    return [i for i in range(2, n + 1) if s[i]]


# ------------------------------------------------------------------ roots by polynomial gcd
def mul(u, v, p):
    """Product of two polynomials of degree < 3 modulo (x^3 + 2, p)."""
    a0, a1, a2 = u
    b0, b1, b2 = v
    h3 = a1 * b2 + a2 * b1
    h4 = a2 * b2
    return ((a0 * b0 - 2 * h3) % p, (a0 * b1 + a1 * b0 - 2 * h4) % p, (a0 * b2 + a1 * b1 + a2 * b0) % p)


def powx(base, e, p):
    r = (1, 0, 0)
    while e:
        if e & 1:
            r = mul(r, base, p)
        base = mul(base, base, p)
        e >>= 1
    return r


def pgcd(a, b, p):
    """Monic gcd of polynomials given as coefficient lists (low degree first) over F_p."""
    a = [c % p for c in a]
    b = [c % p for c in b]
    while a and a[-1] == 0:
        a.pop()
    while b and b[-1] == 0:
        b.pop()
    while b:
        inv = pow(b[-1], -1, p)
        while len(a) >= len(b):
            q = a[-1] * inv % p
            s = len(a) - len(b)
            for i, c in enumerate(b):
                a[s + i] = (a[s + i] - q * c) % p
            while a and a[-1] == 0:
                a.pop()
        a, b = b, a
    if not a:
        return []
    inv = pow(a[-1], -1, p)
    return [c * inv % p for c in a]


def roots_mod_p(p):
    if p <= 3:
        return [r for r in range(p) if (r ** 3 + 2) % p == 0]
    f = [2, 0, 0, 1]
    xp = powx((0, 1, 0), p, p)
    g = pgcd(f, [xp[0], xp[1] - 1, xp[2]], p)      # gcd(f, x^p - x): product of the linear factors of f
    nroots = len(g) - 1
    if nroots == 0:
        return []
    if nroots == 1:
        rs = [(-g[0]) % p]
    else:
        assert nroots == 3, (p, g)                 # 2 roots is impossible: the third would be rational
        found = set()
        t = 0
        while len(found) < 2:
            t += 1
            h = powx((t, 1, 0), (p - 1) // 2, p)
            d = pgcd(f, [h[0] - 1, h[1], h[2]], p)
            if len(d) == 2:
                found.add((-d[0]) % p)
            elif len(d) == 3:                      # quadratic factor: the other root is -(sum) = d[1]
                found.add(d[1] % p)
        r1, r2 = sorted(found)
        rs = [r1, r2, (-r1 - r2) % p]              # the three roots sum to 0
        assert len(set(rs)) == 3
    for r in rs:
        assert (r * r * r + 2) % p == 0
    return sorted(rs)


def roots_chunk(primes):
    out = array("q")
    for p in primes:
        for r in roots_mod_p(p):
            out.append(p)
            out.append(r)
    return out.tobytes()


# ------------------------------------------------------------------ Baillie-PSW
def jacobi(a, n):
    a %= n
    j = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                j = -j
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            j = -j
        a %= n
    return j if n == 1 else 0


def strong_lucas(n):
    D = 5
    while True:
        j = jacobi(D, n)
        if j == -1:
            break
        if j == 0:
            return False                           # gcd(D, n) > 1 and n > |D| here
        D = -D - 2 if D > 0 else -D + 2
    Q = (1 - D) // 4
    d = n + 1
    s = (d & -d).bit_length() - 1
    d >>= s
    U, V, Qk = 1, 1, Q % n                         # index 1, P = 1
    half = (n + 1) // 2
    for bit in bin(d)[3:]:
        U = U * V % n
        V = (V * V - 2 * Qk) % n
        Qk = Qk * Qk % n
        if bit == "1":
            U, V = (U + V) * half % n, (D * U + V) * half % n
            Qk = Qk * Q % n
    if U == 0 or V == 0:
        return True
    for _ in range(s - 1):
        V = (V * V - 2 * Qk) % n
        if V == 0:
            return True
        Qk = Qk * Qk % n
    return False


def bpsw(n):
    if n < 2:
        return False
    if n < 1000:
        return all(n % q for q in range(2, math.isqrt(n) + 1))
    for q in (2, 3, 5, 7, 11, 13):
        if n % q == 0:
            return n == q
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    x = pow(2, d, n)
    if x != 1 and x != n - 1:
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    r = math.isqrt(n)
    if r * r == n:
        return False
    return strong_lucas(n)


# ------------------------------------------------------------------ block worker
G = {}


def init(pairs_file, X):
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        try:
            os.nice(10)
        except Exception:
            pass
    a = array("q")
    with open(pairs_file, "rb") as f:
        a.frombytes(f.read())
    G["P"] = a[0::2]
    G["R"] = a[1::2]
    G["X"] = X


def tau_block(k):
    """tau(n^3+2) for k*10^6 < n <= min((k+1)*10^6, X), as a list."""
    X = G["X"]
    a = k * BLOCK + 1
    b = min((k + 1) * BLOCK, X)
    S = b - a + 1
    fv = [n * n * n + 2 for n in range(a, b + 1)]
    sm = [1] * S
    tau = [1] * S
    for p, r in zip(G["P"], G["R"]):
        i = (r - a) % p
        while i < S:
            v = fv[i]
            pe = p
            e = 1
            while v % (pe * p) == 0:
                pe *= p
                e += 1
            assert v % pe == 0
            sm[i] *= pe
            tau[i] *= e + 1
            i += p
    kinds = [0, 0, 0, 0]
    for i in range(S):
        c, rem = divmod(fv[i], sm[i])
        assert rem == 0
        if c == 1:
            kinds[0] += 1
        elif bpsw(c):
            tau[i] *= 2
            kinds[1] += 1
        else:
            s = math.isqrt(c)
            if s * s == c:
                assert bpsw(s)
                tau[i] *= 3
                kinds[2] += 1
            else:
                assert c > X * X                    # composite with all prime factors > X
                assert c < (X + 1) ** 3             # hence exactly two prime factors
                tau[i] *= 4
                kinds[3] += 1
    return k, tau, kinds


def block_summary(k):
    k, tau, kinds = tau_block(k)
    arr = array("I", tau)
    if sys.byteorder != "little":
        arr.byteswap()
    a = k * BLOCK + 1
    pre = {}
    for x in G.get("cp", []):
        if a <= x < a + len(tau):
            pre[x] = sum(tau[:x - a + 1])
    return k, sum(tau), hashlib.sha256(arr.tobytes()).hexdigest(), kinds, pre


def init2(pairs_file, X, cps):
    init(pairs_file, X)
    G["cp"] = cps


def direct_tau(m):
    """Number of divisors of m by listing every d <= sqrt(m)."""
    t = 0
    r = math.isqrt(m)
    for d in range(1, r + 1):
        if m % d == 0:
            t += 2
    if r * r == m:
        t -= 1
    return t


def build_roots(X, procs, tmp):
    path = os.path.join(tmp, f"B_pairs_{X}.bin")
    if os.path.exists(path):
        return path
    pr = primes_upto(X)
    chunks = [pr[i:i + 20000] for i in range(0, len(pr), 20000)]
    n = 0
    with open(path + ".part", "wb") as f:
        if procs > 1:
            with Pool(procs, initializer=init_low) as pool:
                for b in pool.imap(roots_chunk, chunks, chunksize=1):
                    f.write(b)
                    n += len(b) // 16
        else:
            for c in chunks:
                b = roots_chunk(c)
                f.write(b)
                n += len(b) // 16
    os.replace(path + ".part", path)
    print(f"roots mod p for the {len(pr)} primes <= {X}: {n} pairs (p, r)", flush=True)
    return path


def init_low():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def pairs_hash(path):
    a = array("q")
    with open(path, "rb") as f:
        a.frombytes(f.read())
    P = a[0::2]
    R = a[1::2]                                    # already sorted by p, then r
    if sys.byteorder != "little":
        P.byteswap()
        R.byteswap()
    h = hashlib.sha256()
    h.update(P.tobytes())
    h.update(R.tobytes())
    return h.hexdigest(), len(P)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(here, "..", "results", "T_n3p2_1e8.json"))
    ap.add_argument("--blocks", default="")
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--tmp", default="")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    t0 = time.time()
    res = json.load(open(args.results))
    tmp = args.tmp or tempfile.mkdtemp(prefix="erdos975_")
    os.makedirs(tmp, exist_ok=True)
    ok = True

    if not args.blocks:
        # ---- quick mode: everything for n <= 10^6 from scratch, sieve limit 10^6
        X = BLOCK
        pf = build_roots(X, 1, tmp)
        cps = [int(x) for x in res["checkpoints"] if int(x) <= X]
        init2(pf, X, cps)
        k, tau, kinds = tau_block(0)
        for n in range(1, 1001):
            assert tau[n - 1] == direct_tau(n ** 3 + 2), n
        print("n <= 1000: tau(n^3+2) equals the direct divisor count for every n")
        arr = array("I", tau)
        if sys.byteorder != "little":
            arr.byteswap()
        hx = hashlib.sha256(arr.tobytes()).hexdigest()
        b0 = res["blocks"][0]
        good = hx == b0["sha256_tau_u32le"] and sum(tau) == b0["sum"]
        ok &= good
        print(f"block 0 (1 <= n <= 10^6): sum {sum(tau)}, per-n hash {'matches' if good else 'DIFFERS'}")
        for x in cps:
            t = sum(tau[:x])
            good = t == res["checkpoints"][str(x)]
            ok &= good
            print(f"  T({x}) = {t}  {'ok' if good else 'MISMATCH'}")
    else:
        X = res["X"]
        ks = list(range(len(res["blocks"]))) if args.blocks == "all" else [int(s) for s in args.blocks.split(",")]
        pf = build_roots(X, args.procs, tmp)
        hx, npairs = pairs_hash(pf)
        good = hx == res["roots_sha256"] and npairs == res["pairs_p_r"]
        ok &= good
        print(f"root table: {npairs} pairs, sha256 {'matches' if good else 'DIFFERS from'} the results file",
              flush=True)
        cps = [int(x) for x in res["checkpoints"]]
        mine = {}
        allk = [0, 0, 0, 0]
        if args.procs > 1:
            pool = Pool(args.procs, initializer=init2, initargs=(pf, X, cps))
            it = pool.imap(block_summary, ks, chunksize=1)
        else:
            init2(pf, X, cps)
            it = map(block_summary, ks)
        pre_all = {}
        for k, s, h, kinds, pre in it:
            b = res["blocks"][k]
            good = s == b["sum"] and h == b["sha256_tau_u32le"]
            ok &= good
            mine[k] = s
            allk = [u + v for u, v in zip(allk, kinds)]
            for x, v in pre.items():
                pre_all[x] = (k, v)
            print(f"block {k}: sum {s}  {'ok' if good else 'MISMATCH'}   [{time.time()-t0:.0f}s]", flush=True)
        if args.blocks == "all":
            tot = 0
            run = {}
            for k in ks:
                run[k] = tot
                tot += mine[k]
            good = tot == res["T_X"]
            ok &= good
            print(f"T({X}) = {tot}  {'ok' if good else 'MISMATCH'}")
            for x, (k, v) in sorted(pre_all.items()):
                good = run[k] + v == res["checkpoints"][str(x)]
                ok &= good
                if not good:
                    print(f"  checkpoint T({x}) MISMATCH")
            print(f"all {len(pre_all)} checkpoints compared")
            print("cofactor kinds (1, prime, prime^2, two primes):", allk)
            if args.out:
                json.dump({"program": "B", "X": X, "T_X": tot, "kinds": allk,
                           "block_sums": [mine[k] for k in ks], "roots_sha256": hx,
                           "seconds": round(time.time() - t0)}, open(args.out, "w"), indent=1)
    print("RESULT:", "PASS" if ok else "FAIL", f"({time.time()-t0:.0f} s)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
