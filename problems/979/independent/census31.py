#!/usr/bin/env python3
"""Independent census of sums of four fourth powers of primes: decomposition 3 + 1.

Written by the independent reviewer WITHOUT reading the author's programs.

A representation n = p^4 + q^4 + r^4 + s^4 with primes p <= q <= r <= s is, in exactly
one way, a triple (p <= q <= r) plus a largest prime s >= r.  All triple sums below X are
tabulated once, sorted, each with the index of its largest prime r.  For a window
[lo, hi) of values and for every prime s, the admissible triples are a contiguous slice
of the table (sum in [lo - s^4, hi - s^4)), filtered by r <= s.  The sums of a window are
sorted and run lengths give the multiplicities.

Reported per window, with the same meaning as in the author's files:
  N    number of quadruples,
  T    sum of all the sums, modulo 2^64,
  c[m] number of integers with exactly m representations,
  S[m] sum of those integers, modulo 2^64,
  list integers with m >= 4.

usage: python census31.py X outfile.jsonl [procs=3] [W=1e12]
"""
import sys, os, json, time, ctypes
import numpy as np
import multiprocessing as mp


def low_priority():
    try:
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x40)  # IDLE_PRIORITY_CLASS
    except Exception:
        try:
            os.nice(19)
        except Exception:
            pass


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    i = 2
    while i * i <= n:
        if sieve[i]:
            sieve[i * i :: i] = bytearray(len(range(i * i, n + 1, i)))
        i += 1
    return [i for i in range(n + 1) if sieve[i]]


def max_base(X):
    """largest integer m with m^4 < X (exact integers)."""
    m = int(round(X ** 0.25)) + 2
    while m ** 4 >= X:
        m -= 1
    return m


def build_tables(X, prefix):
    ps = primes_upto(max_base(X))
    f = np.array([p ** 4 for p in ps], dtype=np.int64)
    n = len(ps)
    Ts, Ks = [], []
    for k in range(n):
        g = f[: k + 1]
        iu, ju = np.triu_indices(k + 1)
        t = g[iu] + g[ju] + f[k]
        # a triple is useful only if triple + s^4 < X for some s >= r
        t = t[t < X - f[k]]
        Ts.append(t)
        Ks.append(np.full(t.shape[0], k, dtype=np.uint16))
    T = np.concatenate(Ts)
    K = np.concatenate(Ks)
    del Ts, Ks
    order = np.argsort(T, kind="stable")
    T = T[order]
    K = K[order]
    np.save(prefix + "_T.npy", T)
    np.save(prefix + "_K.npy", K)
    np.save(prefix + "_f.npy", f)
    return n, T.shape[0]


_G = {}


def _init(prefix):
    low_priority()
    _G["T"] = np.asarray(np.load(prefix + "_T.npy", mmap_mode="r"))
    _G["K"] = np.asarray(np.load(prefix + "_K.npy", mmap_mode="r"))
    _G["f"] = np.load(prefix + "_f.npy")


def window(args):
    lo, hi = args
    T, K, f = _G["T"], _G["K"], _G["f"]
    parts = []
    for si in range(f.shape[0]):
        s4 = int(f[si])
        if s4 >= hi:
            break
        if 4 * s4 < lo:
            continue
        a = 0 if lo - s4 <= 0 else int(np.searchsorted(T, lo - s4, side="left"))
        b = int(np.searchsorted(T, hi - s4, side="left"))
        if b <= a:
            continue
        seg = T[a:b][K[a:b] <= si]
        if seg.shape[0]:
            parts.append(seg + s4)
    res = {"lo": lo, "hi": hi, "N": 0, "T": 0, "c": {}, "S": {}, "list": []}
    if not parts:
        return res
    v = np.concatenate(parts).astype(np.uint64)
    del parts
    assert int(v.min()) >= lo and int(v.max()) < hi
    res["N"] = int(v.shape[0])
    res["T"] = int(v.sum(dtype=np.uint64))
    v.sort()
    starts = np.flatnonzero(np.concatenate(([True], v[1:] != v[:-1])))
    lens = np.diff(np.concatenate((starts, [v.shape[0]])))
    vals = v[starts]
    for m in range(1, int(lens.max()) + 1):
        sel = vals[lens == m]
        if sel.shape[0]:
            res["c"][str(m)] = int(sel.shape[0])
            res["S"][str(m)] = int(sel.sum(dtype=np.uint64))
            if m >= 4:
                res["list"] += [[int(x), m] for x in sel]
    return res


def main():
    X = int(float(sys.argv[1]))
    out = sys.argv[2]
    procs = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    W = int(float(sys.argv[4])) if len(sys.argv) > 4 else 10 ** 12
    low_priority()
    prefix = os.path.splitext(out)[0]
    t0 = time.time()
    n, nt = build_tables(X, prefix)
    print(f"primes {n}, triples {nt}, tables in {time.time()-t0:.1f}s", flush=True)
    jobs = [(lo, min(lo + W, X)) for lo in range(0, X, W)]
    done = 0
    with mp.Pool(procs, initializer=_init, initargs=(prefix,)) as pool, open(out, "w") as fo:
        for r in pool.imap_unordered(window, jobs, chunksize=1):
            fo.write(json.dumps(r) + "\n")
            done += 1
            if done % 50 == 0:
                fo.flush()
                print(f"{done}/{len(jobs)} windows, {time.time()-t0:.0f}s", flush=True)
    print(f"total {time.time()-t0:.1f}s", flush=True)
    for s in ("_T.npy", "_K.npy", "_f.npy"):
        try:
            os.remove(prefix + s)
        except OSError:
            pass


if __name__ == "__main__":
    main()
