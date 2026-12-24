#!/usr/bin/env python3
"""Erdos #979, k = 4: targeted (NOT exhaustive) search for integers with many
representations as a sum of four fourth powers of primes.

Heuristic restriction.  For a prime p > 5, p^4 = 1 (mod 240), so every sum of four such
powers is 4 (mod 240).  Modulo 13 and 17 the fourth powers of units form subgroups of
index 4, and the number of ways to write a residue as a sum of four of them is very
uneven: three residues mod 13 and one residue mod 17 carry 44% and 14% of all quadruples.
This program enumerates ONLY the quadruples of primes >= 7 whose sum lies in those
3 x 1 residue classes modulo 221 (about 6% of all quadruples, heuristically about 60% of
the integers with five representations), in value windows, and lists every n in those
classes with at least LIST_MIN such representations.  It proves nothing about other
classes or about minimality: its output is a list of candidates, each of which is then
checked exactly by other means.

Usage:  python search5.py X0 X1 OUT.jsonl [processes] [target_tuples_per_window]
"""
import sys, os, json, time, math
import numpy as np
from enum4 import primes_upto, iroot4, window_bounds

U = np.uint64
G = 16
LIST_MIN = 4
SH = 55
MOD = 221
CHUNK = 200000


def best_residues(l, top):
    cnt = [0] * l
    res = sorted(set(pow(x, 4, l) for x in range(1, l)))
    from itertools import product
    for t in product(res, repeat=4):
        cnt[sum(t) % l] += 1
    order = sorted(range(l), key=lambda r: -cnt[r])
    assert cnt[order[top - 1]] > cnt[order[top]]
    return sorted(order[:top])


def targets():
    a13 = best_residues(13, 3)
    a17 = best_residues(17, 1)
    return sorted(t for t in range(MOD) if t % 13 in a13 and t % 17 in a17)


