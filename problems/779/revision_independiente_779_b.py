#!/usr/bin/env python3
"""Second independent verifier for the Erdos problem 779 witness file.

Statement checked for each n: with P_n = p_1 * ... * p_n, there is a prime p
with p_n < p < P_n such that P_n + p is prime.

Record formats (one JSON object per line):
  {"n", "method": "trial", "p"}
      p and P_n + p are proved prime by trial division (small n only).
  {"n", "method": "bls", "j", "k", "cert_p", "cert_N"}
      Q = p_1 * ... * p_j,  p = Q*k + 1,  N = P_n + p.
      cert_p / cert_N are lists of pairs [a, [q, ...]]: base a and the primes
      q <= p_j it is responsible for.

Theorem used for "bls" (Pocklington; Brillhart-Lehmer-Selfridge 1975, Thm 5
with m = 1).  Let x > 1 be odd and x - 1 = F*R with F even, every prime
factor of F known, gcd(F, R) = 1.  If for every prime q | F there is an a
with a^(x-1) = 1 (mod x) and gcd(a^((x-1)/q) - 1, x) = 1, then every prime
divisor of x is 1 (mod F).  If moreover x <= 2 F^3 and, writing
R = 2F*s + r with 0 <= r < 2F, either s = 0 or r^2 - 8s is not a perfect
square, then x is prime.

Proof sketch of the last step (checked by this reviewer, not taken on
trust): if x were composite then x = (cF + 1)(dF + 1) with c, d >= 1, so
R = cdF + c + d.  R is odd and F is even, hence c + d is odd and cd is even.
x <= 2F^3 gives cd < 2F, hence c + d <= cd + 1 <= 2F, and c + d = 2F is
impossible by parity.  So s = cd/2 >= 1, r = c + d and r^2 - 8s = (c - d)^2.

This file was written from the theorem alone, without reading the author's
verifier.  Only the Python standard library is used.

Usage:
  python revision_independiente_779_b.py witnesses1000.jsonl --lo 701 --hi 1000 --procs 4
  python revision_independiente_779_b.py witnesses1000.jsonl --lo 701 --hi 1000 --procs 4 --prp
  python revision_independiente_779_b.py witnesses1000.jsonl --controls
"""

import argparse
import copy
import json
import math
import os
import sys
import time

TRIAL_LIMIT = 10 ** 15      # largest number accepted for proof by trial division
MR_BASES = (2, 3, 5)        # Miller-Rabin bases of the probable-prime cross-check


# --------------------------------------------------------------------------
# Small utilities
# --------------------------------------------------------------------------

def set_low_priority():
    """Run at idle priority so that other work on the machine is not disturbed."""
    try:
        if sys.platform == "win32":
            import ctypes
            k32 = ctypes.windll.kernel32
            k32.GetCurrentProcess.restype = ctypes.c_void_p
            k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
            k32.SetPriorityClass(k32.GetCurrentProcess(), 0x40)
        else:
            os.nice(19)
    except Exception:
        pass


def first_primes(count):
    """The first `count` primes, by a plain sieve of Eratosthenes."""
    limit = 100
    while True:
        sieve = bytearray([1]) * (limit + 1)
        sieve[0] = sieve[1] = 0
        i = 2
        while i * i <= limit:
            if sieve[i]:
                sieve[i * i::i] = bytearray(len(range(i * i, limit + 1, i)))
            i += 1
        primes = [i for i in range(limit + 1) if sieve[i]]
        if len(primes) >= count:
            return primes[:count]
        limit *= 2


def is_int(v):
    """True for a genuine integer (bool is rejected)."""
    return type(v) is int


def trial_prime(x):
    """Deterministic primality by trial division (only for x <= TRIAL_LIMIT)."""
    if x < 2:
        return False
    if x < 4:
        return True
    if x % 2 == 0 or x % 3 == 0:
        return False
    d = 5
    while d * d <= x:
        if x % d == 0 or x % (d + 2) == 0:
            return False
        d += 6
    return True


def no_dup_pairs(pairs):
    """JSON object hook that rejects duplicated keys."""
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate key %r" % key)
        out[key] = value
    return out


def reject_constant(name):
    raise ValueError("non-finite constant %s" % name)


def parse_line(line):
    return json.loads(line, object_pairs_hook=no_dup_pairs,
                      parse_constant=reject_constant)


# --------------------------------------------------------------------------
# The Pocklington / BLS proof checker
# --------------------------------------------------------------------------

