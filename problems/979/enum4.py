#!/usr/bin/env python3
"""Erdos #979, k = 4: exhaustive census of sums of four fourth powers of primes.

For every integer n in [X0, X1) this program enumerates ALL unordered quadruples of
primes p <= q <= r <= s with p^4 + q^4 + r^4 + s^4 = n, in consecutive value windows,
and records for each window

  N      number of quadruples whose sum lies in the window
  T      sum of all those sums modulo 2^64 (a checksum of the multiset)
  c[m]   number of integers n in the window with exactly m representations (m >= 1)
  S[m]   sum modulo 2^64 of those integers
  list of every n with at least LIST_MIN representations

Method (2+2 split with value windows).  A quadruple i <= j <= k <= l (prime indices)
is the union of a low pair (i, j) and a high pair (k, l) with j <= k.  The prime indices
are cut into G bands.  For a high pair whose k lies in band g, every low pair with
j < K_g is admissible (sorted list LB_g) and the low pairs with j inside the band are
filtered by j <= k (sorted list E_g).  For a window [lo, hi) and a high pair of sum b
the admissible low sums are the slice [lo - b, hi - b) of the sorted list, found by
binary search.  All arithmetic is exact unsigned 64-bit integer arithmetic.

Usage:  python enum4.py X0 X1 OUT.jsonl [processes] [target_tuples_per_window]
The run is resumable: windows already present in OUT.jsonl are skipped.
"""
import sys, os, json, time, math
import numpy as np

U = np.uint64
G = 48
LIST_MIN = 4


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if s[i]]


def iroot4(n):
    r = int(round(n ** 0.25))
    while r ** 4 > n:
        r -= 1
    while (r + 1) ** 4 <= n:
        r += 1
    return r


def window_bounds(X0, X1, target):
    """Deterministic window boundaries: about `target` quadruples per window."""
    b = [X0]
    while b[-1] < X1:
        x = max(b[-1], 10 ** 9)
        dens = 0.0281 / (math.log(x) / 4 - 0.5) ** 4
        w = int(target / dens)
        b.append(min(X1, b[-1] + w))
    return b


class Tables:
    def __init__(self, X1):
        P = iroot4(X1)                     # a prime > P has p^4 > X1: never needed
        pr = primes_upto(P)
        assert 4 * P ** 4 < 2 ** 64
        self.w = np.array([p ** 4 for p in pr], dtype=U)
        w = self.w
        n = len(pr)
        self.K = [round(g * n / G) for g in range(G + 1)]
        ii, jj = np.triu_indices(n)        # all pairs i <= j
        ii = ii.astype(np.int32); jj = jj.astype(np.int32)
        ps = w[ii] + w[jj]
        self.bands = []
        for g in range(G):
            a, b = self.K[g], self.K[g + 1]
            if a == b:
                continue
            LB = np.sort(ps[jj < a])                       # low pairs, j below the band
            m = (jj >= a) & (jj < b)                       # low pairs, j inside the band
            o = np.argsort(ps[m], kind="stable")
            Es, Ej = ps[m][o], jj[m][o]
            m = (ii >= a) & (ii < b)                       # high pairs, k inside the band
            o = np.argsort(ps[m], kind="stable")
            Hs, Hk = ps[m][o], ii[m][o]
            maxlow = int(2 * int(w[b - 1]))
            self.bands.append((LB, Es, Ej, Hs, Hk, maxlow))


def census(buf, lo, hi):
    """buf: sorted uint64 array of all sums in [lo, hi)."""
    N = int(buf.size)
    T = int(buf.sum(dtype=U)) if N else 0
    out = {"lo": lo, "hi": hi, "N": N, "T": T, "c": {}, "S": {}, "list": []}
    if N == 0:
        return out
    assert int(buf[0]) >= lo and int(buf[-1]) < hi
    dup = np.flatnonzero(buf[1:] == buf[:-1])
    vals = buf[dup]
    uniq, cnt = np.unique(vals, return_counts=True)
    mult = cnt + 1
    multi_weighted = 0
    for m in sorted(set(mult.tolist())):
        sel = uniq[mult == m]
        out["c"][str(m)] = int(sel.size)
        s = int(sel.sum(dtype=U))
        out["S"][str(m)] = s
        multi_weighted = (multi_weighted + m * s) % 2 ** 64
        if m >= LIST_MIN:
            out["list"] += [[int(v), int(m)] for v in sel.tolist()]
    out["c"]["1"] = N - int(dup.size) - int(uniq.size)
    out["S"]["1"] = (T - multi_weighted) % 2 ** 64
    return out


