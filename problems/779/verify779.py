"""Independent verifier for the Erdos #779 witness file (pure Python, standard library only).

Usage:  python verify779.py witnesses.jsonl n_lo n_hi [--selftest]
(the range is explicit: every n in n_lo..n_hi must have a valid record)

For every n in the range it rebuilds P = p_1...p_n from its own sieve and checks one record:

  method "trial":  p is given.  p_n < p < P; p and P + p are proved prime by trial division.
  method "bls":    j, k are given.  Q = p_1...p_j, p = Q*k + 1, N = P + p.
                   p_n < p < P; p and N are proved prime by the theorem below.

THEOREM (Pocklington; Brillhart-Lehmer-Selfridge 1975, Thm 5 with m = 1).
Let x > 1 be odd and x - 1 = F*R, where F is even, every prime q | F is known, and
gcd(F, R) = 1.  Suppose that for every prime q | F there is an integer a with
        a^(x-1) = 1 (mod x)   and   gcd(a^((x-1)/q) - 1, x) = 1.            (I)
Then every prime divisor of x is = 1 (mod F).  If moreover x <= 2F^3 and, writing
R = 2F*s + r with 0 <= r < 2F, either s = 0 or r^2 - 8s is not a perfect square,
then x is prime.
"""
import json, sys
from math import gcd, isqrt


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def sieve(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0] = flags[1] = 0
    i = 2
    while i * i <= limit:
        if flags[i]:
            flags[i * i::i] = bytes(len(range(i * i, limit + 1, i)))
        i += 1
    return [i for i in range(limit + 1) if flags[i]]


PRIMES = sieve(4_000_000)


def prime_by_trial(x):
    if x < 2:
        return False
    for q in PRIMES:
        if q * q > x:
            return True
        if x % q == 0:
            return False
    raise ValueError("number too large for trial division")


def product(values):
    values = list(values)
    if not values:
        return 1
    while len(values) > 1:
        nxt = [values[i] * values[i + 1] for i in range(0, len(values) - 1, 2)]
        if len(values) % 2:
            nxt.append(values[-1])
        values = nxt
    return values[0]


