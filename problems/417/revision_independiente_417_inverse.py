#!/usr/bin/env python3
"""
revision_independiente_417_inverse.py

Companion of revision_independiente_417.c (independent review, Erdos #417).
Pure Python, no third-party modules.  Four modes:

  brute X PREFIX
      Literal brute force for a small X: phi(n) for every n <= floor(X*R(X))
      with the textbook sieve, M(v) as a dictionary, every V(x), V'(x), and
      the extrema of V/V' by looping over every integer x of every interval.
      Writes PREFIX_grid.txt, _extrema.txt, _alleven.txt, _big.txt,
      _hist.txt, _nk.txt in exactly the format of the C program, so the two
      can be compared with a byte-for-byte diff.

  lemma X
      Checks the capture lemma without using it: since phi(n) >= sqrt(n/2),
      every n with phi(n) <= X is <= 2*X^2; all n <= 2*X^2 are examined and
      the largest n with phi(n) <= X is compared with floor(X*R(X)).

  gen LO HI SEED OUT
      Writes a reproducible list of query values v in [LO, HI].

  check QUERYFILE
      QUERYFILE has lines "v is_totient M(v) has_odd_preimage" (output of the
      C program).  Each line is recomputed by a third method, the inverse
      totient by dynamic programming over the divisors of v, and compared.

  big FILE
      FILE has lines "v M(v)"; M(v) is recomputed for every line by the
      inverse totient and compared; also checks M(v) > 2v.

  alleven FILE
      FILE has one totient per line claimed to have no odd preimage; checked
      with the inverse totient restricted to odd n.

Inverse totient.  phi(n) = prod (p-1) p^(k-1) over the prime powers p^k || n,
so every prime p | n has (p-1) | v.  Let p_1, ..., p_r be the primes with
(p-1) | v.  best[d] = least n built from the primes processed so far with
phi(n) = d, for the divisors d of v; processing p multiplies in the factor
(p-1) p^(k-1) for k >= 1 when the product still divides v.  At the end
best[v] is M(v), or v is not a totient.
"""
import sys
import random


def is_prime(n):
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small:                     # deterministic below 3.3e24
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


_SMALL_PRIMES = None


def small_primes():
    global _SMALL_PRIMES
    if _SMALL_PRIMES is None:
        L = 1100000
        s = bytearray([1]) * (L + 1)
        s[0] = s[1] = 0
        i = 2
        while i * i <= L:
            if s[i]:
                s[i * i::i] = bytearray(len(s[i * i::i]))
            i += 1
        _SMALL_PRIMES = [i for i in range(L + 1) if s[i]]
    return _SMALL_PRIMES


def factor(v):
    """prime factorisation of v < 1.2e12 by trial division"""
    f = {}
    for p in small_primes():
        if p * p > v:
            break
        while v % p == 0:
            f[p] = f.get(p, 0) + 1
            v //= p
    if v > 1:
        f[v] = f.get(v, 0) + 1
    return f


def divisors(f):
    ds = [1]
    for p, e in f.items():
        ds = [d * p ** k for d in ds for k in range(e + 1)]
    return ds


def min_preimage(v, odd_only=False):
    """least n with phi(n) = v (least odd n if odd_only); None if there is none"""
    if v == 1:
        return 1
    if v % 2:
        return None
    ps = [d + 1 for d in divisors(factor(v)) if is_prime(d + 1)]
    if odd_only:
        ps = [p for p in ps if p != 2]
    best = {1: 1}
    for p in sorted(ps):
        new = dict(best)
        for d, n in best.items():
            val, pk = d * (p - 1), n * p
            while v % val == 0:
                if val not in new or pk < new[val]:
                    new[val] = pk
                val *= p
                pk *= p
        best = new
    return best.get(v)


def capture(X):
    """K, P, P1, NMAX with R(X) = P/P1"""
    P = P1 = 1
    K = 0
    p = 2
    while True:
        if is_prime(p):
            if P1 * (p - 1) > X:
                break
            P1 *= p - 1
            P *= p
            K += 1
        p += 1
    return K, P, P1, X * P // P1


def phi_table(N):
    phi = list(range(N + 1))
    for p in range(2, N + 1):
        if phi[p] == p:
            for j in range(p, N + 1, p):
                phi[j] -= phi[j] // p
    return phi


