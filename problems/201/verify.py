"""Checks the finite claims of WRITEUP.md. Standard library only.   python verify.py
tau(A,k) = least number of elements of A meeting every k-term progression inside A,
so the largest k-progression-free subset of A has |A| - tau(A,k) elements."""
import itertools, json, os, random, sys, time

def aps(A, k):
    S = set(A); L = sorted(S); top = L[-1] if L else 0; out = []
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            d = b - a
            if a + (k - 1) * d > top: break
            if all(a + j * d in S for j in range(2, k)):
                out.append(frozenset(a + j * d for j in range(k)))
    return out

def hits(P, t):
    """A set of at most t points meeting every member of P, or None (exhaustive search).
    Branch on the points of one member; a point refused in an earlier branch stays refused."""
    def go(P, t, banned):
        if not P: return []
        if t == 0: return None
        used = set(); disjoint = 0
        for e in sorted(P, key=lambda e: len(e - banned)):   # greedy packing bound
            if not (e & used): used |= e; disjoint += 1
            if disjoint > t: return None
        e = min(P, key=lambda e: len(e - banned)) - banned
        deg = {x: sum(x in f for f in P) for x in e}
        for x in sorted(e, key=lambda x: -deg[x]):
            r = go([f for f in P if x not in f], t - 1, banned)
            if r is not None: return [x] + r
            banned = banned | {x}
        return None
    return go(P, t, frozenset())

def tau(A, k):
    P = aps(A, k); t = 0
    while True:
        D = hits(P, t)
        if D is not None:
            assert len(D) <= t and all(set(D) & e for e in P)
            return t
        t += 1

def L(p, x): return p * x - (x // 2) * ((x + 1) // 2)

def bound(p, N):
    """Theorem 2: largest tau allowed for N < p^2 points."""
    return max(x for x in range(2 * p + 1) if L(p, x) <= N)

def T(k, x):
    """Set of Theorem 1."""
    return sorted(set(range(1, (x - 1) * k + 2)) | {1 + k * i for i in range(k)})

def ok(c, msg):
    if not c: sys.exit("FAIL: " + msg)

W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs", "witnesses.json")))["sets"]
t0 = time.time()
def done(msg): print("ok  %-72s %6.1fs" % (msg, time.time() - t0), flush=True)

for k in range(3, 8):
    for x in range(1, k + 1):
        A = T(k, x)
        ok(len(A) == x * (k - 1) + 1, "size"); ok(tau(A, k) >= x, "Theorem 1 k=%d x=%d" % (k, x))
done("Theorem 1: tau >= x for 3 <= k <= 7, 1 <= x <= k")

Rint = {}
for p in (3, 5, 7):
    for N in range(1, p * (p - 1) + 1):
        Rint[p, N] = N - tau(range(1, N + 1), p)
        ok(Rint[p, N] == N - N // p, "R_%d(%d)" % (p, N))
done("Lemma 3: R_p(N) = N - floor(N/p), N <= p(p-1), p = 3, 5, 7")

for k in (4, 10, 16):
    ok(tau(range(1, 3 * k - 1), k) == 2, "even k"); ok(tau(T(k, 3), k) >= 3, "even k")
for k in range(3, 16, 2):
    ok(tau(range(1, 2 * k), k) == 1, "odd k"); ok(tau(T(k, 2), k) >= 2, "odd k")
done("Corollary 4(b),(c): G_k < R_k at 2k-1 (odd k <= 15), 3k-2 (k=4,10,16)")

for n in range(1, 13):
    for c in itertools.combinations(range(1, 12), n - 1):
        A = (0,) + c
        ok(len(A) >= min(L(3, min(tau(A, 3), 6)), 9), "Theorem 2, p=3")
random.seed(201)
for p in (5, 7):
    for _ in range(300):
        width = random.randint(p, p * p + 5); n = random.randint(p, min(width, p * p - 1))
        A = random.sample(range(width), n)
        ok(tau(A, p) <= bound(p, n), "Theorem 2, p=%d %s" % (p, sorted(A)))
for p in (5, 7):                       # sets close to the bound: Theorem 1 sets and witnesses, one or two points moved
    base = [T(p, x) for x in range(2, p)] + [w["A"] for w in W if w["k"] == p]
    for A in base:
        for _ in range(25):
            B = set(A)
            for x in random.sample(sorted(B), random.choice((0, 1, 2))): B.remove(x)
            while len(B) < len(A): B.add(random.randint(1, max(A) + 3))
            ok(tau(B, p) <= bound(p, len(B)), "Theorem 2 near-extremal")
done("Theorem 2: subsets of {0..11} containing 0 (p=3), random, near-extremal")

low = {}
for w in W:
    A, k, t = w["A"], w["k"], w["tau"]
    ok(len(set(A)) == len(A), "distinct"); ok(tau(A, k) == t, "witness k=%d N=%d" % (k, len(A)))
    low.setdefault(k, {})[len(A)] = t
done("witness sets: tau recomputed exactly")

print("\n  N  G_5(N)  R_5(N)")
for N in range(5, 24):
    lo = max([1] + [t for n, t in low[5].items() if n <= N]); hi = bound(5, N)
    ok(lo == hi, "G_5(%d) not determined" % N)
    print("%3d %6d %7d" % (N, N - hi, N - tau(range(1, N + 1), 5)))
ok(low[7][41] == 8 and 41 - 8 == 33 and Rint[7, 41] == 36, "k=7, N=41")
print("\nG_7(41) <= 33 < 36 = R_7(41)\nALL CHECKS PASSED  (%.0fs)" % (time.time() - t0))
