#!/usr/bin/env python3
"""
Independent re-computation for Erdos problem 323.

    f_{k,m}(x) = #{ 1 <= n <= x : n = x_1^k + ... + x_m^k, x_i >= 0 integers }

(zeros are allowed, n = 0 is not counted; with --positive all x_i >= 1).

This program uses a different method from the program under review: no
bitmap and no enumeration of tuples.  It works with *deduplicated, sorted
sets of partial sums* and counts the distinct values of a window by sorting.
Two decompositions are implemented; both are exact, and they are checked
against each other and against a literal brute force by the selftest.
The first revision (split decomposition only) was written and validated
without looking at the program under review; the pivot decomposition and the
reuse of the work arrays were added afterwards, for speed only (the report
REVISION-independiente.md says which results come from which revision).

  split  (default for m <= 4)
      m = a + b with a = m // 2.  A = {sums of a k-th powers}, B = {sums of b
      k-th powers}, both deduplicated and sorted.  Every representable n in a
      window (L, H] is s + t with s in A, t in B; for each s the admissible t
      form one contiguous slice of B (two binary searches).
      Pruning (on by default, off with --noprune): if the m bases are sorted
      and s is the sum of the a smallest powers, t of the b largest, then
      b*s <= a*t and s <= a*n/m, so only such pairs are gathered.  This
      discards redundant pairs only, never a value of n.

  pivot  (default for m >= 5)
      m = a + 1 + b with a = (m - 1) // 2.  For a sorted tuple let c be the
      (a+1)-th base.  Then n = l + c^k + u with
          l in Lower_c = {sums of a k-th powers of bases <= c},
          u in Upper_c = {sums of b k-th powers of bases >= c},
      and conversely every such l + c^k + u is a sum of m k-th powers.  The
      sets Lower_c, Upper_c (deduplicated, sorted) are built once for every c.
      For each pivot c the smaller of the two sets is scanned and the matching
      elements of the other form contiguous slices.  Each sorted tuple arises
      from exactly one (c, l, u), so far fewer pairs are gathered.

In both cases the gathered slices are turned into one array of offsets
n - L - 1, which is sorted; the distinct values are counted per output bin.
Windows whose gathered array would exceed GATHER_CAP are split.

Requirements: Python 3.9+, numpy.  Values are int64 (the largest quantity
formed is below 2^63 for every case used here: x <= 10^13 and b*s <= 4*10^13);
integer roots and powers are computed with Python integers.

Usage
-----
  python revision_independiente_323.py selftest [--ref-exp R] [--procs P]
        literal brute force (all ordered m-tuples) against split, split
        without pruning and pivot for x <= 10^6 (bins of width 1 and 1000),
        random windows below 3*10^6 including forced window splitting, the
        tuple counter against a literal enumeration, and the published
        reference values f_{3,3}, f_{4,4}, f_{4,3} up to 10^R (default R = 9)
        and f_{5,5}(10^6), f_{5,5}(8*10^6).

  python revision_independiente_323.py brute K M X [--positive]
        literal brute force value of f_{K,M}(X).

  python revision_independiente_323.py scan K M --lo X0 --hi X1 --bin BW
            [--chunk CW] [--xmax X] [--procs P] [--out FILE] [--positive]
            [--method auto|split|pivot] [--noprune]
        counts of representable n in every bin (x - BW, x], X0 < x <= X1,
        x a multiple of BW.  Output lines: "x count".

  python revision_independiente_323.py blocks K M --width W --xmax X
            --seed S --n N [--from-block J0] [--list j1,j2,...] ...
        the same for N pseudo-random blocks ((j-1)W, jW] with J0 <= j < X/W
        (random.Random(S).sample(range(J0, X/W), N)), plus the last block.

  python revision_independiente_323.py tuples K M X [--positive]
        exact number of non-decreasing m-tuples 0 <= x_1 <= ... <= x_m with
        x_1^k + ... + x_m^k <= X (the all-zero tuple included; with
        --positive, 1 <= x_1).

  python revision_independiente_323.py compare REFERENCE MINE
        REFERENCE has lines "x f(x)" (cumulative), MINE has lines "x count"
        (per bin).  Every bin of MINE whose two end points occur in REFERENCE
        (or whose left end is 0) is compared; if MINE is contiguous from 0
        the cumulative values are compared as well.

Work is done at low priority (idle class on Windows, or below-normal class
if the environment variable REV323_PRIORITY=below is set; nice 10 elsewhere).
"""
import argparse
import itertools
import os
import random
import sys
import time

