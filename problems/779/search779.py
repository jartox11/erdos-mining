"""Search for certified witnesses for Erdos #779 (Deaconescu).

For n >= N_TRIAL we look for k >= 1 such that, with Q = p_1...p_j (Q^3 >= P),
    p = Q*k + 1   and   N = P + p
are both prime.  Then p - 1 = Q*k and N - 1 = Q*(P/Q + k) have the fully
factored divisor Q, large enough for the Brillhart-Lehmer-Selfridge N-1 test.
Uses GMP (through ctypes) only for speed; the certificates are re-checked by
verify779.py, which is pure Python and shares no code with this file.
Output: one JSON line per n.
"""
import ctypes, json, math, sys, time, os
from multiprocessing import Pool

N_TRIAL = 13          # below this: least prime offset, trial division
SIEVE_LIMIT = 3_000_000
BLOCK = 1 << 18

# ---------------------------------------------------------------- GMP glue
def _load():
    for name in (r"C:\Program Files\Git\mingw64\bin\libgmp-10.dll", "libgmp.so.10", "libgmp-10.dll"):
        try:
            return ctypes.CDLL(name)
        except OSError:
            pass
    raise SystemExit("libgmp not found")

class MPZ(ctypes.Structure):
    _fields_ = [("alloc", ctypes.c_int), ("size", ctypes.c_int), ("d", ctypes.c_void_p)]

G = None
def gmp():
    global G
    if G is None:
        G = _load()
        for f in ("__gmpz_init", "__gmpz_clear"):
            getattr(G, f).argtypes = [ctypes.POINTER(MPZ)]
        G.__gmpz_set_str.argtypes = [ctypes.POINTER(MPZ), ctypes.c_char_p, ctypes.c_int]
        G.__gmpz_powm.argtypes = [ctypes.POINTER(MPZ)] * 4
        G.__gmpz_get_str.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.POINTER(MPZ)]
        G.__gmpz_get_str.restype = ctypes.c_char_p
        G.__gmpz_sizeinbase.argtypes = [ctypes.POINTER(MPZ), ctypes.c_int]
        G.__gmpz_sizeinbase.restype = ctypes.c_size_t
    return G

def powmod(a, e, m):
    g = gmp()
    A, E, M, R = MPZ(), MPZ(), MPZ(), MPZ()
    for z in (A, E, M, R):
        g.__gmpz_init(ctypes.byref(z))
    g.__gmpz_set_str(ctypes.byref(A), b"%x" % a, 16)
    g.__gmpz_set_str(ctypes.byref(E), b"%x" % e, 16)
    g.__gmpz_set_str(ctypes.byref(M), b"%x" % m, 16)
    g.__gmpz_powm(ctypes.byref(R), ctypes.byref(A), ctypes.byref(E), ctypes.byref(M))
    buf = ctypes.create_string_buffer(g.__gmpz_sizeinbase(ctypes.byref(R), 16) + 2)
    g.__gmpz_get_str(buf, 16, ctypes.byref(R))
    r = int(buf.value, 16)
    for z in (A, E, M, R):
        g.__gmpz_clear(ctypes.byref(z))
    return r

def is_prp(x):
    return powmod(2, x - 1, x) == 1

# ---------------------------------------------------------------- helpers
def primes_upto(n):
    s = bytearray([1]) * (n + 1); s[0] = s[1] = 0
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if s[i]]

SMALL = None
def small_primes():
    global SMALL
    if SMALL is None:
        SMALL = primes_upto(SIEVE_LIMIT)
    return SMALL

def trial_prime(x):
    if x < 2:
        return False
    for q in small_primes():
        if q * q > x:
            return True
        if x % q == 0:
            return False
    raise ValueError("trial range exceeded")

def prod(xs):
    xs = list(xs)
    while len(xs) > 1:
        xs = [xs[i] * xs[i + 1] if i + 1 < len(xs) else xs[i] for i in range(0, len(xs), 2)]
    return xs[0] if xs else 1

