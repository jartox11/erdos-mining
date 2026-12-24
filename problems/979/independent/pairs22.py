#!/usr/bin/env python3
"""Independent check of sums of four fourth powers of primes: unordered pair + pair,
with NO ordering constraint between the pairs.

Written by the independent reviewer WITHOUT reading the author's programs.

Let P be the sorted list of all pair sums a^4 + b^4 (primes a <= b).  For a window
[lo, hi) every unordered pair {X, Y} of entries of P (X = Y allowed) with
P[X] + P[Y] in the window is produced.  A quadruple of primes is produced once for every
way of splitting its multiset into two unordered pairs:
    abcd: 3    aabc: 2    aabb: 2    aaab: 1    aaaa: 1
so with  cnt(n) = number of pairs of pairs with sum n  and the quadruples having a
repeated prime enumerated separately (weights 1, 1, 2, 2 for aabc, aabb, aaab, aaaa),
    3 U(n) = cnt(n) + weights(n)          (exact; divisibility by 3 is checked).
No "low pair / high pair" condition is used anywhere.

modes
  certs  multi4.txt out.txt [procs]      all representations of every n of the list
                                         (explicit quadruples, canonical form, set)
  win    windows.json out.jsonl [procs]  exact census of each window [lo, hi)
  count  out.txt procs file.jsonl ...    for every block [lo, hi) of the author's jsonl
                                         files: number of quadruples N and sum of all the
                                         sums T (mod 2^64), WITHOUT generating the sums
                                         (differences of positions and prefix sums), and
                                         comparison with the N and T stored in the file
"""
import sys, os, json, time, ctypes
import numpy as np
import multiprocessing as mp

XMAX = 10 ** 17
CHUNK = int(os.environ.get("PAIRS22_CHUNK", 1 << 40))


def low_priority():
    try:
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x40)
    except Exception:
        try:
            os.nice(19)
        except Exception:
            pass


def primes_upto(n):
    sieve = np.ones(n + 1, dtype=bool)
    sieve[:2] = False
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = False
    return np.flatnonzero(sieve)


def max_base(X):
    m = int(round(X ** 0.25)) + 2
    while m ** 4 >= X:
        m -= 1
    return m


_G = {}


def _init():
    low_priority()
    ps = primes_upto(max_base(XMAX))
    f = np.array([int(p) ** 4 for p in ps], dtype=np.int64)
    n = ps.shape[0]
    iu, ju = np.triu_indices(n)
    P = f[iu] + f[ju]
    keep = P < XMAX
    P, iu, ju = P[keep], iu[keep], ju[keep]
    o = np.argsort(P, kind="stable")
    _G.update(ps=ps, f=f, P=P[o], I=iu[o].astype(np.int32), J=ju[o].astype(np.int32))


def ss_desc(P, B, step=4096):
    """np.searchsorted(P, B - P, 'left'), using that the queries are monotone: every
    block of consecutive queries is searched only in the stretch of P it can fall in."""
    n = P.shape[0]
    out = np.empty(n, dtype=np.int64)
    for i in range(0, n, step):
        q = B - P[i : i + step]                       # non-increasing
        hi_i = int(np.searchsorted(P, q[0], side="left"))
        lo_i = int(np.searchsorted(P, q[-1], side="left"))
        out[i : i + step] = lo_i + np.searchsorted(P[lo_i:hi_i], q, side="left")
    return out


def repeated(lo, hi):
    """quadruples (a, a, b, c), b <= c, with sum in [lo, hi): positions y of the pair (b, c)
    in P, index of a, and doubled weights 2, 1, 4, 4 for aabc, aabb, aaab, aaaa (aabb is
    met twice, once from each side)."""
    P, I, J, f = _G["P"], _G["I"], _G["J"], _G["f"]
    d = 2 * f
    a0 = np.searchsorted(P, lo - d, side="left")
    e0 = np.searchsorted(P, hi - d, side="left")
    ln = e0 - a0
    tot = int(ln.sum())
    offs = np.cumsum(ln) - ln
    y = np.arange(tot, dtype=np.int64) + np.repeat(a0 - offs, ln)
    ai = np.repeat(np.arange(f.shape[0]), ln)
    bi, ci = I[y], J[y]
    w = np.where(bi == ci, np.where(bi == ai, 4, 1), np.where((bi == ai) | (ci == ai), 4, 2))
    return y, ai, w


