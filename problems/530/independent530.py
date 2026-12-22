#!/usr/bin/env python3
"""Erdos #530: independent exhaustive search (Python standard library, exact integers).

    python independent530.py K N [PROCESSES] [SAMPLE]

Lists all N-element sets of reals x_0 < ... < x_{N-1} with no K-element Sidon subset, up to
translation and scaling.  SAMPLE = q runs only one task out of q (cost estimate, proves nothing).

Written from scratch, not a port of search530.js.  Differences:
 * a state is a list of generators, each an integer sequence 0 = x_0 <= x_1 <= ... <= x_{n-1};
   the sets described are the positive combinations of all the generators;
 * a linear form is ONE Python integer holding its values on all generators in 64-bit signed
   fields, so sums, equality and sign tests are single integer operations;
 * cutting combines every positive with every negative generator (no adjacency test); redundant
   generators are removed afterwards (keep g iff no other generator is tight wherever g is),
   and leaving some in would not affect correctness;
 * the only relations used are x_i + x_l = x_j + x_k with i < j <= k < l: in an ordered set
   these are all the possible nontrivial coincidences;
 * subsets are bit masks, filtered by the masks of the relations that hold;
 * stronger pruning: known non-relations are used in the candidate test, and a candidate v is
   dropped if fewer than N-n-1 other candidates can be larger than v.
"""
import sys, time, random
from math import gcd
from itertools import combinations
from multiprocessing import Pool

W = 64
LIM = 1 << 56
BIAS = [0]
for _r in range(400):
    BIAS.append(BIAS[-1] | (1 << (W * _r + W - 1)))

K = N = 0
stats = {}


def setup(k, n):
    global K, N, stats
    K, N = k, n
    stats = dict(nodes=0, closedA=0, closedC=0, maxabs=0, maxgen=0)


def pack(vals):
    s = 0
    for v in reversed(vals):
        s = (s << W) + v
    return s


def sign(h, B):
    """0 zero, 1 >= 0 not zero, -1 <= 0 not zero, 2 both signs (value on the generators)"""
    if not h:
        return 0
    if (h + B) & B == B:
        return 1
    if (B - h) & B == B:
        return -1
    return 2


def fields(h, r):
    out = []
    half, full = 1 << (W - 1), 1 << W
    for _ in range(r):
        v = h & (full - 1)
        if v >= half:
            v -= full
        out.append(v)
        h = (h - v) >> W
    return out


