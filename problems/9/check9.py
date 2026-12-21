"""Independent checks for the Erdos #9 / A156695 computation (pure Python; shares no code with p9.c).

  python check9.py collect OUT_DIR X CHUNK [BFILE]
        OUT_DIR/c_<i>.txt = output of `p9 i*CHUNK (i+1)*CHUNK`, i = 0 .. X/CHUNK - 1.
        Checks: every chunk present with a matching DONE line; the prime counts add up to pi(X) - 1
        (known values of pi for X = 10^9 ... 10^13); every MEMBER is re-proved a member with our own
        primality test; optionally the members below the last b-file term equal OEIS b156695.txt.
        Writes members_ge1.txt (a, b >= 1; OEIS A156695) and members_ge0.txt (k, l >= 0; problem #9).
  python check9.py window LO HI
        Recomputes all members in [LO, HI) by a different method (no sieve: direct test of every odd n
        with our own primality test) and prints them as "MEMBER n" - to be compared with `p9 LO HI`.
"""
import os, re, sys
from math import isqrt

PI = {10**9: 50847534, 10**10: 455052511, 10**11: 4118054813, 10**12: 37607912018, 3 * 10**12: 108340298703,
      10**13: 346065536839}        # 3e12: computed independently by the reviewer (Lucy method)
BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)      # deterministic below 3.18e23 (Sorenson-Webster)


def is_prime(n):
    if n < 2:
        return False
    for p in BASES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in BASES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def two_power_sums(limit, lowest_exponent):
    pw = []
    e = lowest_exponent
    while (1 << e) < limit:
        pw.append(1 << e)
        e += 1
    return sorted({x + y for x in pw for y in pw if x + y < limit})


def is_member(n, lowest_exponent=1):
    return not any(is_prime(n - t) for t in two_power_sums(n, lowest_exponent))


def window(lo, hi):
    # direct test of every odd n in [lo, hi): no sieve, every primality by Miller-Rabin
    for n in range(lo | 1, hi, 2):
        if is_member(n):
            print("MEMBER", n)
    print("WINDOW %d %d done" % (lo, hi))


def collect(out_dir, X, chunk, bfile=None):
    ok, members, primes, partial = True, [], 0, {}
    if X % chunk:
        print("X must be a multiple of CHUNK"); return False
    for i in range(X // chunk):
        path = os.path.join(out_dir, "c_%d.txt" % i)
        if not os.path.exists(path):
            print("missing", path); ok = False; continue
        lines = [l for l in open(path).read().split("\n") if l.strip()]
        m = re.fullmatch(r"DONE (\d+) (\d+) primes=(\d+) survivors=(\d+) members=(\d+)", lines[-1]) if lines else None
        if not m or (int(m.group(1)), int(m.group(2))) != (i * chunk, (i + 1) * chunk):
            print("bad DONE line in", path); ok = False; continue
        mem = [int(l[7:]) for l in lines[:-1] if re.fullmatch(r"MEMBER \d+", l)]
        if len(mem) != len(lines) - 1 or len(mem) != int(m.group(5)) or any(not i * chunk <= n < (i + 1) * chunk for n in mem):
            print("inconsistent member lines in", path); ok = False
        members += mem
        primes += int(m.group(3))
        partial[i] = primes
    print("odd primes below X: counted %d" % primes)
    refs = [x for x in sorted(PI) if x <= X and x % chunk == 0]
    for x in refs:                           # partial sums against known values of pi
        print("  below %d: counted %d, expected pi - 1 = %d" % (x, partial.get(x // chunk - 1), PI[x] - 1))
        ok &= partial.get(x // chunk - 1) == PI[x] - 1
    if X not in PI:
        print("  (no reference value of pi at X itself)")
    if members != sorted(set(members)):
        print("members not strictly increasing"); ok = False
    bad = [n for n in members if n % 2 == 0 or not is_member(n)]
    print("members re-proved with independent primality test: %d of %d" % (len(members) - len(bad), len(members)))
    ok &= not bad
    if bfile:
        ref = [int(l.split()[1]) for l in open(bfile) if l.strip() and not l.startswith("#")]
        lim = 10 ** 12                      # the b-file is "terms < 10^12"
        if X < lim:
            lim = X
            ref = [n for n in ref if n < lim]
        ours = [n for n in members if n < lim]
        print("OEIS b-file: %d terms below %d; ours below %d: %d; identical: %s" % (len(ref), lim, lim, len(ours), ours == ref))
        ok &= ours == ref
    ge0 = [n for n in members if is_member(n, 0)]
    if ok:
        open("members_ge1.txt", "w").write("".join("%d\n" % n for n in members))
        open("members_ge0.txt", "w").write("".join("%d\n" % n for n in ge0))
    print("members with a, b >= 1 (A156695): %d;  with k, l >= 0 (problem #9): %d" % (len(members), len(ge0)))
    print("first members (k, l >= 0):", ge0[:6])
    print("all members > 5 divisible by 255:", all(n % 255 == 0 for n in members if n > 5))
    print("RESULT:", "ALL CHECKS PASSED for X = %d" % X if ok else "FAILED")
    return ok


if __name__ == "__main__":
    if sys.argv[1] == "window":
        window(int(sys.argv[2]), int(sys.argv[3]))
    else:
        sys.exit(0 if collect(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else None) else 1)
