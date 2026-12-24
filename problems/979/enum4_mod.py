#!/usr/bin/env python3
"""Erdos #979, k = 4: second, independent exhaustive census (residue classes).

Counts, for every n < X, the unordered quadruples of primes p <= q <= r <= s with
p^4 + q^4 + r^4 + s^4 = n, and reports the same global statistics as enum4.py
(number of quadruples N, checksum T, number c[m] and checksum S[m] of the integers with
exactly m representations, list of the integers with at least 4 representations).

It shares no code with enum4.py and partitions the work differently:
  * enum4.py cuts the VALUES into consecutive windows and, inside a window, finds the
    admissible low pairs of each high pair by binary search in sorted lists (bands);
  * this program cuts the integers into RESIDUE CLASSES modulo a prime MODULUS.  For a
    target class t, a low pair (i <= j) of class u is combined with every high pair
    (k <= l) of class t - u having k >= j; inside a class the high pairs are ordered
    by k, so those are a suffix of the class.  Sums >= X are discarded, the rest is
    sorted and run-length encoded.

Usage:  python enum4_mod.py X MODULUS OUT.jsonl [processes]
Resumable (one JSON line per residue class).  Aggregate with:  python aggregate.py
"""
import sys, os, json, time
import numpy as np

U64 = np.uint64


def sieve(n):
    flags = np.ones(n + 1, dtype=bool)
    flags[:2] = False
    for d in range(2, int(n ** 0.5) + 1):
        if flags[d]:
            flags[d * d::d] = False
    return np.flatnonzero(flags)


class Setup:
    def __init__(self, X, modulus):
        # every prime in a representation of n < X satisfies p^4 < X
        P = int(X ** 0.25) + 2
        while P ** 4 >= X:
            P -= 1
        primes = sieve(P)
        assert int(primes[-1]) ** 4 < X and 4 * int(primes[-1]) ** 4 < 2 ** 64
        self.X = X
        self.m = modulus
        fourth = np.array([int(p) ** 4 for p in primes], dtype=U64)
        npr = len(primes)
        rows = []
        for i in range(npr):                       # pairs (i, j), i <= j, row by row
            rows.append(np.full(npr - i, i, dtype=np.int32))
        first = np.concatenate(rows)
        second = np.concatenate([np.arange(i, npr, dtype=np.int32) for i in range(npr)])
        total = fourth[first] + fourth[second]
        cls = (total % U64(modulus)).astype(np.int64)
        # low pairs: need (class, larger index j = second, sum)
        self.low_cls, self.low_j, self.low_sum = cls, second.astype(np.int64), total
        # high pairs ordered by (class, smaller index k = first)
        order = np.lexsort((first, cls))
        self.high_sum = total[order]
        hk = first[order].astype(np.int64)
        hc = cls[order]
        self.base = np.searchsorted(hc, np.arange(modulus + 1), "left")
        # below[c, j] = number of high pairs of class c with k < j
        self.below = np.zeros((modulus, npr + 1), dtype=np.int64)
        grid = np.arange(npr + 1)
        for c in range(modulus):
            self.below[c] = np.searchsorted(hk[self.base[c]:self.base[c + 1]], grid, "left")

    def run_class(self, t):
        c = (t - self.low_cls) % self.m
        start = self.base[c] + self.below[c, self.low_j]
        length = self.base[c + 1] - start
        keep = length > 0
        start, length, lsum = start[keep], length[keep], self.low_sum[keep]
        total = int(length.sum())
        res = {"t": t, "N": 0, "T": 0, "c": {}, "S": {}, "list": []}
        if total == 0:
            return res
        shift = start - (np.cumsum(length) - length)
        idx = np.arange(total, dtype=np.int64) + np.repeat(shift, length)
        vals = self.high_sum[idx]
        del idx
        vals = vals + np.repeat(lsum, length)
        vals = vals[vals < U64(self.X)]
        vals.sort()
        n = int(vals.size)
        res["N"] = n
        if n == 0:
            return res
        assert int(vals[0] % U64(self.m)) == t and int(vals[-1] % U64(self.m)) == t
        res["T"] = int(vals.sum(dtype=U64))
        # run-length encoding of the sorted array
        edge = np.flatnonzero(vals[1:] != vals[:-1]) + 1
        starts = np.concatenate(([0], edge))
        runs = np.diff(np.concatenate((starts, [n])))
        heads = vals[starts]
        for mult in range(1, int(runs.max()) + 1):
            pick = heads[runs == mult]
            if pick.size:
                res["c"][str(mult)] = int(pick.size)
                res["S"][str(mult)] = int(pick.sum(dtype=U64))
                if mult >= 4:
                    res["list"] += [[int(v), mult] for v in pick.tolist()]
        return res


_setup = None


def _init(X, modulus):
    global _setup
    _setup = Setup(X, modulus)


def _work(t):
    t0 = time.time()
    r = _setup.run_class(t)
    r["sec"] = round(time.time() - t0, 2)
    return r


def main():
    X = int(float(sys.argv[1])) if "e" in sys.argv[1] else int(sys.argv[1])
    modulus = int(sys.argv[2])
    out = sys.argv[3]
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    done = set()
    if os.path.exists(out):
        for line in open(out):
            if line.strip():
                done.add(json.loads(line)["t"])
    todo = [t for t in range(modulus) if t not in done]
    print(f"X={X} modulus={modulus}: {len(todo)} classes to do", flush=True)
    if not todo:
        return
    from multiprocessing import Pool
    t0 = time.time()
    k = 0
    with Pool(procs, initializer=_init, initargs=(X, modulus)) as pool, open(out, "a") as f:
        for r in pool.imap_unordered(_work, todo, chunksize=1):
            f.write(json.dumps(r) + "\n"); f.flush()
            k += 1
            if k % 25 == 0 or r["list"]:
                print(f"[{time.time() - t0:7.0f}s] {k}/{len(todo)} class {r['t']} N={r['N']} "
                      f"c={r['c']} list={r['list']} ({r['sec']}s)", flush=True)


if __name__ == "__main__":
    main()