import numpy as np

GATHER_CAP = 20_000_000      # max number of gathered pairs per pass


# ----------------------------------------------------------------- utilities
def low_priority():
    try:
        if os.name == "nt":
            import ctypes
            k32 = ctypes.windll.kernel32
            k32.GetCurrentProcess.restype = ctypes.c_void_p
            k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
            below = os.environ.get("REV323_PRIORITY", "idle") == "below"
            k32.SetPriorityClass(k32.GetCurrentProcess(),
                                 0x00004000 if below else 0x00000040)
        else:
            os.nice(10)
    except Exception:
        pass


def iroot(x, k):
    """floor(x ** (1/k)) for Python integers, exact."""
    if x < 0:
        raise ValueError
    r = int(round(x ** (1.0 / k)))
    while r ** k > x:
        r -= 1
    while (r + 1) ** k <= x:
        r += 1
    return r


def powers(k, X, positive=False):
    n = iroot(X, k)
    return np.array([i ** k for i in range(1 if positive else 0, n + 1)],
                    dtype=np.int64)


# ------------------------------------------------------------------ the sets
def sumset(k, j, X, positive=False):
    """sorted array of the distinct sums <= X of j k-th powers."""
    pw = powers(k, X, positive)
    S = np.zeros(1, dtype=np.int64)
    for step in range(j):
        parts = []
        for p in pw.tolist():
            # sums whose largest power is p: the other `step` powers are <= p
            hi = min(X - p, step * p)
            cut = int(np.searchsorted(S, hi, side="right"))
            if cut:
                parts.append(S[:cut] + p)
        S = np.unique(np.concatenate(parts)) if parts else np.zeros(0, np.int64)
    return S


def _chain(pw, j, X, upward):
    """list over c of the sorted distinct sums <= X of j powers taken from
    pw[:c+1] (upward) or from pw[c:] (not upward)."""
    n = len(pw)
    if j == 0:
        return [np.zeros(1, dtype=np.int64)] * n
    prev = _chain(pw, j - 1, X, upward)
    out = [None] * n
    cur = np.zeros(0, dtype=np.int64)
    for c in (range(n) if upward else range(n - 1, -1, -1)):
        t = int(pw[c]) + prev[c]
        cur = np.union1d(cur, t[t <= X])
        out[c] = cur
    return out


def split_sets(k, m, X, positive):
    a = m // 2
    b = m - a
    B = sumset(k, b, X, positive)
    A = B if a == b else sumset(k, a, X, positive)
    return dict(kind="split", A=A, B=B, a=a, b=b)


