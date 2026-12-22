#!/usr/bin/env python3
"""Generator of certs/covers_r1_1000.txt (not needed by verify_854.py, which only reads the file).

For each 1 <= r <= 1000 it looks for one residue b_p (b_p != 0, r mod p) for every odd prime
p <= p_k, with k = max(3, pi(r-1)+2), such that the classes b_p (mod p) cover 1..r-1.
  * r <= 40: exhaustive depth-first search (also proves that r = 10, k = 6 and r = 16, k = 8
    have no cover; those two rows are then produced one level later, k = 7 and k = 9);
  * r > 40: a min-conflicts local search started from the "centre" assignment b_p = floor(r/2).
The output can differ from the shipped file in the classes chosen (any valid cover will do).

Usage: python find_covers.py out.txt
"""
import random
import sys

sys.setrecursionlimit(100000)


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\0\0"
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


PR = primes_upto(2000)


def k_required(r):
    k = 3
    while PR[k - 2] < r:
        k += 1
    return k


def exact(r, P):
    """exhaustive search; returns a cover (dict) or None if none exists"""
    full = (1 << (r - 1)) - 1
    masks = {}
    for p in P:
        d = {}
        for a in range(1, p):
            if (a - r) % p == 0:
                continue
            mk = 0
            for t in range(a, r, p):
                mk |= 1 << (t - 1)
            d[a] = mk
        masks[p] = d

    def rec(cov, avail):
        unc = full & ~cov
        if not unc:
            return {}
        n_unc = bin(unc).count("1")
        cap = sum(max(bin(mk & unc).count("1") for mk in masks[p].values()) for p in avail)
        if cap < n_unc:
            return None
        best_t = best_c = None
        u = unc
        while u:
            low = u & -u
            t = low.bit_length()
            u ^= low
            cand = [p for p in avail if (t % p) in masks[p]]
            if best_c is None or len(cand) < len(best_c):
                best_t, best_c = t, cand
                if len(cand) <= 1:
                    break
        if not best_c:
            return None
        for p in sorted(best_c, key=lambda p: -bin(masks[p][best_t % p] & unc).count("1")):
            res = rec(cov | masks[p][best_t % p], [q for q in avail if q != p])
            if res is not None:
                res[p] = best_t % p
                return res
        return None

    res = rec(0, list(P))
    if res is None:
        return None
    for p in P:
        res.setdefault(p, next(iter(masks[p])))
    return res


def local_search(r, P, seed, maxit=400000, noise=0.15):
    rng = random.Random(seed)
    allowed = {p: [a for a in range(1, p) if (a - r) % p != 0] for p in P}
    c = r // 2 + rng.randint(-2, 2)
    b = {}
    for p in P:
        a = c % p
        b[p] = a if (a != 0 and (a - r) % p != 0) else rng.choice(allowed[p])
    cnt = [0] * (r + 1)
    for p in P:
        for t in range(b[p], r, p):
            cnt[t] += 1
    unc = set(t for t in range(1, r) if cnt[t] == 0)
    for _ in range(maxit):
        if not unc:
            return b
        t = rng.choice(sorted(unc))
        cands = [p for p in P if t % p != 0 and (t - r) % p != 0]
        if rng.random() < noise:
            p = rng.choice(cands)
        else:
            best = None
            for q in cands:
                gain = sum(1 for s in range(t % q, r, q) if s and cnt[s] == 0)
                gain -= sum(1 for s in range(b[q], r, q) if cnt[s] == 1)
                key = (gain, rng.random())
                if best is None or key > best[0]:
                    best = (key, q)
            p = best[1]
        for s in range(b[p], r, p):
            cnt[s] -= 1
            if cnt[s] == 0:
                unc.add(s)
        b[p] = t % p
        for s in range(b[p], r, p):
            if cnt[s] == 0:
                unc.discard(s)
            cnt[s] += 1
    return None


def find(r, k):
    P = PR[1:k]
    if r <= 40:
        return exact(r, P)
    for seed in range(200):
        res = local_search(r, P, seed)
        if res is not None:
            return res
    raise RuntimeError(f"no cover found for r={r}")


def check(r, k, cover):
    assert sorted(cover) == PR[1:k]
    for p, b in cover.items():
        assert 0 < b < p and (b - r) % p != 0
    for t in range(1, r):
        assert any((t - b) % p == 0 for p, b in cover.items())


if __name__ == "__main__":
    with open(sys.argv[1], "w", newline="\n") as out:
        out.write("# Endpoint-safe covers. Line: r k p:b ...  (one residue b mod p for every odd prime p <= p_k).\n")
        out.write("# k = max(3, pi(r-1)+2), i.e. the least k >= 3 with p_(k-1) >= r, except r=10 (k=7) and r=16 (k=9).\n")
        for r in range(1, 1001):
            k = k_required(r)
            cover = find(r, k)
            if cover is None:
                print(f"no cover exists for r={r} at k={k} (exhaustive); using k={k + 1}")
                k += 1
                cover = find(r, k)
            check(r, k, cover)
            out.write(f"{r} {k} " + " ".join(f"{p}:{b}" for p, b in sorted(cover.items())) + "\n")
    print("done")