def gen_window(tab, lo, hi):
    lo_u, hi_u = U(lo), U(hi)
    plan = []
    total = 0
    for (LB, Es, Ej, Hs, Hk, maxlow) in tab.bands:
        r1 = int(np.searchsorted(Hs, hi_u, "left"))        # need b < hi
        r0 = int(np.searchsorted(Hs, U(lo - maxlow), "left")) if lo > maxlow else 0
        if r1 <= r0:
            continue
        hb = Hs[r0:r1]; hk = Hk[r0:r1]
        t1 = hi_u - hb
        t0 = np.where(hb < lo_u, lo_u - hb, U(0))
        for arr, aj in ((LB, None), (Es, Ej)):
            if arr.size == 0:
                continue
            st = np.searchsorted(arr, t0, "left")
            ln = np.searchsorted(arr, t1, "left") - st
            sel = ln > 0
            if sel.any():
                st = st[sel]; ln = ln[sel]
                n = int(ln.sum())
                plan.append((arr, aj, st, ln, hb[sel], hk[sel], n))
                total += n
    buf = np.empty(total, dtype=U)
    pos = 0
    for arr, aj, st, ln, hb, hk, n in plan:
        # run r occupies positions off[r] .. off[r] + ln[r] - 1 and holds
        # arr[st[r] : st[r] + ln[r]] + hb[r].  The index vector and the repeated
        # high sums are built by one cumulative sum each (differences placed at run starts).
        off = np.cumsum(ln) - ln
        d = np.ones(n, dtype=np.int64)
        d[0] = st[0]
        d[off[1:]] = st[1:] - (st[:-1] + ln[:-1] - 1)
        idx = np.cumsum(d, out=d)
        vals = arr[idx]
        e = np.zeros(n, dtype=U)
        e[0] = hb[0]
        e[off[1:]] = hb[1:] - hb[:-1]                    # modulo 2^64
        np.cumsum(e, out=e)                               # modulo 2^64: exact repeats of hb
        vals += e
        if aj is not None:
            f = np.zeros(n, dtype=np.int32)
            f[0] = hk[0]
            f[off[1:]] = hk[1:] - hk[:-1]
            np.cumsum(f, out=f)
            vals = vals[aj[idx] <= f]
        buf[pos:pos + vals.size] = vals
        pos += vals.size
    buf = buf[:pos]
    buf.sort()
    return buf


_tab = None


def _init(X1):
    global _tab
    _tab = Tables(X1)


def _work(args):
    idx, lo, hi = args
    t = time.time()
    r = census(gen_window(_tab, lo, hi), lo, hi)
    r["idx"] = idx
    r["sec"] = round(time.time() - t, 2)
    return r


def main():
    X0, X1 = int(float(sys.argv[1])) if "e" in sys.argv[1] else int(sys.argv[1]), \
        int(float(sys.argv[2])) if "e" in sys.argv[2] else int(sys.argv[2])
    out = sys.argv[3]
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    target = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0e8
    b = window_bounds(X0, X1, target)
    done = set()
    if os.path.exists(out):
        for line in open(out):
            line = line.strip()
            if line:
                done.add(json.loads(line)["lo"])
    jobs = [(i, b[i], b[i + 1]) for i in range(len(b) - 1) if b[i] not in done]
    print(f"{len(b) - 1} windows, {len(jobs)} to do, {procs} processes", flush=True)
    if not jobs:
        return
    from multiprocessing import Pool
    t0 = time.time()
    nd = 0
    with Pool(procs, initializer=_init, initargs=(X1,)) as pool, open(out, "a") as f:
        for r in pool.imap_unordered(_work, jobs, chunksize=1):
            f.write(json.dumps(r) + "\n"); f.flush()
            nd += 1
            if r["list"] or nd % 20 == 0:
                print(f"[{time.time() - t0:8.0f}s] {nd}/{len(jobs)} win {r['idx']} hi={r['hi']:.4e} "
                      f"N={r['N']} c={r['c']} list={r['list']} ({r['sec']}s)", flush=True)


if __name__ == "__main__":
    main()