def condition_I(x, a, group):
    """True iff a^(x-1) = 1 and gcd(a^((x-1)/q) - 1, x) = 1 for every q in group."""
    if not group or any(not is_int(q) for q in group):
        return False
    m = product(group)
    if (x - 1) % m:
        return False
    acc = 1
    stack = [(pow(a, (x - 1) // m, x), list(group))]
    while stack:
        c, qs = stack.pop()
        if len(qs) == 1:
            q = qs[0]                      # here c = a^((x-1)/q) mod x
            if pow(c, q, x) != 1:
                return False
            acc = acc * (c - 1) % x
            continue
        half = len(qs) // 2
        left, right = qs[:half], qs[half:]
        stack.append((pow(c, product(right), x), left))
        stack.append((pow(c, product(left), x), right))
    return gcd(acc, x) == 1


def proved_prime(x, known_primes, groups):
    """BLS N-1 proof.  known_primes: list of primes (trusted: produced by our own sieve)."""
    if x < 3 or x % 2 == 0 or 2 not in known_primes:
        return False
    F, R = 1, x - 1
    for q in known_primes:
        if R % q:
            return False                   # every listed prime must divide x - 1
        while R % q == 0:
            R //= q
            F *= q
    # now x - 1 = F*R, gcd(F, R) = 1, F even, prime divisors of F = known_primes
    if x > 2 * F ** 3:
        return False
    s, r = divmod(R, 2 * F)
    if s != 0:
        d = r * r - 8 * s
        if d >= 0 and isqrt(d) ** 2 == d:
            return False
    covered, known = set(), set(known_primes)
    if not isinstance(groups, list):
        return False
    for pair in groups:
        if not (isinstance(pair, list) and len(pair) == 2):
            return False
        a, group = pair
        if not is_int(a) or a < 2 or not isinstance(group, list):
            return False
        if not group or any(not is_int(q) for q in group) or not set(group) <= known:
            return False
        if not condition_I(x, a, group):
            return False
        covered |= set(group)
    return covered == known


TRIAL_MAX_N = 12      # "trial" records are accepted only for n <= 12 (P + p < 10^13)


def check_record(n, rec):
    try:
        return _check_record(n, rec)
    except Exception as exc:                 # malformed record: fail closed
        return "malformed record (%s)" % type(exc).__name__


def _check_record(n, rec):
    assert 2 <= n <= len(PRIMES)
    first = PRIMES[:n]
    P = product(first)
    if not is_int(rec["n"]) or rec["n"] != n:
        return "wrong n"
    if rec["method"] == "trial":
        p = rec["p"]
        if not is_int(p) or n > TRIAL_MAX_N:
            return "bad trial record"
        if not (first[-1] < p < P):
            return "p out of range"
        if not prime_by_trial(p):
            return "p not prime"
        if not prime_by_trial(P + p):
            return "P+p not prime"
        return None
    if rec["method"] == "bls":
        j, k = rec["j"], rec["k"]
        if not (is_int(j) and is_int(k) and 1 <= j <= n and k >= 1):
            return "bad j,k"
        qs = first[:j]
        p = product(qs) * k + 1
        if not (first[-1] < p < P):
            return "p out of range"
        if not proved_prime(p, qs, rec["cert_p"]):
            return "p not proved prime"
        if not proved_prime(P + p, qs, rec["cert_N"]):
            return "P+p not proved prime"
        return None
    return "unknown method"


def selftest(records):
    """Negative controls: every tampered record / composite must be rejected."""
    import copy
    ok = True
    # 1. composites with many Fermat liars must not be proved prime
    for x, qs in ((561, [2]), (1105, [2, 3]), (1729, [2, 3]), (2465, [2]), (6601, [2, 3, 5]),
                  (252601, [2, 3, 5]), (294409, [2, 3]), (56052361, [2, 3, 5])):
        for a in range(2, 60):
            if proved_prime(x, qs, [[a, qs]]):
                print("SELFTEST FAIL: composite accepted", x, a); ok = False
    # 2. true small primes are accepted with a suitable base and agree with trial division
    cnt = 0
    for x in range(3, 4000, 2):
        qs = [q for q in PRIMES[:8] if (x - 1) % q == 0]
        acc = any(proved_prime(x, qs, [[a, qs]]) for a in range(2, 40))
        if acc and not prime_by_trial(x):
            print("SELFTEST FAIL: accepted composite", x); ok = False
        cnt += acc
    print("selftest: %d small primes proved, no composite accepted" % cnt)
    # 2b. malformed / non-integer records must be rejected, never crash or hang
    for n, rec in ((5, {"n": 5, "method": "trial", "p": 23.5}), (2, {"n": 2, "method": "trial", "p": 5.5}),
                   (5, {"n": 5, "method": "trial", "p": True}), (5, {"n": 5, "method": "trial"}),
                   (5, {"n": 5, "method": "trial", "p": 9}), (5, {"n": 5, "method": "trial", "p": 2}),
                   (14, {"n": 14, "method": "trial", "p": 47}),
                   (13, {"n": 13, "method": "bls", "j": 7, "k": 18, "cert_p": [[2, []]], "cert_N": []}),
                   (13, {"n": 13, "method": "bls", "j": 7, "k": 18.0, "cert_p": [], "cert_N": []})):
        if check_record(n, rec) is None:
            print("SELFTEST FAIL: malformed record accepted", rec); ok = False
    if check_record(5, {"n": 5, "method": "trial", "p": 23}) is not None:
        print("SELFTEST FAIL: good trial record rejected"); ok = False
    # 3. tampered records
    sample = [r for r in records.values() if r["method"] == "bls"][:6]
    for rec in sample:
        n = rec["n"]
        if check_record(n, rec) is not None:
            print("SELFTEST FAIL: good record rejected", n); ok = False
        for name, f in (("drop q", lambda r: r["cert_N"][-1][1].pop()),
                        ("drop q in p", lambda r: r["cert_p"][-1][1].pop()),
                        ("swap certs", lambda r: r.update(cert_p=r["cert_N"], cert_N=r["cert_p"]) if r["cert_p"] != r["cert_N"] else r.update(k=0)),
                        ("base 1", lambda r: r["cert_N"][0].__setitem__(0, 1)),
                        ("j-1", lambda r: r.update(j=r["j"] - 1))):
            bad = copy.deepcopy(rec)
            f(bad)
            if check_record(n, bad) is None:
                print("SELFTEST FAIL: tampered record accepted", n, name); ok = False
    print("selftest:", "PASS" if ok else "FAIL")
    return ok


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    records = {}
    for line in open(args[0]):
        rec = json.loads(line)
        records[rec["n"]] = rec
    if len(args) != 3:
        sys.exit("usage: python verify779.py witnesses.jsonl n_lo n_hi [--selftest]")
    lo, hi = int(args[1]), int(args[2])
    if not 2 <= lo <= hi:
        sys.exit("need 2 <= n_lo <= n_hi")
    if "--selftest" in sys.argv:
        if not selftest(records):
            sys.exit(1)
    bad = 0
    for n in range(lo, hi + 1):
        err = "missing" if n not in records else check_record(n, records[n])
        if err:
            bad += 1
            print("n=%d FAILED: %s" % (n, err), flush=True)
    print("checked n = %d..%d: %d failures" % (lo, hi, bad))
    print("RESULT:", "ALL VERIFIED" if bad == 0 else "FAILURES")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