def primitive(h, r):
    """canonical representative of the form up to a nonzero scalar"""
    f = fields(h, r)
    g = gcd(*f)
    for v in f:
        if v:
            if v < 0:
                g = -g
            break
    return tuple(v // g for v in f)


def cut(gens, h, keep_positive):
    """generators of {h = 0} or {h >= 0} inside the cone; h = values on gens, both signs occur"""
    new = {g for g, v in zip(gens, h) if v == 0 or (keep_positive and v > 0)}
    pos = [(g, v) for g, v in zip(gens, h) if v > 0]
    neg = [(g, -v) for g, v in zip(gens, h) if v < 0]
    for g, v in pos:
        for f, w in neg:
            c = [w * a + v * b for a, b in zip(g, f)]
            d = gcd(*c)
            new.add(tuple([a // d for a in c]))
    new = list(new)
    if len(new) > 2:
        t = []
        for g in new:
            m, prev = 0, None
            for a in g:
                m = m + m + (a == prev)
                prev = a
            t.append(m)
        new = [g for i, g in enumerate(new)
               if not any(j != i and t[j] & t[i] == t[i] for j in range(len(t)))]
    m = max(g[-1] for g in new)
    if m >= LIM // 8:
        raise OverflowError
    if m > stats['maxabs']:
        stats['maxabs'] = m
    if len(new) > stats['maxgen']:
        stats['maxgen'] = len(new)
    return new


def columns(gens):
    return [pack(c) for c in zip(*gens)]


def bits(m):
    return [i for i in range(m.bit_length()) if m >> i & 1]


def relations(X):
    """masks of all relations x_i + x_l = x_j + x_k holding identically"""
    d = {}
    n = len(X)
    for i in range(n):
        for j in range(i, n):
            d.setdefault(X[i] + X[j], []).append((1 << i) | (1 << j))
    return {a | b for l in d.values() if len(l) > 1 for a, b in combinations(l, 2)}


def drop(lst, masks):
    for m in masks:
        if not lst:
            break
        lst = [s for s in lst if s & m != m]
    return lst


def search(state, out, stop=0, tasks=None):
    """state = (gens, T, ex, rel, sub, pend)
    gens: generators; T: indices of the greedy Sidon subset; ex: quadruples (i,j,k,l) with
    x_i + x_l != x_j + x_k known; rel: masks of the identities; sub[j]: masks of the j-subsets
    Sidon at the general point (j < K); pend: the same for j = K."""
    stats['nodes'] += 1
    gens, T, ex, rel, sub, pend = state
    r, n = len(gens), len(gens[0])

    if pend and r == 1:
        stats['closedA'] += 1
        return
    X = columns(gens)
    B = BIAS[r]
    known = {primitive(X[i] + X[l] - X[j] - X[k], r) for i, j, k, l in ex} if r > 1 else ()
    memo = {}

    def open_rel(q):
        """primitive form of the relation q if it can hold somewhere but not identically"""
        o = memo.get(q)
        if o is None:
            i, j, k, l = q
            h = X[i] + X[l] - X[j] - X[k]
            o = False
            if h and (h + B) & B != B and (B - h) & B != B:
                p = primitive(h, r)
                if p not in known:
                    o = p
            memo[q] = o
        return o

    # --- some K-subset still has to be destroyed -------------------------------------------
    if pend:
        best = None
        for S in pend:
            e = bits(S)
            o = {}
            for a, b, c in combinations(e, 3):
                p = open_rel((a, b, b, c))
                if p:
                    o[p] = (a, b, b, c)
            for q in combinations(e, 4):
                p = open_rel(q)
                if p:
                    o[p] = q
            if best is None or len(o) < len(best):
                best = o
                if len(o) < 2:
                    break
        if not best:
            stats['closedA'] += 1
            return
        ex2 = list(ex)
        for p, q in best.items():
            g2 = cut(gens, p, False)
            X2 = columns(g2)
            B2 = BIAS[len(g2)]
            e3, ok = [], True
            for f in ex2:
                s = sign(X2[f[0]] + X2[f[3]] - X2[f[1]] - X2[f[2]], B2)
                if s == 0:
                    ok = False
                    break
                if s == 2:
                    e3.append(f)
            if ok:
                rel2 = relations(X2)
                fresh = rel2 - rel
                search((g2, T, e3, rel2, [drop(l, fresh) for l in sub], drop(pend, fresh)),
                       out, stop, tasks)
            ex2.append(q)
        return

    if n == N:
        out.append(gens)
        return
    if n == stop:
        tasks.append(state)
        return

    # --- next element ------------------------------------------------------------------------
    last = X[-1]
    cand = {}
    for ia in range(1, len(T)):
        for ib in range(ia, len(T)):
            s = X[T[ia]] + X[T[ib]]
            for ic in range(ia):
                v = s - X[T[ic]]
                if v not in cand and v != last and (last - v + B) & B != B:
                    cand[v] = (T[ic], T[ia], T[ib])
    full = len(T) == K - 1
    if full and len(cand) < N - n:
        stats['closedC'] += 1
        return
    sums = {}
    for i in range(n):
        for j in range(i, n):
            sums.setdefault(X[i] + X[j], []).append((1 << i) | (1 << j))
    top = sub[K - 1]
    rigid = top
    if r > 1 and top:
        rigid = []
        for S in top:
            e = bits(S)
            if not (any(open_rel(q) for q in combinations(e, 4)) or
                    any(open_rel((a, b, b, c)) for a, b, c in combinations(e, 3))):
                rigid.append(S)
    good = []
    for v, tri in cand.items():
        z = [(1 << i) | m for i in range(n) for m in sums.get(v + X[i], ())]
        L = drop(rigid, z)
        if r > 1:
            while L:
                e = bits(L[-1])
                hit = 0
                for a, b, c in [(a, b, b) for a, b in combinations(e, 2)] + list(combinations(e, 3)):
                    h = v + X[a] - X[b] - X[c]
                    if (h + B) & B != B and (B - h) & B != B:
                        hit = 1 << a | 1 << b | 1 << c
                        break
                if not hit:
                    break
                L = [s for s in L if s & hit != hit]
        if not L:
            good.append((v, tri, z))
    if full:
        # An element with too few possible successors can still be a LATER element: it is only
        # excluded as the NEXT one, so `good` itself is not reduced.
        need = N - n - 1
        keep = [c for c in good
                if sum(1 for w in good if w[0] != c[0] and (c[0] - w[0] + B) & B != B) >= need]
        if len(good) < N - n:
            stats['closedC'] += 1
            return
    else:
        keep = good

    bit = 1 << n
    for v, (c, a, b), z in keep:
        g2 = [g + (g[a] + g[b] - g[c],) for g in gens]
        h = [g[-1] - g[-2] for g in g2]
        if min(h) < 0:
            g2 = cut(g2, h, True)
        X2 = columns(g2)
        B2 = BIAS[len(g2)]
        e2 = [f for f in ex if sign(X2[f[0]] + X2[f[3]] - X2[f[1]] - X2[f[2]], B2) == 2]
        ns = [sub[0], sub[1] + [bit]]
        for j in range(2, K):
            ns.append(sub[j] + [s | bit for s in drop(sub[j - 1], z)])
        search((g2, T, e2, rel.union(m | bit for m in z), ns,
                [s | bit for s in drop(top, z)]), out, stop, tasks)
    if not full:
        g2 = [g + (g[-1],) for g in gens] + [(0,) * n + (1,)]
        e2 = list(ex)
        for ia in range(1, len(T)):
            for ib in range(ia, len(T)):
                for ic in range(ia):
                    e2.append((T[ic], T[ia], T[ib], n))
        X2 = columns(g2)
        B2 = BIAS[r + 1]
        e2 = [f for f in e2 if sign(X2[f[0]] + X2[f[3]] - X2[f[1]] - X2[f[2]], B2) == 2]
        ns = [sub[0], sub[1] + [bit]] + [sub[j] + [s | bit for s in sub[j - 1]] for j in range(2, K)]
        search((g2, T + (n,), e2, rel, ns, [s | bit for s in top]), out, stop, tasks)


def initial():
    sub = [[] for _ in range(K)]
    sub[1] = [1, 2]
    sub[2] = [3]
    return ([(0, 1)], (0, 1), [], set(), sub, [])


def work(a):
    k, n, st = a
    setup(k, n)
    out = []
    t = time.process_time()
    search(st, out)
    return out, stats, time.process_time() - t


def main():
    k, n = int(sys.argv[1]), int(sys.argv[2])
    procs = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    q = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    t0 = time.time()
    setup(k, n)
    out, tasks = [], []
    if procs == 1 and q == 1:
        search(initial(), out)
        tot, cpu = stats, time.process_time()
    else:
        search(initial(), out, 8, tasks)
        random.Random(530).shuffle(tasks)
        total = len(tasks)
        tasks = tasks[::q]
        print("tasks %d, run %d, nodes above them %d" % (total, len(tasks), stats['nodes']), flush=True)
        tot, cpu = dict(stats), time.process_time()
        with Pool(procs) as pool:
            done = 0
            for o, s, t in pool.imap_unordered(work, [(k, n, x) for x in tasks]):
                out += o
                cpu += t
                done += 1
                for key in tot:
                    tot[key] = max(tot[key], s[key]) if key.startswith('max') else tot[key] + s[key]
                if done % max(1, len(tasks) // 50) == 0:
                    print("%d/%d tasks, %d nodes, %d survivors, %.0f s" %
                          (done, len(tasks), tot['nodes'], len(out), time.time() - t0), flush=True)
    print("K=%d N=%d%s" % (k, n, " SAMPLE 1/%d (not a proof)" % q if q > 1 else ""), tot,
          "cpu %.0f s, wall %.0f s" % (cpu, time.time() - t0))
    print("survivors: %d" % len(out))
    for g in sorted(set(map(tuple, out))):
        print("  " + " | ".join(" ".join(map(str, x)) for x in g))
    prog = [(tuple(range(n)),)]
    print("RESULT:", "none" if not out else
          "only the arithmetic progression" if sorted(set(map(tuple, out))) == prog else "OTHER SETS")


if __name__ == "__main__":
    main()