def pivot_sets(k, m, X, positive):
    a = (m - 1) // 2
    b = m - 1 - a
    pw = powers(k, X, positive)
    n = len(pw)
    npiv = int(np.searchsorted(pw, X // (b + 1), side="right"))  # (b+1)c^k <= X
    lower = _chain(pw, a, X, True)[:npiv]
    upper = _chain(pw, b, X, False)[:npiv]
    sizes = [x.size for x in lower] + [x.size for x in upper]
    off = np.zeros(len(sizes) + 1, dtype=np.int64)
    np.cumsum(sizes, out=off[1:])
    cat = np.concatenate(lower + upper) if sizes else np.zeros(0, np.int64)
    return dict(kind="pivot", pw=pw, cat=cat, loff=off[: npiv + 1],
                uoff=off[npiv:], a=a, b=b, npiv=npiv)


_CACHE = {}


def get_sets(k, m, X, positive=False, method="auto"):
    if method == "auto":
        method = "pivot" if m >= 5 else "split"
    key = (k, m, X, positive, method)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = (pivot_sets if method == "pivot" else split_sets)(
            k, m, X, positive)
    return _CACHE[key]


# ------------------------------------------------------------- window counter
_EMPTY = np.zeros(0, dtype=np.int64)


def _split_slices(S, L, H, prune):
    """keys s and slices of B such that the n in (L, H] are the s + B[slice]."""
    A, B, a, b = S["A"], S["B"], S["a"], S["b"]
    m = a + b
    if prune:
        As = A[: int(np.searchsorted(A, (a * H) // m, side="right"))]
        tmin = -((-b * As) // a)                 # ceil(b*s/a)
        lo_key = np.maximum(L - As, tmin - 1)    # t > lo_key
    else:
        As = A[: int(np.searchsorted(A, H, side="right"))]
        lo_key = L - As
    i0 = np.searchsorted(B, lo_key, side="right")
    i1 = np.searchsorted(B, H - As, side="right")
    lens = i1 - i0
    sel = lens > 0
    return As[sel], i0[sel], lens[sel], B


def _pivot_slices(S, L, H):
    """keys and slices of S['cat'] such that the n in (L, H] are the
    key + cat[slice] (key = c^k + element of the scanned set)."""
    pw, cat, loff, uoff = S["pw"], S["cat"], S["loff"], S["uoff"]
    a, b = S["a"], S["b"]
    pmin, pmax = int(pw[0]), int(pw[-1])
    keys_l, i0_l, len_l = [], [], []
    for c in range(S["npiv"]):
        p = int(pw[c])
        if (b + 1) * p > H:                 # n >= c^k + b*c^k
            break
        if (a + 1) * p + b * pmax <= L:     # n <= a*c^k + c^k + b*pmax
            continue
        l_lo, l_hi = int(loff[c]), int(loff[c + 1])
        u_lo, u_hi = int(uoff[c]), int(uoff[c + 1])
        if l_hi == l_lo or u_hi == u_lo:
            continue
        Lc, Uc = cat[l_lo:l_hi], cat[u_lo:u_hi]
        # l <= H - c^k - b*c^k,  l > L - c^k - max(Uc); same for u
        nl = int(np.searchsorted(Lc, H - (b + 1) * p, side="right"))
        l0 = int(np.searchsorted(Lc, L - p - int(Uc[-1]), side="right"))
        nu = int(np.searchsorted(Uc, H - p - a * pmin, side="right"))
        u0 = int(np.searchsorted(Uc, L - p - int(Lc[-1]), side="right"))
        if nl <= l0 or nu <= u0:
            continue
        if nl - l0 <= nu - u0:
            keys, tgt, base = Lc[l0:nl], Uc, u_lo
        else:
            keys, tgt, base = Uc[u0:nu], Lc, l_lo
        j0 = np.searchsorted(tgt, (L - p) - keys, side="right")
        j1 = np.searchsorted(tgt, (H - p) - keys, side="right")
        ln = j1 - j0
        sel = ln > 0
        if sel.any():
            keys_l.append(keys[sel] + p)
            i0_l.append(j0[sel] + base)
            len_l.append(ln[sel])
    if not keys_l:
        return _EMPTY, _EMPTY, _EMPTY, cat
    return (np.concatenate(keys_l), np.concatenate(i0_l),
            np.concatenate(len_l), cat)


_BUF = {}


def _buffers(total):
    """work arrays reused for every window (no large allocation per window)."""
    size = max(GATHER_CAP, total)
    if _BUF.get("size", 0) < size:
        _BUF.update(size=size, a=np.empty(size, np.int64),
                    b=np.empty(size, np.int64), u=np.empty(size, np.uint32),
                    f=np.empty(size, bool))
    return (_BUF["a"][:total], _BUF["b"][:total], _BUF["u"][:total],
            _BUF["f"][:total])


def _gather_sorted(keys, i0, lens, B, L, width):
    """all offsets n - L - 1 = key + t - L - 1 for key = keys[j], t in the
    slice B[i0[j] : i0[j] + lens[j]] (every lens[j] > 0), sorted, together
    with the flags `first occurrence of a value` and a spare work array."""
    total = int(lens.sum())
    a, b, u, flag = _buffers(total)
    offs = np.cumsum(lens) - lens            # where slice j starts
    # a := index into B of every gathered element (steps of 1 inside a slice)
    a.fill(1)
    d = i0.copy()
    d[1:] -= i0[:-1] + lens[:-1] - 1
    a[offs] = d
    np.cumsum(a, out=a)
    np.take(B, a, out=b, mode="clip")        # indices are valid by construction
    # a := key - (L + 1) of every gathered element (constant inside a slice)
    a.fill(0)
    sv = keys - (L + 1)
    d = sv.copy()
    d[1:] -= sv[:-1]
    a[offs] = d
    np.cumsum(a, out=a)
    b += a
    if width <= 2 ** 32:
        np.copyto(u, b, casting="unsafe")
        v = u
    else:
        v = b
    v.sort()
    flag[0] = True
    np.not_equal(v[1:], v[:-1], out=flag[1:])
    return v, flag, a


def window_counts(S, L, H, binw, prune=True):
    """number of distinct representable n in each bin
    (L + i*binw, L + (i+1)*binw] of the window (L, H]."""
    width = H - L
    nb = width // binw
    assert nb * binw == width and nb >= 1
    if S["kind"] == "pivot":
        keys, i0, lens, B = _pivot_slices(S, L, H)
    else:
        keys, i0, lens, B = _split_slices(S, L, H, prune)
    total = int(lens.sum())
    if total == 0:
        return np.zeros(nb, dtype=np.int64)
    if total > GATHER_CAP and nb > 1:        # split at a bin boundary
        half = (nb // 2) * binw
        return np.concatenate([window_counts(S, L, L + half, binw, prune),
                               window_counts(S, L + half, H, binw, prune)])
    if total > GATHER_CAP and width > 1:     # one large bin: split it in two
        mid = L + width // 2
        return (window_counts(S, L, mid, mid - L, prune)
                + window_counts(S, mid, H, H - mid, prune))
    v, flag, work = _gather_sorted(keys, i0, lens, B, L, width)
    if nb == 1:
        return np.array([int(np.count_nonzero(flag))], dtype=np.int64)
    # distinct values per bin: differences of the running count of the flags
    np.cumsum(flag, out=work)
    bounds = np.arange(1, nb + 1, dtype=np.int64) * binw
    edges = np.searchsorted(v, bounds[:-1].astype(v.dtype), side="left")
    edges = np.append(edges, total)
    upto = np.where(edges > 0, work[np.maximum(edges, 1) - 1], 0)
    return np.diff(upto, prepend=0).astype(np.int64)


def _task(t):
    k, m, X, positive, method, prune, L, H, binw = t
    S = get_sets(k, m, X, positive, method)
    return L, H, window_counts(S, L, H, binw, prune)


def run_windows(k, m, windows, binw, X, positive=False, method="auto",
                prune=True, procs=1, out=None, quiet=False):
    """windows: list of (L, H].  Returns list of (x, count) per bin."""
    tasks = [(k, m, X, positive, method, prune, L, H, binw)
             for (L, H) in windows]
    res = []
    fh = open(out, "w") if out else None
    t0 = time.time()

    def consume(it):
        for n_done, (L, H, c) in enumerate(it, 1):
            for i, v in enumerate(c.tolist()):
                x = L + (i + 1) * binw
                res.append((x, v))
                if fh:
                    fh.write("%d %d\n" % (x, v))
            if fh:
                fh.flush()
            if not quiet and (n_done % 50 == 0 or n_done == len(tasks)):
                print("  [%d,%d] %d/%d windows, %.0f s" %
                      (k, m, n_done, len(tasks), time.time() - t0),
                      file=sys.stderr, flush=True)

    if procs > 1 and len(tasks) > 1:
        import multiprocessing as mp
        with mp.Pool(procs, initializer=low_priority) as pool:
            consume(pool.imap(_task, tasks, chunksize=1))
    else:
        consume(map(_task, tasks))
    if fh:
        fh.close()
    return res


def f_values(k, m, xs, positive=False, method="auto", prune=True):
    """f_{k,m}(x) for a sorted list of x, single process (used by selftest)."""
    out, prev, cum = [], 0, 0
    S = get_sets(k, m, xs[-1], positive, method)
    for x in xs:
        if x > prev:
            cum += int(window_counts(S, prev, x, x - prev, prune)[0])
            prev = x
        out.append(cum)
    return out


# ---------------------------------------------------------------- brute force
def brute_set(k, m, X, positive=False):
    """literal: all ordered m-tuples, set of sums in [1, X]."""
    n = iroot(X, k)
    pw = [i ** k for i in range(1 if positive else 0, n + 1)]
    seen = set()
    for tup in itertools.product(pw, repeat=m):
        s = sum(tup)
        if 1 <= s <= X:
            seen.add(s)
    return seen


def brute_tuples(k, m, X, positive=False):
    n = iroot(X, k)
    pw = [i ** k for i in range(1 if positive else 0, n + 1)]
    return sum(1 for tup in itertools.combinations_with_replacement(pw, m)
               if sum(tup) <= X)


# ------------------------------------------------- non-decreasing tuple count
def _nondec_sums(pw, j, X):
    """sums (with multiplicity) of non-decreasing j-tuples of pw, <= X."""
    if j == 0:
        return np.zeros(1, dtype=np.int64)
    if j == 1:
        return pw[pw <= X]
    parts = []
    for i in range(len(pw)):
        p = int(pw[i])
        if j * p > X:
            break
        parts.append(p + _nondec_sums(pw[i:], j - 1, X - p))
    return np.concatenate(parts) if parts else np.zeros(0, dtype=np.int64)


def count_tuples(k, m, X, positive=False):
    """#{0 <= x_1 <= ... <= x_m : sum x_i^k <= X} (x_1 >= 1 if positive; the
    all-zero tuple is included otherwise), by splitting at c = x_{a+1}:
    the upper b-tuple has minimum exactly c, the lower a-tuple has all
    entries <= c.  Lower sums are sorted and counted by binary search."""
    a = m // 2
    b = m - a
    pw = powers(k, X, positive)
    total = 0
    for c in range(len(pw)):
        p = int(pw[c])
        if b * p > X:
            break
        upper = p + _nondec_sums(pw[c:], b - 1, X - p)      # min exactly c
        lower = np.sort(_nondec_sums(pw[: c + 1], a, X))    # all bases <= c
        total += int(np.searchsorted(lower, X - upper, side="right").sum())
    return total


# ------------------------------------------------------------------- selftest
REF = {
    (3, 3): [6, 28, 173, 1352, 11662, 107875, 1037872, 10172774, 100735175,
             1002634642, 10004986686, 99960910029],
    (4, 4): [4, 21, 96, 540, 4015, 32598, 286420, 2655704, 25516442,
             249526536, 2466393708, 24514906356],
    (4, 3): [3, 14, 48, 194, 949, 4844, 25696, 139392, 771753, 4304867,
             24105213, 135272105, 760015016],
}
PAIRS = [(5, 5), (6, 6), (7, 7), (8, 8), (5, 4), (6, 5), (7, 6), (6, 4),
         (5, 3), (6, 3), (4, 3), (3, 3), (4, 4)]
VARIANTS = [("split", True), ("split", False), ("pivot", True)]


def selftest(ref_exp, procs):
    global GATHER_CAP
    saved_cap = GATHER_CAP
    ok = True
    print("== literal brute force (all ordered tuples) vs split, split "
          "without pruning, pivot; x <= 10^6; bins of width 1 and 1000")
    for (k, m) in PAIRS:
        for positive in (False, True):
            S = np.array(sorted(brute_set(k, m, 10 ** 6, positive)), dtype=np.int64)
            xs = [10 ** r for r in range(1, 7)]
            bf = [int(np.searchsorted(S, x, side="right")) for x in xs]
            bfine = np.bincount((S - 1) // 1000, minlength=1000)
            bone = np.zeros(10 ** 6, dtype=np.int64)
            bone[S - 1] = 1
            good = True
            for method, prune in VARIANTS:
                good &= bf == f_values(k, m, xs, positive, method, prune)
                T = get_sets(k, m, 10 ** 6, positive, method)
                good &= np.array_equal(
                    window_counts(T, 0, 10 ** 6, 1000, prune), bfine)
                good &= np.array_equal(
                    window_counts(T, 0, 10 ** 6, 1, prune), bone)
            ok &= bool(good)
            print("  k=%d m=%d %s: brute %s  %s" %
                  (k, m, "pos" if positive else "nn ", bf,
                   "OK" if good else "MISMATCH"))
    print("== random windows below 3*10^6: brute vs the three variants, each "
          "also with forced window splitting")
    rng = random.Random(323)
    for (k, m) in PAIRS:
        S = np.array(sorted(brute_set(k, m, 3 * 10 ** 6)), dtype=np.int64)
        wins = []
        for _ in range(40):
            L = rng.randrange(0, 3 * 10 ** 6 - 1)
            wins.append((L, rng.randrange(L + 1, 3 * 10 ** 6 + 1)))
        good = True
        for method, prune in VARIANTS:
            T = get_sets(k, m, 3 * 10 ** 6, False, method)
            for (L, H) in wins:
                want = int(np.searchsorted(S, H, "right")
                           - np.searchsorted(S, L, "right"))
                g1 = int(window_counts(T, L, H, H - L, prune)[0])
                GATHER_CAP = 3000             # force the window-splitting paths
                g2 = int(window_counts(T, L, H, H - L, prune)[0])
                GATHER_CAP = saved_cap
                good &= (want == g1 == g2)
        ok &= good
        print("  k=%d m=%d: %s" % (k, m, "OK" if good else "MISMATCH"))
    print("== tuple counter vs literal enumeration")
    for (k, m) in PAIRS:
        for X in (0, 1, 10 ** 3, 10 ** 6, 123456789):
            if (k, m) in ((3, 3), (4, 4)) and X > 10 ** 6:
                continue
            for positive in (False, True):
                c1 = count_tuples(k, m, X, positive)
                c2 = brute_tuples(k, m, X, positive)
                if c1 != c2:
                    ok = False
                    print("  MISMATCH k=%d m=%d X=%d: %d vs %d" % (k, m, X, c1, c2))
    print("  done")
    print("== published reference values, up to 10^%d (split; pivot up to "
          "10^%d)" % (ref_exp, min(ref_exp, 8)))
    for (k, m), ref in REF.items():
        for method in ("split", "pivot"):
            top = min(ref_exp if method == "split" else min(ref_exp, 8), len(ref))
            X = 10 ** top
            step = max(X // 1000, 1)
            res = run_windows(k, m, [(L, L + step) for L in range(0, X, step)],
                              step, X, method=method, procs=procs, quiet=True)
            cum, tot = {}, 0
            for x, c in sorted(res):
                tot += c
                cum[x] = tot
            small = [10 ** r for r in range(1, top + 1) if 10 ** r not in cum]
            sv = dict(zip(small, f_values(k, m, small, False, method)))
            got = [cum.get(10 ** r, sv.get(10 ** r)) for r in range(1, top + 1)]
            good = got == ref[:top]
            ok &= good
            print("  f_{%d,%d}(10^r), r=1..%d, %s: %s" %
                  (k, m, top, method, "OK" if good else "MISMATCH %s" % got))
    for method in ("split", "pivot"):
        T = get_sets(5, 5, 8 * 10 ** 6, False, method)
        v1 = int(window_counts(T, 0, 10 ** 6, 10 ** 6)[0])
        v8 = v1 + int(window_counts(T, 10 ** 6, 8 * 10 ** 6, 7 * 10 ** 6)[0])
        good = (v1, v8) == (11333, 71791)
        ok &= good
        print("  f_{5,5}(10^6) = %d, f_{5,5}(8*10^6) = %d, %s: %s" %
              (v1, v8, method, "OK" if good else "MISMATCH"))
    print("SELFTEST", "PASSED" if ok else "FAILED")
    return ok


# -------------------------------------------------------------------- compare
def read_pairs(path):
    d = {}
    with open(path) as fh:
        for line in fh:
            p = line.split()
            if len(p) >= 2 and p[0].isdigit() and p[1].isdigit():
                d[int(p[0])] = int(p[1])
    return d


def compare(ref_path, mine_path, binw=None):
    ref = read_pairs(ref_path)
    mine = read_pairs(mine_path)
    xs = sorted(mine)
    if not xs:
        print("nothing to compare")
        return False
    gaps = [xs[0]] + [y - x for x, y in zip(xs, xs[1:])]
    if binw is None:        # smallest gap between consecutive x
        binw = min(gaps)
    n_cmp = n_bad = 0
    first_bad = None
    for x in xs:
        lo = x - binw
        if x in ref and (lo in ref or lo == 0):
            want = ref[x] - (ref[lo] if lo else 0)
            n_cmp += 1
            if want != mine[x]:
                n_bad += 1
                if first_bad is None:
                    first_bad = (x, want, mine[x])
    contiguous = xs[0] == binw and all(g == binw for g in gaps)
    n_cum = n_cum_bad = 0
    if contiguous:
        tot = 0
        for x in xs:
            tot += mine[x]
            if x in ref:
                n_cum += 1
                if ref[x] != tot:
                    n_cum_bad += 1
                    if first_bad is None:
                        first_bad = (x, ref[x], tot)
    print("bins of width %d: %d compared, %d differ; cumulative values: %d "
          "compared, %d differ; x from %d to %d%s" %
          (binw, n_cmp, n_bad, n_cum, n_cum_bad, xs[0], xs[-1],
           "" if first_bad is None else
           "; FIRST DIFFERENCE at x=%d: reference %d, mine %d" % first_bad))
    return n_bad == 0 and n_cum_bad == 0 and n_cmp == len(xs)


# ----------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("selftest")
    p.add_argument("--ref-exp", type=int, default=9)
    p.add_argument("--procs", type=int, default=1)
    p = sub.add_parser("brute")
    p.add_argument("k", type=int), p.add_argument("m", type=int)
    p.add_argument("x", type=int), p.add_argument("--positive", action="store_true")
    for name in ("scan", "blocks"):
        p = sub.add_parser(name)
        p.add_argument("k", type=int), p.add_argument("m", type=int)
        p.add_argument("--procs", type=int, default=1)
        p.add_argument("--out")
        p.add_argument("--positive", action="store_true")
        p.add_argument("--method", choices=("auto", "split", "pivot"),
                       default="auto")
        p.add_argument("--noprune", action="store_true")
        if name == "scan":
            p.add_argument("--lo", type=int, default=0)
            p.add_argument("--hi", type=int, required=True)
            p.add_argument("--bin", type=int, required=True)
            p.add_argument("--chunk", type=int)
            p.add_argument("--xmax", type=int)
        else:
            p.add_argument("--width", type=int, required=True)
            p.add_argument("--xmax", type=int, required=True)
            p.add_argument("--seed", type=int, default=323)
            p.add_argument("--n", type=int, default=15)
            p.add_argument("--from-block", type=int, default=1)
            p.add_argument("--list")
    p = sub.add_parser("tuples")
    p.add_argument("k", type=int), p.add_argument("m", type=int)
    p.add_argument("x", type=int), p.add_argument("--positive", action="store_true")
    p = sub.add_parser("compare")
    p.add_argument("reference"), p.add_argument("mine")
    p.add_argument("--bin", type=int)
    args = ap.parse_args()
    low_priority()

    if args.cmd == "selftest":
        sys.exit(0 if selftest(args.ref_exp, args.procs) else 1)
    if args.cmd == "brute":
        print(len(brute_set(args.k, args.m, args.x, args.positive)))
        return
    if args.cmd == "tuples":
        print(count_tuples(args.k, args.m, args.x, args.positive))
        return
    if args.cmd == "compare":
        sys.exit(0 if compare(args.reference, args.mine, args.bin) else 1)
    if args.cmd == "scan":
        chunk = args.chunk or args.bin
        assert chunk % args.bin == 0 and (args.hi - args.lo) % chunk == 0
        windows = [(L, L + chunk) for L in range(args.lo, args.hi, chunk)]
        binw, X = args.bin, (args.xmax or args.hi)
    else:
        nblocks = args.xmax // args.width
        if args.list:
            js = sorted(int(j) for j in args.list.split(","))
        else:
            rng = random.Random(args.seed)
            js = set(rng.sample(range(args.from_block, nblocks), args.n))
            js.add(nblocks)
            js = sorted(js)
        print("blocks:", ",".join(map(str, js)), file=sys.stderr)
        windows = [((j - 1) * args.width, j * args.width) for j in js]
        binw, X = args.width, args.xmax
    res = run_windows(args.k, args.m, windows, binw, X, args.positive,
                      args.method, not args.noprune, args.procs, args.out)
    if not args.out:
        for x, c in res:
            print(x, c)


if __name__ == "__main__":
    main()