class Reject(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Reject(msg)


def leaf_powers(c, qs, x, out):
    """Given c = a^(E) with E = (x-1)/prod(qs), append to `out` the pairs
    (q, a^((x-1)/q) mod x) for every q in qs (divide-and-conquer)."""
    if len(qs) == 1:
        out.append((qs[0], c))
        return
    mid = len(qs) // 2
    left, right = qs[:mid], qs[mid:]
    leaf_powers(pow(c, math.prod(right), x), left, x, out)
    leaf_powers(pow(c, math.prod(left), x), right, x, out)


def bls_prove(x, required_primes, cert):
    """Raise Reject unless `cert` proves x prime through the theorem above.

    required_primes: list of distinct primes (genuinely prime: the caller
    takes them from its own sieve).  Every one of them must divide x - 1, F is
    the full required_primes-smooth part of x - 1, and the groups of `cert`
    must partition required_primes exactly.
    """
    need(is_int(x) and x > 2 and x % 2 == 1, "x must be an odd integer > 2")
    need(len(required_primes) > 0 and required_primes[0] == 2, "2 must be among the primes of F")
    need(type(cert) is list and len(cert) > 0, "certificate must be a non-empty list")

    # --- structure of the certificate
    listed = []
    for group in cert:
        need(type(group) is list and len(group) == 2, "group must be a pair [a, [q, ...]]")
        a, qs = group
        need(is_int(a), "base must be an integer")
        need(2 <= a <= x - 2, "base must satisfy 2 <= a <= x - 2")
        need(type(qs) is list and len(qs) > 0, "prime list of a group must be a non-empty list")
        for q in qs:
            need(is_int(q), "listed prime must be an integer")
        listed.extend(qs)
    need(len(listed) == len(set(listed)), "a prime is listed more than once")
    need(sorted(listed) == sorted(required_primes),
         "groups do not cover exactly the primes p_1..p_j")

    # --- F = full smooth part of x - 1, R = cofactor
    F, R = 1, x - 1
    for q in required_primes:
        need(R % q == 0, "prime %d does not divide x - 1" % q)
        while R % q == 0:
            R //= q
            F *= q
    need(F * R == x - 1, "internal: F*R != x-1")
    need(F % 2 == 0, "F must be even")
    need(R % 2 == 1, "R must be odd")
    need(math.gcd(F, R) == 1, "gcd(F, R) != 1")
    need(x <= 2 * F ** 3, "x > 2 F^3")
    s, r = divmod(R, 2 * F)
    need(0 <= r < 2 * F and R == 2 * F * s + r, "internal: bad division")
    if s != 0:
        disc = r * r - 8 * s
        if disc >= 0:
            root = math.isqrt(disc)
            need(root * root != disc, "r^2 - 8s is a perfect square")

    # --- the two conditions for every prime q of F
    for a, qs in cert:
        qs = sorted(qs)
        m = math.prod(qs)
        e, rem = divmod(x - 1, m)
        need(rem == 0, "internal: product of a group does not divide x - 1")
        leaves = []
        leaf_powers(pow(a, e, x), qs, x, leaves)
        need(sorted(q for q, _ in leaves) == qs, "internal: leaf bookkeeping")
        acc = 1
        for q, b in leaves:
            # b = a^((x-1)/q) mod x, hence b^q = a^(x-1) mod x
            need(pow(b, q, x) == 1, "a^(x-1) != 1 (mod x) for base %d" % a)
            need(b != 1, "a^((x-1)/q) = 1 (mod x) for base %d, q = %d" % (a, q))
            acc = acc * (b - 1) % x
        need(math.gcd(acc, x) == 1, "gcd(a^((x-1)/q) - 1, x) != 1 for base %d" % a)
    return F, R


# --------------------------------------------------------------------------
# Record checker
# --------------------------------------------------------------------------

def build_numbers(rec, primes):
    """Structural checks of a record; return (n, P_n, p, N, j) (j None for trial)."""
    need(type(rec) is dict, "record must be a JSON object")
    n = rec.get("n")
    need(is_int(n) and 2 <= n <= len(primes), "n must be an integer in range")
    method = rec.get("method")
    Pn = math.prod(primes[:n])
    if method == "trial":
        need(set(rec) == {"n", "method", "p"}, "unexpected keys")
        p = rec["p"]
        need(is_int(p), "p must be an integer")
        j = None
    elif method == "bls":
        need(set(rec) == {"n", "method", "j", "k", "cert_p", "cert_N"}, "unexpected keys")
        j, k = rec["j"], rec["k"]
        need(is_int(j) and 1 <= j <= n, "j must be an integer with 1 <= j <= n")
        need(is_int(k) and k >= 1, "k must be an integer >= 1")
        p = math.prod(primes[:j]) * k + 1
    else:
        raise Reject("unknown method")
    need(primes[n - 1] < p < Pn, "p_n < p < P_n fails")
    return n, Pn, p, Pn + p, j


def check_record(rec, primes):
    """Raise Reject unless the record proves the statement for its n."""
    n, Pn, p, N, j = build_numbers(rec, primes)
    if j is None:
        need(N <= TRIAL_LIMIT, "number too large for trial division")
        need(trial_prime(p), "p is composite")
        need(trial_prime(N), "P_n + p is composite")
    else:
        qs = primes[:j]
        try:
            bls_prove(p, qs, rec["cert_p"])
        except Reject as exc:
            raise Reject("cert_p: %s" % exc)
        try:
            bls_prove(N, qs, rec["cert_N"])
        except Reject as exc:
            raise Reject("cert_N: %s" % exc)
    return n


def verdict(rec, primes):
    try:
        check_record(rec, primes)
        return True, "ok"
    except Reject as exc:
        return False, str(exc)


# --------------------------------------------------------------------------
# Independent probable-prime cross-check (Miller-Rabin + strong Lucas)
# --------------------------------------------------------------------------

def miller_rabin(x, a):
    d, s = x - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    b = pow(a, d, x)
    if b == 1 or b == x - 1:
        return True
    for _ in range(s - 1):
        b = b * b % x
        if b == x - 1:
            return True
    return False


def jacobi(a, m):
    a %= m
    result = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if m % 8 in (3, 5):
                result = -result
        a, m = m, a
        if a % 4 == 3 and m % 4 == 3:
            result = -result
        a %= m
    return result if m == 1 else 0


def strong_lucas(x):
    """Strong Lucas probable-prime test with Selfridge's parameters (x odd > 2)."""
    root = math.isqrt(x)
    if root * root == x:
        return False
    D = 5
    while True:
        jac = jacobi(D, x)
        if jac == -1:
            break
        if jac == 0 and abs(D) % x != 0:
            return False
        D = -(D + 2) if D > 0 else -(D - 2)
    Q = (1 - D) // 4                     # P = 1
    d, s = x + 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    half = (x + 1) // 2                  # inverse of 2 modulo x
    U, V, Qk = 1, 1, Q % x               # index 1
    for bit in bin(d)[3:]:
        U = U * V % x                    # index doubling
        V = (V * V - 2 * Qk) % x
        Qk = Qk * Qk % x
        if bit == "1":                   # index + 1
            U, V = (U + V) * half % x, (D * U + V) * half % x
            Qk = Qk * Q % x
    if U == 0 or V == 0:
        return True
    for _ in range(s - 1):
        V = (V * V - 2 * Qk) % x
        Qk = Qk * Qk % x
        if V == 0:
            return True
    return False


def probable_prime(x):
    if x < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if x == q:
            return True
        if x % q == 0:
            return False
    return all(miller_rabin(x, a) for a in MR_BASES) and strong_lucas(x)


# --------------------------------------------------------------------------
# Workers
# --------------------------------------------------------------------------

_PRIMES = None


def _init(count):
    global _PRIMES
    set_low_priority()
    _PRIMES = first_primes(count)


def _work(task):
    mode, line = task
    t0 = time.process_time()
    try:
        rec = parse_line(line)
    except Exception as exc:
        return {"n": None, "mode": mode, "ok": False, "why": "bad JSON: %s" % exc, "cpu": 0.0}
    out = {"n": rec.get("n") if type(rec) is dict else None, "mode": mode}
    if mode == "bls":
        ok, why = verdict(rec, _PRIMES)
        out.update(ok=ok, why=why)
    else:
        try:
            n, Pn, p, N, j = build_numbers(rec, _PRIMES)
            pp, pn = probable_prime(p), probable_prime(N)
            out.update(ok=pp and pn, why="p:%s N:%s" % (pp, pn))
        except Reject as exc:
            out.update(ok=False, why=str(exc))
            p = N = None
    if type(rec) is dict and rec.get("method") == "bls" and out["ok"]:
        n, Pn, p, N, j = build_numbers(rec, _PRIMES)
        out.update(j=rec["j"], k=rec["k"], digits_p=len(str(p)), digits_N=len(str(N)))
    out["cpu"] = round(time.process_time() - t0, 2)
    return out


# --------------------------------------------------------------------------
# Negative controls
# --------------------------------------------------------------------------

def carmichael_controls():
    """No choice of bases 2..60 may certify a Carmichael number, whatever
    subset of the prime factors of x - 1 is used as F."""
    results = []
    for x in (561, 1105, 1729, 294409, 56052361):
        fac, m, d = [], x - 1, 2
        while d * d <= m:
            if m % d == 0:
                fac.append(d)
                while m % d == 0:
                    m //= d
            d += 1
        if m > 1:
            fac.append(m)
        accepted = 0
        tried = 0
        # (a) one base for all primes, all primes of x - 1
        for a in range(2, 61):
            tried += 1
            try:
                bls_prove(x, fac, [[a, list(fac)]])
                accepted += 1
            except Reject:
                pass
        # (b) adversarial: for each prime q, any base 2..60 that passes for q
        #     alone; then every subset of primes containing 2, each prime with
        #     a base that works for it
        good = {}
        for q in fac:
            for a in range(2, 61):
                if pow(a, x - 1, x) == 1 and math.gcd(pow(a, (x - 1) // q, x) - 1, x) == 1:
                    good.setdefault(q, a)
        for mask in range(1, 1 << len(fac)):
            sub = [q for i, q in enumerate(fac) if mask >> i & 1]
            if sub[0] != 2:
                continue
            tried += 1
            cert = [[good.get(q, 2), [q]] for q in sub]
            try:
                bls_prove(x, sub, cert)
                accepted += 1
            except Reject:
                pass
        results.append((x, tried, accepted, sorted(good)))
    return results


def tree_controls(lines_by_n, primes, targets):
    """The divide-and-conquer powers must equal the directly computed
    a^((x-1)/q) mod x; also a few known primes are cross-checked."""
    assert primes[:5] == [2, 3, 5, 7, 11] and primes[99] == 541
    assert primes[499] == 3571 and primes[999] == 7919
    assert all(trial_prime(q) for q in primes) and len(set(primes)) == len(primes)
    assert sum(1 for q in range(primes[-1] + 1) if trial_prime(q)) == len(primes)
    checked = 0
    for n in targets:
        rec = parse_line(lines_by_n[n])
        n_, Pn, p, N, j = build_numbers(rec, primes)
        for x, cert in ((p, rec["cert_p"]), (N, rec["cert_N"])):
            for a, qs in cert:
                leaves = []
                leaf_powers(pow(a, (x - 1) // math.prod(qs), x), sorted(qs), x, leaves)
                for q, b in leaves:
                    assert b == pow(a, (x - 1) // q, x)
                    checked += 1
    return checked


def semiprime_controls():
    """Composite x = (cF + 1)(dF + 1) with both factors prime, for which
    bases satisfying BOTH Pocklington conditions for every prime of F exist
    (found here by direct search).  For such x only the size condition
    x <= 2F^3 and the perfect-square condition stand between the certificate
    and a false proof, so these controls exercise exactly those two branches.
    Returns (cases, rejected by square, rejected by size, accepted, other)."""
    cases = by_square = by_size = accepted = other = 0
    for F in (6, 10, 30, 210, 2310):
        fac = [q for q in (2, 3, 5, 7, 11) if F % q == 0]
        for c in range(1, 40):
            if not trial_prime(c * F + 1):
                continue
            for d in range(c, 120):
                if not trial_prime(d * F + 1):
                    continue
                x = (c * F + 1) * (d * F + 1)
                cert = []
                for q in fac:
                    for a in range(2, min(x - 1, 3000)):
                        if (pow(a, x - 1, x) == 1
                                and math.gcd(pow(a, (x - 1) // q, x) - 1, x) == 1):
                            cert.append([a, [q]])
                            break
                    else:
                        break
                if len(cert) != len(fac):
                    continue
                cases += 1
                try:
                    bls_prove(x, fac, cert)
                    accepted += 1
                    print("  ACCEPTED COMPOSITE x = %d" % x)
                except Reject as exc:
                    if "perfect square" in str(exc):
                        by_square += 1
                    elif "2 F^3" in str(exc):
                        by_size += 1
                    else:
                        other += 1
    return cases, by_square, by_size, accepted, other


def mutations(rec, primes):
    """Yield (name, mutated record) for a valid "bls" record."""
    def clone():
        return copy.deepcopy(rec)

    n, Pn, p, N, j = build_numbers(rec, primes)
    pj = primes[j - 1]

    m = clone(); m["k"] += 1; yield "k+1", m
    m = clone(); m["k"] -= 1; yield "k-1", m
    m = clone(); m["k"] = 0; yield "k=0", m
    m = clone(); m["k"] = -m["k"]; yield "k negated", m
    m = clone(); m["k"] = float(m["k"]); yield "k as float", m
    m = clone(); m["k"] = str(m["k"]); yield "k as string", m
    m = clone(); m["j"] -= 1; yield "j-1 (certs unchanged)", m
    m = clone(); m["j"] -= 1
    for key in ("cert_p", "cert_N"):
        m[key] = [[a, [q for q in qs if q != pj]] for a, qs in m[key]]
        m[key] = [g for g in m[key] if g[1]]
    yield "j-1 and p_j removed from both certs", m
    m = clone(); m["j"] += 1; yield "j+1 (certs unchanged)", m
    m = clone(); m["j"] = n + 1; yield "j = n+1", m
    m = clone(); m["j"] = True; yield "j as bool", m
    for key in ("cert_p", "cert_N"):
        m = clone(); m[key][0][1] = m[key][0][1][:-1]
        if not m[key][0][1]:
            m[key] = m[key][1:]
        yield "%s: drop one q from first group" % key, m
        m = clone(); m[key][0][0] = 1; yield "%s: base 1" % key, m
        m = clone(); m[key][0][0] = 0; yield "%s: base 0" % key, m
        m = clone(); m[key][0][0] = (p if key == "cert_p" else N) - 1
        yield "%s: base x-1" % key, m
        m = clone(); m[key][0][0] = (p if key == "cert_p" else N) + 1
        yield "%s: base x+1" % key, m
        m = clone(); m[key][0][0] = "2"; yield "%s: base as string" % key, m
        # a base inside the allowed range whose (x-1)/q-th power is 1
        xx = p if key == "cert_p" else N
        q0 = m[key][0][1][-1]
        m = clone(); m[key][0][0] = pow(m[key][0][0], q0, xx)
        yield "%s: base replaced by its q-th power" % key, m
        m = clone(); m[key][0][1].append(m[key][0][1][0])
        yield "%s: repeated q inside a group" % key, m
        m = clone(); m[key].append([3, [m[key][0][1][0]]])
        yield "%s: q listed in two groups" % key, m
        m = clone(); m[key][0][1][-1] = 4 if m[key][0][1][-1] != 4 else 9
        yield "%s: q replaced by a composite" % key, m
        m = clone(); m[key][0][1].append(primes[j] if j < len(primes) else 1000003)
        yield "%s: extra prime p_(j+1)" % key, m
        m = clone(); m[key] = []; yield "%s: empty certificate" % key, m
        m = clone(); m[key].append([2, []]); yield "%s: extra empty group" % key, m
    if rec["cert_p"] != rec["cert_N"]:
        m = clone(); m["cert_p"], m["cert_N"] = m["cert_N"], m["cert_p"]
        yield "swap cert_p and cert_N", m
    if n + 1 <= len(primes):
        m = clone(); m["n"] += 1; yield "n+1", m
    m = clone(); m["n"] -= 1; yield "n-1", m
    yield "method trial with the same p", {"n": n, "method": "trial", "p": p}
    m = clone(); m["extra"] = 1; yield "extra key", m


def run_controls(lines_by_n, primes, targets):
    print("== Carmichael controls (bases 2..60) ==")
    bad = 0
    for x, tried, accepted, good in carmichael_controls():
        print("x = %d: %d certificates tried, %d accepted; primes of x-1 with some "
              "passing base: %s" % (x, tried, accepted, good))
        bad += accepted
    small = [n for n in targets if n <= 200]
    print("== Sieve and power-tree controls ==")
    print("sieve agrees with trial division; %d tree leaves equal the direct powers "
          "(n in %s)" % (tree_controls(lines_by_n, primes, small), small))
    print("== Composite controls that satisfy every Pocklington condition ==")
    cases, by_square, by_size, accepted, other = semiprime_controls()
    print("%d composites with valid Pocklington bases: %d rejected by the square "
          "condition, %d by x <= 2F^3, %d by another check, %d ACCEPTED"
          % (cases, by_square, by_size, other, accepted))
    bad += accepted + (cases == 0) + (by_square == 0) + (by_size == 0)
    print("== Trial-division record controls ==")
    for name, rec in (("p composite", {"n": 5, "method": "trial", "p": 25}),
                      ("p = p_n", {"n": 5, "method": "trial", "p": 11}),
                      ("p > P_n", {"n": 3, "method": "trial", "p": 31}),
                      ("P_n + p composite", {"n": 5, "method": "trial", "p": 13}),
                      ("p as bool", {"n": 2, "method": "trial", "p": True}),
                      ("valid (must be accepted)", {"n": 5, "method": "trial", "p": 23})):
        ok, why = verdict(rec, primes)
        expect = name.startswith("valid")
        print("%-28s -> %s (%s)" % (name, "ACCEPTED" if ok else "rejected", why))
        bad += ok != expect
    print("== Mutated bls records ==")
    total = 0
    for n in targets:
        rec = parse_line(lines_by_n[n])
        ok, why = verdict(rec, primes)
        print("n = %d original -> %s" % (n, "accepted" if ok else "REJECTED " + why))
        bad += not ok
        small = build_numbers(rec, primes)[3] <= TRIAL_LIMIT
        for name, mut in mutations(rec, primes):
            t0 = time.process_time()
            ok, why = verdict(mut, primes)
            total += 1
            # a "trial" record with the same p is a legitimate proof when
            # P_n + p is within reach of trial division
            legit = small and name.startswith("method trial")
            print("n = %d | %-40s -> %s | %s | %.1fs"
                  % (n, name, ("accepted (legitimate)" if legit else "ACCEPTED") if ok
                     else "rejected", why, time.process_time() - t0))
            sys.stdout.flush()
            bad += ok != legit
    print("mutations tried: %d; unexpected outcomes in all controls: %d" % (total, bad))
    return bad


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("witnesses")
    ap.add_argument("--lo", type=int, default=2)
    ap.add_argument("--hi", type=int, default=10 ** 9)
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--prp", action="store_true",
                    help="run the probable-prime cross-check instead of the proof check")
    ap.add_argument("--controls", action="store_true", help="run the negative controls")
    ap.add_argument("--targets", default="13,40,120,701,850,1000",
                    help="values of n whose records are mutated by --controls")
    ap.add_argument("--out", default=None, help="write one JSON line per record here")
    args = ap.parse_args()
    set_low_priority()

    with open(args.witnesses, "r", encoding="ascii", newline="") as fh:
        lines = fh.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    # every line must be a record for n = 2, 3, 4, ... in order
    lines_by_n = {}
    for idx, line in enumerate(lines):
        n = parse_line(line).get("n")
        if n != idx + 2 or type(n) is not int:
            print("FAIL: line %d has n = %r, expected %d" % (idx + 1, n, idx + 2))
            return 1
        lines_by_n[n] = line
    nmax = len(lines) + 1
    count = nmax + 1                    # one spare prime for the controls

    if args.controls:
        primes = first_primes(count)
        targets = [int(t) for t in args.targets.split(",") if int(t) in lines_by_n]
        return 1 if run_controls(lines_by_n, primes, targets) else 0

    lo, hi = max(args.lo, 2), min(args.hi, nmax)
    mode = "prp" if args.prp else "bls"
    # heaviest records first, so that the pool is balanced
    tasks = [(mode, lines_by_n[n]) for n in range(hi, lo - 1, -1)]
    t0 = time.time()
    results = []
    sink = open(args.out, "w", encoding="ascii") if args.out else None

    def handle(res):
        results.append(res)
        if sink:
            sink.write(json.dumps(res) + "\n")
            sink.flush()
        if not res["ok"]:
            print("FAIL n = %s: %s" % (res["n"], res["why"]))
            sys.stdout.flush()

    if args.procs > 1:
        import multiprocessing
        with multiprocessing.Pool(args.procs, initializer=_init, initargs=(count,)) as pool:
            for res in pool.imap_unordered(_work, tasks):
                handle(res)
    else:
        _init(count)
        for task in tasks:
            handle(_work(task))
    if sink:
        sink.close()

    good = sorted(r["n"] for r in results if r["ok"])
    cpu = sum(r["cpu"] for r in results)
    print("mode %s, n = %d..%d: %d records, %d pass, %d fail; cpu %.0f s, wall %.0f s"
          % (mode, lo, hi, len(results), len(good), len(results) - len(good), cpu, time.time() - t0))
    if good == list(range(lo, hi + 1)):
        print("ALL PASS: every n in %d..%d has a passing record" % (lo, hi))
        return 0
    print("NOT ALL PASS")
    return 1


if __name__ == "__main__":
    sys.exit(main())
