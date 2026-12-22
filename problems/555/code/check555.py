#!/usr/bin/env python3
"""Checker for the colourings behind the lower bounds on R_k(C_{2m}) (Erdos problem 555).

Python 3 standard library only.  For each colouring it checks that every pair of vertices has
exactly one colour, computes the blocks (maximal 2-connected pieces) of every colour class from
the colour matrix alone, and accepts a block only if
  (A) it has fewer than 2m vertices, or
  (B) at most m-1 of its vertices (the supplied set) meet every one of its edges.
A cycle lies inside one block, and a cycle C_{2m} needs 2m vertices and at least m vertices to
meet all its edges, so (A) or (B) excludes C_{2m}.
"""
import os
import sys

sys.setrecursionlimit(100000)
HERE = os.path.dirname(os.path.abspath(__file__))


def require(cond, msg):
    if not cond:
        raise SystemExit("CHECK FAILED: " + msg)


# ---------- finite fields (small table arithmetic) ----------
POLY = {4: (2, [1, 1]), 8: (2, [1, 1, 0]), 9: (3, [1, 0])}  # x^2=-(1+x); x^3=-(1+x); x^2=-1


def field(q):
    """Return (add, mul) tables; q prime or in POLY. Verified below to be a field."""
    if q in POLY:
        p, low = POLY[q]
        d = len(low)
        vec = [[(a // p ** i) % p for i in range(d)] for a in range(q)]
        num = lambda v: sum(c * p ** i for i, c in enumerate(v))

        def mul(a, b):
            r = [0] * (2 * d - 1)
            for i, s in enumerate(vec[a]):
                for j, t in enumerate(vec[b]):
                    r[i + j] = (r[i + j] + s * t) % p
            for i in range(2 * d - 2, d - 1, -1):
                for j in range(d):
                    r[i - d + j] = (r[i - d + j] - r[i] * low[j]) % p
            return num(r[:d])
        add = [[num([(s + t) % p for s, t in zip(vec[a], vec[b])]) for b in range(q)] for a in range(q)]
        mult = [[mul(a, b) for b in range(q)] for a in range(q)]
    else:
        add = [[(a + b) % q for b in range(q)] for a in range(q)]
        mult = [[a * b % q for b in range(q)] for a in range(q)]
    for a in range(1, q):
        require(sorted(mult[a]) == list(range(q)), "not a field of order %d" % q)
    return add, mult


def plane(n):
    """Affine plane of order n: classes[c] = list of n parallel lines, each a list of points."""
    add, mul = field(n)
    pt = lambda x, y: x * n + y
    classes = [[[pt(x, y) for y in range(n)] for x in range(n)]]
    for s in range(n):
        classes.append([[pt(x, add[mul[s][x]][t]) for x in range(n)] for t in range(n)])
    seen = set()
    for cl in classes:
        require(sorted(p for l in cl for p in l) == list(range(n * n)), "class is not a partition")
        for l in cl:
            for i in range(n):
                for j in range(i):
                    e = frozenset((l[i], l[j]))
                    require(e not in seen, "two points on two lines")
                    seen.add(e)
    require(len(seen) == n * n * (n * n - 1) // 2, "plane is not complete")
    return classes


def small_set(n, b, size):
    """Greedy/backtracking search for `size` points of the plane with at most b on every line."""
    cl = plane(n)
    lines = [l for c in cl for l in c]
    on = [[i for i, l in enumerate(lines) if p in l] for p in range(n * n)]
    cnt = [0] * len(lines)
    chosen = []

    def rec(start):
        if len(chosen) == size:
            return True
        for p in range(start, n * n):
            if all(cnt[i] < b for i in on[p]):
                for i in on[p]:
                    cnt[i] += 1
                chosen.append(p)
                if rec(p + 1):
                    return True
                chosen.pop()
                for i in on[p]:
                    cnt[i] -= 1
        return False
    require(rec(0), "no such point set")
    return list(chosen)


# ---------- the two constructions ----------
def theorem1(k, m):
    """2(k-1)(m-1)+2 vertices. Returns (matrix, covers) with covers[c] = candidate cover sets."""
    n = k - 1
    lab = [(i, s) for i in range(1, n + 1) for s in (0, 1) for _ in range(m - 1)] + ["x", "y"]
    N = len(lab)

    def colour(a, b):
        if "y" in (a, b):
            return 0
        if a == "x":
            return b[0]
        if b == "x":
            return a[0]
        if a[0] == b[0]:
            return a[0] if a[1] == b[1] else 0
        return min(a[0], b[0]) if a[1] == b[1] else max(a[0], b[0])
    M = [[-1 if u == v else colour(lab[u], lab[v]) for v in range(N)] for u in range(N)]
    covers = {c: [set(v for v in range(N) if lab[v] == (c, s)) for s in (0, 1)] for c in range(1, n + 1)}
    covers[0] = []
    return M, covers


def theorem2(k, w, S=()):
    """Affine plane of order k-1; points of S get weight w+1, the others w; plus k cut vertices."""
    n = k - 1
    cl = plane(n)
    line_colour = {}
    for c, lines in enumerate(cl):
        for l in lines:
            for p in l:
                for q in l:
                    if p != q:
                        line_colour[p, q] = c
    lab = [("p", p) for p in range(n * n) for _ in range(w + (p in S))] + [("x", c) for c in range(k)]
    N = len(lab)

    def colour(a, b):
        if a[0] == "x" and b[0] == "x":
            return 0
        if a[0] == "x":
            return a[1]
        if b[0] == "x":
            return b[1]
        return 0 if a == b else line_colour[a[1], b[1]]
    M = [[-1 if u == v else colour(lab[u], lab[v]) for v in range(N)] for u in range(N)]
    return M, {c: [] for c in range(k)}


# ---------- verification ----------
def blocks(N, adj):
    num, low, stack, out = {}, {}, [], []

    def dfs(u, parent):
        num[u] = low[u] = len(num) + 1
        for v in adj[u]:
            if v not in num:
                stack.append((u, v))
                dfs(v, u)
                low[u] = min(low[u], low[v])
                if low[v] >= num[u]:
                    b = []
                    while True:
                        e = stack.pop()
                        b.append(e)
                        if e == (u, v):
                            break
                    out.append(b)
            elif v != parent and num[v] < num[u]:
                stack.append((u, v))
                low[u] = min(low[u], num[v])
    for u in range(N):
        if u not in num:
            dfs(u, -1)
    return out


def verify(M, k, m, covers):
    N = len(M)
    for u in range(N):
        for v in range(N):
            require(M[u][v] == M[v][u] and (u == v or 0 <= M[u][v] < k), "bad matrix")
    for c in range(k):
        adj = [[v for v in range(N) if v != u and M[u][v] == c] for u in range(N)]
        bl = blocks(N, adj)
        require(sum(map(len, bl)) == sum(map(len, adj)) // 2, "blocks do not partition the edges")
        for b in bl:
            if len({v for e in b for v in e}) < 2 * m:
                continue
            require(any(len(C) <= m - 1 and all(u in C or v in C for u, v in b) for C in covers[c]),
                    "colour %d has an unexplained block" % c)
    return N


def survey(k, m):
    """Best of the three general lower bounds 6.3.2(d),(e),(f) in the survey DS1.18."""
    best = max((k + 1) * m - (k % 2 == 0), 2 * (k - 1) * (m - 1) + 2)
    p = next(d for d in range(2, k + 1) if k % d == 0)
    q = k
    while q % p == 0:
        q //= p
    if q == 1 and 2 * m >= k + 1:
        best = max(best, k * k + 2 * m - k)
    return best


def main():
    print("Theorem 1: R_k(C_2m) >= 2(k-1)(m-1)+3")
    for k in range(3, 9):
        for m in range(2, 13):
            N = verify(*(lambda r: (r[0], k, m, r[1]))(theorem1(k, m)))
            require(N + 1 == 2 * (k - 1) * (m - 1) + 3, "size")
    print("  verified for 3 <= k <= 8, 2 <= m <= 12")

    print("Theorem 2(a): R_k(C_2m) >= 2(k-1)(m-1)+k+1, plane of order k-1, (k-1) | 2m-2")
    for k in (3, 4, 5, 6, 8, 9, 10):
        done = []
        for m in range(2, 21 if k < 8 else 15):
            if (2 * m - 2) % (k - 1):
                continue
            M, cov = theorem2(k, (2 * m - 2) // (k - 1))
            N = verify(M, k, m, cov)
            require(N + 1 == 2 * (k - 1) * (m - 1) + k + 1, "size")
            done.append("m=%d: %d (survey %d)" % (m, N + 1, survey(k, m)))
        print("  k=%d  " % k + "; ".join(done))

    print("Theorem 2(b): R_k(C_2m) >= 2(k-1)(m-1)+4, k-1 = 4 or 8, 2m-2 = 2 mod k-1")
    for k in (5, 9):
        S = small_set(k - 1, 2, k + 1)
        done = []
        for m in range(3, 15):
            if (2 * m - 2) % (k - 1) != 2 or 2 * m - 2 < k - 1:
                continue
            M, cov = theorem2(k, (2 * m - 4) // (k - 1), S)
            N = verify(M, k, m, cov)
            require(N + 1 == 2 * (k - 1) * (m - 1) + 4, "size")
            done.append("m=%d: %d (survey %d)" % (m, N + 1, survey(k, m)))
        print("  k=%d  " % k + "; ".join(done))

    M, cov = theorem2(4, 2)
    rows = ["".join("-" if x < 0 else str(x) for x in r) for r in M]
    with open(os.path.join(HERE, "..", "results", "K22_four_colours_no_C8.txt")) as f:
        require(f.read().split() == rows, "stored 22-vertex colouring differs")
    require(verify(M, 4, 4, cov) == 22, "22-vertex colouring")
    print("R_4(C_8) >= 23: stored 22-vertex colouring verified")

    # negative controls: the verifier must reject damaged colourings
    for (u, v, c) in ((0, 21, 0), (0, 4, 1)):
        B = [r[:] for r in M]
        if B[u][v] == c:
            c = (c + 1) % 4
        B[u][v] = B[v][u] = c
        try:
            verify(B, 4, 4, cov)
            rejected = False
        except SystemExit:
            rejected = True
        require(rejected, "a damaged colouring was accepted")
        print("  control: edge %d-%d recoloured to %d -> rejected" % (u, v, c))
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        M, _ = theorem2(4, 2)
        with open(os.path.join(HERE, "..", "results", "K22_four_colours_no_C8.txt"), "w", newline="\n") as f:
            f.write("\n".join("".join("-" if x < 0 else str(x) for x in r) for r in M) + "\n")
    else:
        main()