def pair_pairs(lo, hi):
    """all (x, y), x <= y positions in P, with lo <= P[x] + P[y] < hi."""
    P = _G["P"]
    n = P.shape[0]
    a = ss_desc(P, lo)
    b = ss_desc(P, hi)
    a = np.maximum(a, np.arange(n))
    lens = np.maximum(b - a, 0)
    nz = np.flatnonzero(lens)
    ln = lens[nz]
    total = int(ln.sum())
    offs = np.cumsum(ln) - ln
    y = np.arange(total, dtype=np.int64) + np.repeat(a[nz] - offs, ln)
    return nz, ln, y


def reps(n):
    """set of all sorted prime quadruples with sum of fourth powers n (explicit)."""
    P, I, J, ps = _G["P"], _G["I"], _G["J"], _G["ps"]
    nz, ln, y = pair_pairs(n, n + 1)
    x = np.repeat(nz, ln)
    out = set()
    for xx, yy in zip(x.tolist(), y.tolist()):
        q = tuple(sorted(int(ps[t]) for t in (I[xx], J[xx], I[yy], J[yy])))
        assert sum(p ** 4 for p in q) == n
        out.add(q)
    return out


def census_chunk(args):
    lo, hi = args
    P, I, J, f = _G["P"], _G["I"], _G["J"], _G["f"]
    nz, ln, y = pair_pairs(lo, hi)
    sums = (np.repeat(P[nz], ln) + P[y]).astype(np.uint64)
    del y
    res = {"lo": lo, "hi": hi, "N": 0, "T": 0, "c": {}, "S": {}, "list": [], "list3": []}
    if sums.shape[0] == 0:
        return res
    sums.sort()
    starts = np.flatnonzero(np.concatenate(([True], sums[1:] != sums[:-1])))
    cnt = np.diff(np.concatenate((starts, [sums.shape[0]])))
    vals = sums[starts]
    del sums
    U6 = 2 * cnt
    y, ai, rw = repeated(lo, hi)
    if y.shape[0]:
        rs = (P[y] + 2 * f[ai]).astype(np.uint64)
        pos = np.searchsorted(vals, rs)
        assert (vals[pos] == rs).all()
        np.add.at(U6, pos, rw)
    assert (U6 % 6 == 0).all(), "weight identity violated"
    U = U6 // 6
    assert int(vals[0]) >= lo and int(vals[-1]) < hi
    res["N"] = int(U.sum())
    res["T"] = int((vals * U.astype(np.uint64)).sum(dtype=np.uint64))
    for m in range(1, int(U.max()) + 1):
        sel = vals[U == m]
        if sel.shape[0]:
            res["c"][str(m)] = int(sel.shape[0])
            res["S"][str(m)] = int(sel.sum(dtype=np.uint64))
            if m >= 4:
                res["list"] += [[int(v), m] for v in sel]
            if m == 3:
                res["list3"] = [int(v) for v in sel]
    return res