class Tables:
    def __init__(self, X1):
        assert (X1 // 240) < 2 ** SH
        P = iroot4(X1)
        pr = [p for p in primes_upto(P) if p >= 7]
        w = np.array([p ** 4 for p in pr], dtype=U)
        n = len(pr)
        self.K = [round(g * n / G) for g in range(G + 1)]
        ii, jj = np.triu_indices(n)
        ii = ii.astype(np.int32); jj = jj.astype(np.int32)
        ps = w[ii] + w[jj]
        assert int((ps % U(240)).max()) == 2 and int((ps % U(240)).min()) == 2
        cls = (ps % U(MOD)).astype(np.int64)
        red = (ps - U(2)) // U(240)                    # compressed pair sums
        key = (cls.astype(U) << U(SH)) | red
        self.bands = []
        for g in range(G):
            a, b = self.K[g], self.K[g + 1]
            if a == b:
                continue
            LB = np.sort(key[jj < a])
            m = (jj >= a) & (jj < b)
            o = np.argsort(key[m], kind="stable")
            Es, Ej = key[m][o], jj[m][o]
            m = (ii >= a) & (ii < b)
            o = np.argsort(key[m], kind="stable")      # high pairs ordered by (class, sum)
            Hr, Hc, Hk = red[m][o], cls[m][o], ii[m][o]
            self.bands.append((LB, Es, Ej, Hr, Hc, Hk))
        self.targets = targets()


def gen_window(tab, lo, hi):
    """All compressed sums n' = (n - 4)/240 with lo <= n' < hi in the target classes."""
    lo_u, hi_u = U(lo), U(hi)
    plan = []
    total = 0
    for (LB, Es, Ej, Hr, Hc, Hk) in tab.bands:
        act = Hr < hi_u
        if not act.any():
            continue
        hb = Hr[act]; hc = Hc[act]; hk = Hk[act]
        t1 = hi_u - hb
        t0 = np.where(hb < lo_u, lo_u - hb, U(0))
        for tau in tab.targets:
            # n = 240 n' + 4 must be tau (mod 221): class of low pair sum = tau - class of high
            ucls = ((tau - hc) % MOD).astype(U) << U(SH)
            q0 = ucls | t0
            q1 = ucls | t1
            add = hb - ucls                            # modulo 2^64
            for arr, aj in ((LB, None), (Es, Ej)):
                if arr.size == 0:
                    continue
                st = np.searchsorted(arr, q0, "left")
                ln = np.searchsorted(arr, q1, "left") - st
                sel = ln > 0
                if sel.any():
                    st = st[sel]; ln = ln[sel]
                    n = int(ln.sum())
                    plan.append((arr, aj, st, ln, add[sel], hk[sel], n))
                    total += n
    buf = np.empty(total, dtype=U)
    pos = 0
    for arr, aj, st_all, ln_all, hb_all, hk_all, n_all in plan:
        # expand the runs in cache-sized groups (about CHUNK elements each)
        csum = np.cumsum(ln_all)
        cuts = np.searchsorted(csum, np.arange(1, max(1, n_all // CHUNK)) * CHUNK, "left") + 1
        cuts = np.unique(np.concatenate(([0], cuts, [ln_all.size])))
        for ca, cb in zip(cuts[:-1].tolist(), cuts[1:].tolist()):
            st = st_all[ca:cb]; ln = ln_all[ca:cb]; hb = hb_all[ca:cb]
            n = int(ln.sum())
            off = np.cumsum(ln) - ln
            d = np.ones(n, dtype=np.int64)
            d[0] = st[0]
            d[off[1:]] = st[1:] - (st[:-1] + ln[:-1] - 1)
            idx = np.cumsum(d, out=d)
            vals = arr[idx]
            e = np.zeros(n, dtype=U)
            e[0] = hb[0]
            e[off[1:]] = hb[1:] - hb[:-1]
            np.cumsum(e, out=e)
            vals += e
            if aj is not None:
                hk = hk_all[ca:cb]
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


def census(buf, lo, hi):
    N = int(buf.size)
    out = {"lo": lo, "hi": hi, "N": N, "c": {}, "list": []}
    if N == 0:
        return out
    assert int(buf[0]) >= lo and int(buf[-1]) < hi
    dup = np.flatnonzero(buf[1:] == buf[:-1])
    uniq, cnt = np.unique(buf[dup], return_counts=True)
    mult = cnt + 1
    for m in sorted(set(mult.tolist())):
        sel = uniq[mult == m]
        out["c"][str(m)] = int(sel.size)
        if m >= LIST_MIN:
            out["list"] += [[int(v) * 240 + 4, int(m)] for v in sel.tolist()]
    return out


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
    X0, X1 = int(float(sys.argv[1])), int(float(sys.argv[2]))
    out = sys.argv[3]
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    target = float(sys.argv[5]) if len(sys.argv) > 5 else 1.5e8
    b = window_bounds(X0, X1, target / 0.0626)
    b = [x // 240 for x in b]                           # windows in compressed units
    done = set()
    if os.path.exists(out):
        for line in open(out):
            if line.strip():
                done.add(json.loads(line)["lo"])
    jobs = [(i, b[i], b[i + 1]) for i in range(len(b) - 1) if b[i] not in done]
    print(f"targets mod {MOD}: {targets()}; {len(b) - 1} windows, {len(jobs)} to do", flush=True)
    if not jobs:
        return
    from multiprocessing import Pool
    t0 = time.time()
    nd = 0
    with Pool(procs, initializer=_init, initargs=(X1,)) as pool, open(out, "a") as f:
        for r in pool.imap_unordered(_work, jobs, chunksize=1):
            f.write(json.dumps(r) + "\n"); f.flush()
            nd += 1
            big = [x for x in r["list"] if x[1] >= 5]
            if big or nd % 10 == 0:
                print(f"[{time.time() - t0:8.0f}s] {nd}/{len(jobs)} win {r['idx']} hi={r['hi'] * 240:.4e} "
                      f"N={r['N']} c={r['c']} FIVE={big} ({r['sec']}s)", flush=True)


if __name__ == "__main__":
    main()