def mode_lemma(X):
    K, P, P1, N = capture(X)
    L = 2 * X * X
    phi = phi_table(L)
    biggest = max(n for n in range(1, L + 1) if phi[n] <= X)
    print(f"X = {X}: K = {K}, R = {P}/{P1}, floor(X*R) = {N}; largest n <= 2X^2 = {L} with phi(n) <= X is {biggest}:",
          "OK" if biggest <= N else "LEMMA FAILS")
    return biggest <= N


def grid_points(X):
    g = [x for x in range(1, 100) if x <= X]
    pw = 10
    while pw <= X // 10:
        for m in range(10, 101):
            x = m * pw
            if x <= X and x > g[-1]:
                g.append(x)
        pw *= 10
    if g[-1] != X:
        g.append(X)
    return g


def mode_brute(X, prefix):
    K, P, P1, N = capture(X)
    phi = phi_table(N)
    M = {}
    odd = set()
    for n in range(1, N + 1):
        v = phi[n]
        if v <= X:
            if v not in M:
                M[v] = n
            if n % 2:
                odd.add(v)
    V = [0] * (X + 1)
    Vp = [0] * (X + 1)
    W = [0] * (X + 1)
    Vc = [[0, 0, 0] for _ in range(X + 1)]
    Vpc = [[0, 0, 0] for _ in range(X + 1)]

    def cls(v):
        return 0 if v % 4 == 2 else 1 if v % 8 == 4 else 2
    seen = set()
    for x in range(1, X + 1):
        V[x] = V[x - 1] + (1 if x in M else 0)
        W[x] = W[x - 1] + (1 if (x in M and x not in odd) else 0)
        Vc[x] = list(Vc[x - 1])
        if x in M and x > 1:
            Vc[x][cls(x)] += 1
        Vpc[x] = list(Vpc[x - 1])
        v = phi[x]
        if v not in seen:
            seen.add(v)
            Vp[x] = Vp[x - 1] + 1
            if v > 1:
                Vpc[x][cls(v)] += 1
        else:
            Vp[x] = Vp[x - 1]
    g = grid_points(X)
    with open(prefix + "_grid.txt", "w", newline="\n") as f:
        f.write(f"# x V V' E W Va Vb Vc V'a V'b V'c   (X = {X}, NMAX = {N})\n")
        for x in g:
            f.write(f"{x} {V[x]} {Vp[x]} {V[x] - Vp[x]} {W[x]} {Vc[x][0]} {Vc[x][1]} {Vc[x][2]} "
                    f"{Vpc[x][0]} {Vpc[x][1]} {Vpc[x][2]}\n")

    def extrema(lo, hi):
        mn = mx = lo
        for x in range(lo + 1, hi + 1):
            if V[x] * Vp[mn] < V[mn] * Vp[x]:
                mn = x
            if V[x] * Vp[mx] > V[mx] * Vp[x]:
                mx = x
        return f"{lo} {hi}  {V[mn]} {Vp[mn]} {mn}  {V[mx]} {Vp[mx]} {mx}"
    with open(prefix + "_extrema.txt", "w", newline="\n") as f:
        f.write("# kind lo hi  minV minV' minx  maxV maxV' maxx   (E: consecutive grid points; "
                "I: [m*10^j,(m+1)*10^j], m = 1..9; D: decade)\n")
        for a, b in zip(g, g[1:]):
            f.write("E " + extrema(a, b) + "\n")
        pw = 1
        while pw <= X // 2:
            for m in range(1, 10):
                if (m + 1) * pw <= X:
                    f.write("I " + extrema(m * pw, (m + 1) * pw) + "\n")
            pw *= 10
        pw = 1
        while pw <= X // 10:
            f.write("D " + extrema(pw, 10 * pw) + "\n")
            pw *= 10
    with open(prefix + "_alleven.txt", "w", newline="\n") as f:
        f.write(f"# totients <= {X} with no odd preimage ({W[X]} of them)\n")
        for v in sorted(M):
            if v not in odd:
                f.write(f"{v}\n")
    bigs = sorted((v, n) for v, n in M.items() if n > 2 * v)
    with open(prefix + "_big.txt", "w", newline="\n") as f:
        f.write(f"# totients v <= {X} with M(v) > 2v: v M(v)   ({len(bigs)} of them)\n")
        for v, n in bigs:
            f.write(f"{v} {n}\n")
    hist = {}
    for v, n in M.items():
        key = (len(str(v)), 64 * (n - v) // v)
        hist[key] = hist.get(key, 0) + 1
    with open(prefix + "_hist.txt", "w", newline="\n") as f:
        f.write(f"# digits_of_v bin count : totients v <= {X} with floor(64 (M(v)-v)/v) = bin\n")
        for (d, b) in sorted(hist):
            f.write(f"{d} {b} {hist[(d, b)]}\n")
    nk = {}
    for v, n in M.items():
        k = (n - 1) // X
        nk[k] = nk.get(k, 0) + 1
    with open(prefix + "_nk.txt", "w", newline="\n") as f:
        f.write(f"# k N_k = #{{v <= X : kX < M(v) <= (k+1)X}}   (X = {X}; N_0 = V'(X))\n")
        for k in sorted(nk):
            f.write(f"{k} {nk[k]}\n")
    print(f"brute X={X} N={N} V={V[X]} V'={Vp[X]} W={W[X]} big={len(bigs)}")


def mode_gen(lo, hi, seed, out):
    rng = random.Random(seed)
    q = set()
    for _ in range(250):                       # any integer
        q.add(rng.randrange(lo, hi + 1))
    for _ in range(250):                       # even
        q.add(2 * rng.randrange((lo + 1) // 2, hi // 2 + 1))
    for _ in range(250):                       # multiples of 16
        q.add(16 * rng.randrange((lo + 15) // 16, hi // 16 + 1))
    for _ in range(100):                       # of the form (p-1)(q-1), hence totients
        while True:
            a = rng.randrange(3, 400000)
            b = rng.randrange(3, 400000)
            if is_prime(a) and is_prime(b) and a != b and lo <= (a - 1) * (b - 1) <= hi:
                q.add((a - 1) * (b - 1))
                break
    for _ in range(100):                       # 2^k * (p-1)
        while True:
            k = rng.randrange(1, 20)
            p = rng.randrange(lo >> k, (hi >> k) + 2)
            if is_prime(p) and lo <= (p - 1) << k <= hi:
                q.add((p - 1) << k)
                break
    with open(out, "w", newline="\n") as f:
        for v in sorted(q):
            f.write(f"{v}\n")
    print(f"{len(q)} queries written")


def mode_check(path):
    n = bad = tot = 0
    for line in open(path):
        if line.startswith("#") or not line.strip():
            continue
        v, it, M, od = map(int, line.split())
        m = min_preimage(v)
        mo = min_preimage(v, odd_only=True)
        exp = (v, 1 if m else 0, m or 0, 1 if mo else 0)
        n += 1
        tot += 1 if m else 0
        if exp != (v, it, M, od):
            bad += 1
            print("MISMATCH", line.strip(), "expected", exp)
    print(f"{n} queries checked, {tot} totients among them, {bad} mismatches")


def mode_big(path):
    n = bad = 0
    best = (0, 1)
    for line in open(path):
        if line.startswith("#") or not line.strip():
            continue
        v, M = map(int, line.split()[:2])
        m = min_preimage(v)
        n += 1
        if m != M or not M > 2 * v:
            bad += 1
            print("MISMATCH", line.strip(), "inverse totient gives", m)
        if M * best[1] > best[0] * v:
            best = (M, v)
    print(f"{n} entries checked, {bad} mismatches; largest M(v)/v = {best[0]}/{best[1]} = {best[0] / best[1]:.6f}")


def mode_alleven(path):
    n = bad = 0
    for line in open(path):
        if line.startswith("#") or not line.strip():
            continue
        v = int(line.split()[0])
        n += 1
        if min_preimage(v) is None or min_preimage(v, odd_only=True) is not None:
            bad += 1
            print("MISMATCH", v)
    print(f"{n} entries checked, {bad} mismatches")


if __name__ == "__main__":
    a = sys.argv
    if len(a) >= 4 and a[1] == "brute":
        mode_brute(int(a[2]), a[3])
    elif len(a) >= 3 and a[1] == "lemma":
        mode_lemma(int(a[2]))
    elif len(a) >= 6 and a[1] == "gen":
        mode_gen(int(a[2]), int(a[3]), int(a[4]), a[5])
    elif len(a) >= 3 and a[1] == "check":
        mode_check(a[2])
    elif len(a) >= 3 and a[1] == "big":
        mode_big(a[2])
    elif len(a) >= 3 and a[1] == "alleven":
        mode_alleven(a[2])
    else:
        print(__doc__)