def count_blocks(blocks):
    """exact N and T of consecutive blocks by counting only (no enumeration of sums)."""
    P, I, J, f = _G["P"], _G["I"], _G["J"], _G["f"]
    n = P.shape[0]
    ar = np.arange(n)
    SH = 28
    Ph, Pl = P >> SH, P & ((1 << SH) - 1)
    prefH = np.concatenate(([0], np.cumsum(Ph)))
    prefL = np.concatenate(([0], np.cumsum(Pl)))
    out = []
    prev_B, prev_b = None, None
    for lo, hi in blocks:
        b0 = prev_b if prev_B == lo else ss_desc(P, lo)
        b1 = ss_desc(P, hi)
        prev_B, prev_b = hi, b1
        a = np.maximum(b0, ar)
        lens = b1 - a
        ok = lens > 0
        lens, aa, bb = lens[ok], a[ok], b1[ok]
        C = int(lens.sum())
        th = int((lens * Ph[ok]).sum()) + int((prefH[bb] - prefH[aa]).sum())
        tl = int((lens * Pl[ok]).sum()) + int((prefL[bb] - prefL[aa]).sum())
        TC = (th << SH) + tl
        y, ai, w = repeated(lo, hi)
        D2 = int(w.sum())
        per_a = np.bincount(ai, weights=w, minlength=f.shape[0]).astype(np.int64)
        TD = (int((w * Ph[y]).sum()) << SH) + int((w * Pl[y]).sum()) \
            + sum(int(c) * 2 * int(v) for c, v in zip(per_a, f) if c)
        assert (2 * C + D2) % 6 == 0 and (2 * TC + TD) % 6 == 0, "weight identity violated"
        out.append((lo, hi, (2 * C + D2) // 6, ((2 * TC + TD) // 6) % (1 << 64)))
    return out


def cert_one(line):
    t = line.split(None, 2)
    n, m = int(t[0]), int(t[1])
    listed = [tuple(int(z) for z in q.split()) for q in t[2].split(";")]
    mine = reps(n)
    ok_fmt = all(list(q) == sorted(q) and len(q) == 4 for q in listed)
    ok_sum = all(sum(p ** 4 for p in q) == n for q in listed)
    return n, m, len(mine), set(listed) == mine and len(listed) == len(set(listed)), ok_fmt, ok_sum


def main():
    mode = sys.argv[1]
    low_priority()
    M = 1 << 64
    if mode == "certs":
        lines = [l.strip() for l in open(sys.argv[2]) if l.strip()]
        procs = int(sys.argv[4]) if len(sys.argv) > 4 else 3
        t0 = time.time()
        with mp.Pool(procs, initializer=_init) as pool:
            rows = pool.map(cert_one, lines, chunksize=8)
        ns = [r[0] for r in rows]
        bad = [r for r in rows if not (r[1] == 4 and r[2] == 4 and r[3] and r[4] and r[5])]
        with open(sys.argv[3], "w") as fo:
            fo.write(f"lines {len(rows)}\n")
            fo.write(f"strictly increasing (sorted, no repeats): {all(a < b for a, b in zip(ns, ns[1:]))}\n")
            fo.write(f"all below 10^17: {all(n < XMAX for n in ns)}\n")
            fo.write(f"lines failing (m = 4, exactly 4 representations found, same set of quadruples, format, sums): {len(bad)}\n")
            for r in bad:
                fo.write(repr(r) + "\n")
            fo.write(f"seconds {time.time()-t0:.0f}\n")
        print(open(sys.argv[3]).read())
    elif mode == "count":
        procs = int(sys.argv[3])
        rows = []
        for fn in sys.argv[4:]:
            rows += [json.loads(l) for l in open(fn) if l.strip()]
        rows.sort(key=lambda r: r["lo"])
        blocks = [(r["lo"], r["hi"]) for r in rows]
        per = (len(blocks) + 4 * procs - 1) // (4 * procs)
        groups = [blocks[i : i + per] for i in range(0, len(blocks), per)]
        t0 = time.time()
        with mp.Pool(procs, initializer=_init) as pool:
            res = [x for g in pool.map(count_blocks, groups, chunksize=1) for x in g]
        bad = 0
        Ntot = 0
        with open(sys.argv[2], "w") as fo:
            for r, (lo, hi, N, T) in zip(rows, res):
                assert (lo, hi) == (r["lo"], r["hi"])
                ok = N == r["N"] and T == r["T"]
                bad += not ok
                Ntot += N
                fo.write(f"{lo} {hi} {N} {T} {'OK' if ok else 'DIFF author N=%d T=%d' % (r['N'], r['T'])}\n")
            contiguous = all(a[1] == b[0] for a, b in zip(blocks, blocks[1:]))
            fo.write(f"# blocks {len(blocks)}  range [{blocks[0][0]}, {blocks[-1][1]})  contiguous {contiguous}  "
                     f"quadruples {Ntot}  blocks differing from the author's N or T: {bad}  "
                     f"seconds {time.time()-t0:.0f}\n")
        print(open(sys.argv[2]).read().splitlines()[-1])
    elif mode == "win":
        wins = json.load(open(sys.argv[2]))
        procs = int(sys.argv[4]) if len(sys.argv) > 4 else 3
        t0 = time.time()
        jobs = []
        for wi, (lo, hi) in enumerate(wins):
            for c in range(lo, hi, CHUNK):
                jobs.append((c, min(c + CHUNK, hi)))
        agg = {}
        with mp.Pool(procs, initializer=_init) as pool:
            for r in pool.imap_unordered(census_chunk, jobs, chunksize=1):
                for wi, (lo, hi) in enumerate(wins):
                    if lo <= r["lo"] < hi:
                        break
                g = agg.setdefault(wi, {"lo": lo, "hi": hi, "N": 0, "T": 0, "c": {}, "S": {},
                                        "list": [], "list3": []})
                g["N"] += r["N"]
                g["T"] = (g["T"] + r["T"]) % M
                for m, v in r["c"].items():
                    g["c"][m] = g["c"].get(m, 0) + v
                for m, v in r["S"].items():
                    g["S"][m] = (g["S"].get(m, 0) + v) % M
                g["list"] += r["list"]
                g["list3"] += r["list3"]
        with open(sys.argv[3], "w") as fo:
            for wi in sorted(agg):
                g = agg[wi]
                g["list"].sort()
                g["list3"].sort()
                g["c"] = dict(sorted(g["c"].items()))
                g["S"] = dict(sorted(g["S"].items()))
                fo.write(json.dumps(g) + "\n")
        print(f"{len(wins)} windows, {len(jobs)} chunks, {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