def leaves(c, qs, m, out):
    """c = a^(E/prod(qs)) mod m ; appends (q, a^(E/q) mod m)."""
    if len(qs) == 1:
        out.append((qs[0], c)); return
    h = len(qs) // 2
    L, R = qs[:h], qs[h:]
    leaves(powmod(c, prod(R), m), L, m, out)
    leaves(powmod(c, prod(L), m), R, m, out)

def certify(x, qs):
    """Groups [(a, [q,...])] with a^(x-1)=1 and a^((x-1)/q) != 1 (mod x) for q in group."""
    E = x - 1
    todo, groups = list(qs), []
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if not todo:
            break
        out = []
        leaves(powmod(a, E // prod(todo), x), todo, x, out)
        good = [q for q, c in out if c != 1 and math.gcd(c - 1, x) == 1]
        if good:
            groups.append([a, good])
            todo = [q for q in todo if q not in set(good)]
    if todo:
        raise RuntimeError("no base found for %r" % todo[:5])
    return groups

def bls_ok(x, qs):
    F, E = 1, x - 1
    for q in qs:
        while E % q == 0:
            E //= q; F *= q
    s, r = divmod(E, 2 * F)
    if x > 2 * F ** 3:
        return False
    if s == 0:
        return True
    d = r * r - 8 * s
    return d < 0 or math.isqrt(d) ** 2 != d

# ---------------------------------------------------------------- search
def solve(n):
    t0 = time.time()
    ps = small_primes()
    first = ps[:n]
    P = prod(first)
    if n < N_TRIAL:
        for p in ps[n:]:
            if p < P and trial_prime(P + p):
                return {"n": n, "method": "trial", "p": p, "sec": round(time.time() - t0, 2)}
        raise RuntimeError("no trial witness n=%d" % n)
    j, Q = 0, 1
    while Q ** 3 < P:
        Q *= first[j]; j += 1
    qs = first[:j]
    sieve_ps = [s for s in ps if s > first[j - 1]]
    pn = first[-1]
    rp, rN = [], []
    for s in sieve_ps:
        inv = pow(Q % s, -1, s)
        rp.append((-inv) % s)                                   # k = rp  =>  s | Qk+1
        rN.append((-((P + 1) % s) * inv) % s if s > pn else -1)  # k = rN  =>  s | P+Qk+1
    tests = 0
    base = 1
    kmax = min(P // Q - 1, Q - 1)
    while base <= kmax:
        alive = bytearray([1]) * BLOCK
        for i, s in enumerate(sieve_ps):
            st = (rp[i] - base) % s
            alive[st::s] = bytes(len(range(st, BLOCK, s)))
            if rN[i] >= 0:
                st = (rN[i] - base) % s
                alive[st::s] = bytes(len(range(st, BLOCK, s)))
        for off in range(BLOCK):
            if not alive[off]:
                continue
            k = base + off
            if k > kmax:
                break
            p = Q * k + 1
            tests += 1
            if not is_prp(p):
                continue
            N = P + p
            if not is_prp(N):
                continue
            if not (bls_ok(p, qs) and bls_ok(N, qs)):
                continue
            try:
                cp, cN = certify(p, qs), certify(N, qs)
            except RuntimeError:
                continue
            return {"n": n, "method": "bls", "j": j, "k": k, "cert_p": cp, "cert_N": cN,
                    "tests": tests, "sec": round(time.time() - t0, 2)}
        base += BLOCK
    raise RuntimeError("no witness n=%d" % n)

if __name__ == "__main__":
    lo, hi, procs, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)["n"] for l in open(out)}
    todo = [n for n in range(lo, hi + 1) if n not in done]
    with Pool(procs) as pool, open(out, "a") as f:
        for res in pool.imap_unordered(solve, todo, chunksize=1):
            f.write(json.dumps(res, separators=(",", ":")) + "\n"); f.flush()
            if res["n"] % 25 == 0 or res.get("sec", 0) > 120:
                print(res["n"], res["method"], res.get("k"), res.get("tests"), res["sec"], flush=True)
