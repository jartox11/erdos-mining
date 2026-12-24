#!/usr/bin/env python3
"""
Numerical check of the GPU tables of Erdos problem 323 (files g13_*, g14_*,
ghi_*, and later g15_*) against the independent program
revision_independiente_323.py, which must be in the same folder.

    f_{k,m}(x) = #{ 1 <= n <= x : n = x_1^k + ... + x_m^k, x_i >= 0 integers }

This helper was written WITHOUT reading the GPU sources.  It only reads the
result files (lines "x f(x)", a header "# k=.. m=.. mode=.. X=.." and a
trailer "# tuples visited ... = T ; total f(X) = F") and recomputes numbers
with the functions of the independent program (sorted sets of partial sums,
no bitmap, no enumeration of tuples) plus, for `xcheck`, a third counter
written here that uses exact Python integers only.

Commands
--------
  consistency [--results DIR] [--prefix g13_,g14_,ghi_,g15_]
      for every file DIR/<prefix>*.txt: x runs over exactly the multiples of
      the step up to X, f is non-decreasing with increments <= step, the last
      line equals the trailer; then the file is compared at every common x
      with every other table of the same (k, m, mode) in DIR.

  check FILE [--from-x X0] [--to-x X1] [--n N --seed S] [--list j1,j2,..]
             [--procs P] [--method auto|split|pivot] [--noprune]
             [--sub D] [--cap C] [--mine OUT] [--base-from TRUSTED]
             [--no-tuples] [--no-cross] [--only-done]
      1. internal consistency of FILE and agreement with the other tables of
         the same (k, m, mode) in the same folder (as in `consistency`);
      2. block counts: block j is ((j-1)*step, j*step], step = distance of
         two lines of FILE.  Without --n every block with X0 < j*step <= X1
         is recomputed; with --n N the blocks are
             random.Random(S).sample(range(X0/step + 1, X1/step), N)
         plus the last block X1/step.  Every block is recomputed with the
         independent program (in D sub-windows, default: the least D with
         step/D <= 2^32) and compared with the difference of two lines of
         FILE.  The recomputed counts are appended to OUT ("x count"); a
         later call with the same OUT resumes and does not redo those blocks;
      3. if the recomputed blocks are contiguous from X0 and X0 = 0 or
         --base-from gives a trusted table containing X0, the cumulative
         values are compared too;
      4. the trailer T (number of non-decreasing tuples with sum in [1, X])
         is recomputed with the exact tuple counter of the independent
         program.
      If FILE is incomplete (run still in progress) the blocks are taken up
      to its last line unless --to-x is given.
      Exit status 0 only if nothing differs.  With --only-done nothing is
      computed: the blocks already present in OUT are compared.

  borders FILE [--from-x X0] [--procs P] [--out OUT]
      sensitivity of the block comparison to an off-by-one at a block
      border: for every border x = j*step with X0 <= x < X it is decided
      whether x and x + 1 are representable (split decomposition of the
      independent program, windows (x-1, x+1] with bins of width 1), and for
      x = X whether X is representable.

  xcheck K M --x X --width W [--xmax XMAX] [--no-python]
      the count of representable n in (X - W, X] computed three times: pivot
      and split decomposition of the independent program (numpy int64, sets
      built up to XMAX) and a counter of this file that uses Python integers
      only (no fixed-width arithmetic).  Used to rule out a 64-bit problem
      near 10^15.

  tuples FILE [FILE ...]
      recompute only the trailer T of the given files.

All work runs at idle priority (the independent program lowers the priority
of every worker).  Python 3.9+, numpy.
"""
import argparse
import bisect
import glob
import os
import random
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revision_independiente_323 as rev  # noqa: E402


# ------------------------------------------------------------ reading tables
class Table:
    pass


def read_table(path):
    t = Table()
    t.path = path
    t.name = os.path.basename(path)
    t.k = t.m = t.mode = t.X = t.T = t.F = None
    t.xs, t.fs, t.bad_lines, t.n_trailers = [], [], 0, 0
    with open(path) as fh:
        for line in fh:
            if line.startswith("#"):
                h = re.search(r"k=(\d+) m=(\d+) mode=(\d+) X=(\d+)", line)
                if h and t.k is None:
                    t.k, t.m, t.mode, t.X = map(int, h.groups())
                tr = re.search(r"tuples visited[^=]*= (\d+) ; total f\(X\) = (\d+)",
                               line)
                if tr:
                    t.T, t.F = int(tr.group(1)), int(tr.group(2))
                    t.n_trailers += 1
                continue
            p = line.split()
            if len(p) == 2 and p[0].isdigit() and p[1].isdigit():
                t.xs.append(int(p[0]))
                t.fs.append(int(p[1]))
            elif p:
                t.bad_lines += 1
    t.step = t.xs[0] if t.xs else None
    t.f = dict(zip(t.xs, t.fs))
    return t


def internal_problems(t):
    """list of problems (strings) found in one table; empty if consistent."""
    bad = []
    if t.k is None:
        bad.append("no header")
    if t.T is None or t.n_trailers != 1:
        bad.append("trailer missing or repeated (%d)" % t.n_trailers)
    if t.bad_lines:
        bad.append("%d malformed lines" % t.bad_lines)
    if not t.xs:
        return bad + ["no data lines"]
    step = t.step
    if t.X is not None and (t.X % step or len(t.xs) != t.X // step):
        bad.append("number of lines %d is not X/step = %s" %
                   (len(t.xs), t.X / step))
    for i, x in enumerate(t.xs):
        if x != (i + 1) * step:
            bad.append("line %d: x = %d, expected %d" % (i + 1, x, (i + 1) * step))
            break
    prev = 0
    n_dec = n_big = 0
    first = None
    for x, f in zip(t.xs, t.fs):
        d = f - prev
        if d < 0:
            n_dec += 1
            first = first or (x, prev, f)
        if d > step:
            n_big += 1
            first = first or (x, prev, f)
        prev = f
    if n_dec:
        bad.append("f decreases at %d lines" % n_dec)
    if n_big:
        bad.append("increment > step at %d lines" % n_big)
    if first:
        bad.append("first such line x=%d: previous f=%d, f=%d" % first)
    if t.X is not None and t.xs[-1] != t.X:
        bad.append("last x %d is not X %d" % (t.xs[-1], t.X))
    if t.F is not None and t.fs[-1] != t.F:
        bad.append("last line f=%d differs from trailer F=%d" % (t.fs[-1], t.F))
    return bad


def cross_compare(t, others):
    """compare t with every table of the same (k, m, mode); returns
    (number of differing x in total, list of report lines)."""
    lines, n_bad_total = [], 0
    for o in others:
        if o.path == t.path or (o.k, o.m, o.mode) != (t.k, t.m, t.mode):
            continue
        common = [x for x in t.xs if x in o.f]
        diff = [(x, t.f[x], o.f[x]) for x in common if t.f[x] != o.f[x]]
        n_bad_total += len(diff)
        msg = "  %s vs %s: %d common x (%s .. %s), %d differ" % (
            t.name, o.name, len(common),
            common[0] if common else "-", common[-1] if common else "-",
            len(diff))
        if diff:
            msg += "; FIRST x=%d: %s has %d, %s has %d" % (
                diff[0][0], t.name, diff[0][1], o.name, diff[0][2])
        if o.X == t.X and None not in (o.T, t.T):
            if o.T == t.T:
                msg += "; trailers T equal (%d)" % t.T
            else:
                msg += "; TRAILERS T DIFFER: %d vs %d" % (t.T, o.T)
                n_bad_total += 1
        lines.append(msg)
    return n_bad_total, lines


def load_dir(d):
    return [read_table(p) for p in sorted(glob.glob(os.path.join(d, "*.txt")))]


def cmd_consistency(args):
    tabs = [t for t in load_dir(args.results) if t.k is not None]
    prefixes = tuple(args.prefix.split(","))
    ok = True
    n_files = 0
    for t in tabs:
        if not t.name.startswith(prefixes):
            continue
        n_files += 1
        bad = internal_problems(t)
        print("%s: k=%d m=%d mode=%d X=%d step=%d lines=%d f(X)=%d T=%s : %s" % (
            t.name, t.k, t.m, t.mode, t.X, t.step, len(t.xs), t.fs[-1], t.T,
            "internally consistent" if not bad else "PROBLEMS: " + "; ".join(bad)))
        nb, lines = cross_compare(t, tabs)
        print("\n".join(lines) if lines else "  (no other table of this (k,m,mode))")
        ok &= not bad and nb == 0
    print("consistency: %d files, %s" % (n_files, "ALL OK" if ok else "PROBLEMS FOUND"))
    return ok


# ------------------------------------------------------------- block counts
def _init_worker(cap):
    rev.low_priority()
    if cap:
        rev.GATHER_CAP = cap


def _read_mine(path):
    d = {}
    if path and os.path.exists(path):
        with open(path) as fh:
            for line in fh:
                p = line.split()
                if len(p) == 2 and p[0].isdigit() and p[1].isdigit():
                    d[int(p[0])] = int(p[1])
    return d


def recompute_blocks(k, m, X, positive, js, step, sub, method, prune, procs,
                     cap, mine_path, label):
    """counts of representable n in ((j-1)*step, j*step] for j in js, with
    the independent program; returns dict x -> count."""
    mine = _read_mine(mine_path)
    todo = [j for j in js if j * step not in mine]
    if mine_path and len(todo) < len(js):
        print("  resuming: %d of %d blocks already in %s" %
              (len(js) - len(todo), len(js), os.path.basename(mine_path)),
              file=sys.stderr)
    if not todo:
        return {j * step: mine[j * step] for j in js}
    w = step // sub
    assert w * sub == step
    tasks = []
    for j in todo:
        L0 = (j - 1) * step
        for i in range(sub):
            tasks.append((k, m, X, positive, method, prune,
                          L0 + i * w, L0 + (i + 1) * w, w))
    fh = open(mine_path, "a") if mine_path else None
    t0 = time.time()

    def consume(it):
        acc, n_sub, n_done = 0, 0, 0
        for (L, H, c) in it:
            acc += int(c.sum())
            n_sub += 1
            if n_sub == sub:
                x = H
                mine[x] = acc
                if fh:
                    fh.write("%d %d\n" % (x, acc))
                    fh.flush()
                acc, n_sub = 0, 0
                n_done += 1
                if n_done % 100 == 0 or n_done == len(todo):
                    print("  %s: %d/%d blocks, %.0f s" %
                          (label, n_done, len(todo), time.time() - t0),
                          file=sys.stderr, flush=True)

    if procs > 1 and len(tasks) > 1:
        import multiprocessing as mp
        with mp.Pool(procs, initializer=_init_worker, initargs=(cap,)) as pool:
            consume(pool.imap(rev._task, tasks, chunksize=1))
    else:
        _init_worker(cap)
        consume(map(rev._task, tasks))
    if fh:
        fh.close()
    return {j * step: mine[j * step] for j in js}


def cmd_check(args):
    t = read_table(args.file)
    ok = True
    print("== %s: k=%d m=%d mode=%d X=%d step=%d, %d lines, f(X)=%d, T=%s" % (
        t.name, t.k, t.m, t.mode, t.X, t.step, len(t.xs), t.fs[-1], t.T))
    bad = internal_problems(t)
    print("internal consistency:", "OK" if not bad else "PROBLEMS: " + "; ".join(bad))
    ok &= not bad
    if not args.no_cross:
        nb, lines = cross_compare(t, [o for o in load_dir(os.path.dirname(
            os.path.abspath(args.file))) if o.k is not None])
        print("\n".join(lines) if lines else "  (no other table of this (k,m,mode))")
        ok &= nb == 0
    step, X = t.step, t.X
    positive = t.mode == 1
    x0 = args.from_x
    x1 = args.to_x if args.to_x else t.xs[-1]
    if x1 != X:
        print("NOTE: blocks are taken up to x = %d only (X = %d)" % (x1, X))
    assert x0 % step == 0 and x1 % step == 0 and 0 <= x0 < x1 <= t.xs[-1]
    j0, j1 = x0 // step + 1, x1 // step
    if args.list:
        js = sorted(int(j) for j in args.list.split(","))
        how = "listed blocks"
    elif args.n:
        rng = random.Random(args.seed)
        js = set(rng.sample(range(j0, j1), args.n))
        js.add(j1)
        js = sorted(js)
        how = ("random.Random(%d).sample(range(%d, %d), %d) plus block %d" %
               (args.seed, j0, j1, args.n, j1))
    else:
        js = list(range(j0, j1 + 1))
        how = "all blocks %d..%d" % (j0, j1)
    if args.only_done:              # no computation: what OUT already holds
        have = _read_mine(args.mine)
        js = [j for j in js if j * step in have]
        how += ", restricted to the %d blocks already in %s" % (
            len(js), os.path.basename(args.mine))
        if not js:
            print("nothing to compare")
            return False
    sub = args.sub
    if not sub:
        sub = 1
        while step % sub or step // sub > 2 ** 32:
            sub += 1
    method = args.method
    print("blocks of width %d: %s; method %s%s, %d sub-windows per block, "
          "%d processes" % (step, how, method, " (unpruned)" if args.noprune else "",
                            sub, args.procs))
    t0 = time.time()
    mine = recompute_blocks(t.k, t.m, X, positive, js, step, sub, method,
                            not args.noprune, args.procs, args.cap, args.mine,
                            "(%d,%d)" % (t.k, t.m))
    diffs = []
    for j in js:
        x = j * step
        want = t.f[x] - (t.f[x - step] if x > step else 0)
        if want != mine[x]:
            diffs.append((x, want, mine[x]))
    print("block counts: %d compared, %d differ (%.0f s)" %
          (len(js), len(diffs), time.time() - t0))
    for x, want, got in diffs[:20]:
        print("  DIFFERENCE block (%d, %d]: file %d, recomputed %d" %
              (x - step, x, want, got))
    ok &= not diffs
    contiguous = js == list(range(j0, js[-1] + 1))
    if not contiguous and js[0] == j0:
        n_run = 1
        while js[n_run] == j0 + n_run:
            n_run += 1
        print("blocks %d..%d (x from %d to %d) form a contiguous run from the "
              "start; the other %d blocks are scattered" %
              (j0, j0 + n_run - 1, x0, (j0 + n_run - 1) * step, len(js) - n_run))
    base = None
    if contiguous:
        if x0 == 0:
            base, src = 0, "0"
        elif args.base_from:
            b = read_table(args.base_from)
            if (b.k, b.m, b.mode) == (t.k, t.m, t.mode) and x0 in b.f:
                base, src = b.f[x0], "%s at x=%d" % (b.name, x0)
    if base is not None:
        cum, nbad, first = base, 0, None
        for j in js:
            x = j * step
            cum += mine[x]
            if cum != t.f[x]:
                nbad += 1
                first = first or (x, t.f[x], cum)
        print("cumulative values (start value %d from %s): %d compared, %d differ%s"
              % (base, src, len(js), nbad,
                 "" if not first else "; FIRST x=%d: file %d, recomputed %d" % first))
        ok &= nbad == 0
    else:
        print("cumulative values: not compared (blocks not contiguous from a "
              "trusted value)")
    if not args.no_tuples:
        if t.T is None:
            print("tuples: not compared (the file has no trailer)")
        else:
            ok &= check_tuples(t)
    print("RESULT %s: %s" % (t.name, "NO DIFFERENCE" if ok else
                              "DIFFERENCES OR PROBLEMS FOUND (see above)"))
    return ok


def check_tuples(t):
    t0 = time.time()
    c = rev.count_tuples(t.k, t.m, t.X, t.mode == 1) - (0 if t.mode == 1 else 1)
    good = c == t.T
    print("tuples %s: trailer T = %s, recomputed %d (%s, %.0f s)" %
          (t.name, t.T, c, "equal" if good else "DIFFERENT", time.time() - t0))
    return good


def cmd_tuples(args):
    rev.low_priority()
    ok = True
    for p in args.files:
        ok &= check_tuples(read_table(p))
    return ok


# ------------------------------------------------------------------ borders
def cmd_borders(args):
    t = read_table(args.file)
    step, X = t.step, t.X
    positive = t.mode == 1
    xs = list(range(max(args.from_x, step), X, step))
    done = {}
    if args.out and os.path.exists(args.out):
        with open(args.out) as fh:
            for line in fh:
                p = line.split()
                if len(p) == 3:
                    done[int(p[0])] = (int(p[1]), int(p[2]))
    tasks = [(t.k, t.m, X, positive, "split", True, x - 1, x + 1, 1)
             for x in xs if x not in done]
    if X not in done:
        tasks.append((t.k, t.m, X, positive, "split", True, X - 1, X, 1))
    fh = open(args.out, "a") if args.out else None
    t0 = time.time()

    def consume(it):
        for n_done, (L, H, c) in enumerate(it, 1):
            c = c.tolist()
            x = L + 1
            r = (c[0], c[1] if len(c) > 1 else -1)     # -1: x + 1 > X, not computed
            done[x] = r
            if fh:
                fh.write("%d %d %d\n" % (x, r[0], r[1]))
            if n_done % 1000 == 0 or n_done == len(tasks):
                if fh:
                    fh.flush()
                print("  borders (%d,%d): %d/%d, %.0f s" %
                      (t.k, t.m, n_done, len(tasks), time.time() - t0),
                      file=sys.stderr, flush=True)

    if tasks:
        if args.procs > 1 and len(tasks) > 1:
            import multiprocessing as mp
            with mp.Pool(args.procs, initializer=_init_worker,
                         initargs=(0,)) as pool:
                consume(pool.imap(rev._task, tasks, chunksize=16))
        else:
            _init_worker(0)
            consume(map(rev._task, tasks))
    if fh:
        fh.close()
    inner = [done[x] for x in xs]
    n_x = sum(1 for a, b in inner if a)
    n_x1 = sum(1 for a, b in inner if b)
    n_one = sum(1 for a, b in inner if a != b)
    n_both = sum(1 for a, b in inner if a and b)
    print("borders %s: %d borders x = j*%d, %d <= x < %d: x representable at %d, "
          "x+1 representable at %d, exactly one of x, x+1 at %d, both at %d; "
          "X = %d itself is %srepresentable" %
          (t.name, len(xs), step, xs[0], X, n_x, n_x1, n_one, n_both, X,
           "" if done[X][0] else "not "))
    return True


# ------------------------------------------- third counter, Python integers
def py_count(k, m, L, H):
    """number of n in (L, H] that are sums of m k-th powers of non-negative
    integers; Python integers only.  n = c^k + s + t with c the largest base
    (so m*c^k >= n > L), s a sum of a = (m-1)//2 k-th powers, t a sum of
    b = m-1-a k-th powers, and s <= t when a == b."""
    a = (m - 1) // 2
    b = m - 1 - a
    nb = 0
    while (nb + 1) ** k <= H:
        nb += 1
    pw = [i ** k for i in range(nb + 1)]

    def sums(j):
        S = {0}
        for _ in range(j):
            S = {s + p for s in S for p in pw if s + p <= H}
        return sorted(S)

    A = sums(a)
    B = A if a == b else sums(b)
    found = set()
    for p in pw:
        if m * p <= L:
            continue
        lo, hi = L - p, H - p            # s + t in (lo, hi]
        if hi < 0:
            break
        for s in A:
            if s > hi or (a == b and 2 * s > hi):
                break
            i0 = bisect.bisect_right(B, lo - s)
            i1 = bisect.bisect_right(B, hi - s)
            for i in range(i0, i1):
                found.add(p + s + B[i])
    return len(found)


def peak_mb():
    """peak resident memory of this process in MiB (None if unknown)."""
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes

            class PMC(ctypes.Structure):
                _fields_ = [("cb", wintypes.DWORD),
                            ("PageFaultCount", wintypes.DWORD)] + [
                    (n, ctypes.c_size_t) for n in (
                        "PeakWorkingSetSize", "WorkingSetSize",
                        "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
                        "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage",
                        "PagefileUsage", "PeakPagefileUsage")]
            k32 = ctypes.windll.kernel32
            k32.GetCurrentProcess.restype = ctypes.c_void_p
            pmc = PMC()
            pmc.cb = ctypes.sizeof(PMC)
            fn = ctypes.windll.psapi.GetProcessMemoryInfo
            fn.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), wintypes.DWORD]
            if fn(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb):
                return pmc.PeakWorkingSetSize // 2 ** 20
            return None
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    except Exception:
        return None


def cmd_xcheck(args):
    rev.low_priority()
    k, m, H = args.k, args.m, args.x
    L = H - args.width
    X = args.xmax or H
    out = []
    for method in ("pivot", "split"):
        t0 = time.time()
        S = rev.get_sets(k, m, X, False, method)
        t1 = time.time()
        c = int(rev.window_counts(S, L, H, H - L)[0])
        out.append(c)
        print("  %s (int64, sets up to %d): %d  (sets %.0f s, window %.0f s, "
              "peak memory so far %s MiB)" %
              (method, X, c, t1 - t0, time.time() - t1, peak_mb()), flush=True)
        del S
    rev._CACHE.clear()
    if not args.no_python:
        t0 = time.time()
        c = py_count(k, m, L, H)
        out.append(c)
        print("  Python integers: %d  (%.0f s)" % (c, time.time() - t0))
    good = len(set(out)) == 1
    print("xcheck k=%d m=%d (%d, %d]: %s" % (k, m, L, H,
                                             "EQUAL" if good else "DIFFERENT"))
    return good


# --------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("consistency")
    p.add_argument("--results", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "results"))
    p.add_argument("--prefix", default="g13_,g14_,ghi_,g15_")
    p = sub.add_parser("check")
    p.add_argument("file")
    p.add_argument("--from-x", type=int, default=0)
    p.add_argument("--to-x", type=int, default=0)
    p.add_argument("--n", type=int, default=0)
    p.add_argument("--seed", type=int, default=323)
    p.add_argument("--list")
    p.add_argument("--procs", type=int, default=1)
    p.add_argument("--method", choices=("auto", "split", "pivot"), default="auto")
    p.add_argument("--noprune", action="store_true")
    p.add_argument("--sub", type=int, default=0)
    p.add_argument("--cap", type=int, default=0)
    p.add_argument("--mine")
    p.add_argument("--base-from")
    p.add_argument("--no-tuples", action="store_true")
    p.add_argument("--no-cross", action="store_true")
    p.add_argument("--only-done", action="store_true")
    p = sub.add_parser("borders")
    p.add_argument("file")
    p.add_argument("--from-x", type=int, default=0)
    p.add_argument("--procs", type=int, default=1)
    p.add_argument("--out")
    p = sub.add_parser("xcheck")
    p.add_argument("k", type=int), p.add_argument("m", type=int)
    p.add_argument("--x", type=int, required=True)
    p.add_argument("--width", type=int, required=True)
    p.add_argument("--xmax", type=int)
    p.add_argument("--no-python", action="store_true")
    p = sub.add_parser("tuples")
    p.add_argument("files", nargs="+")
    args = ap.parse_args()
    fn = dict(consistency=cmd_consistency, check=cmd_check, borders=cmd_borders,
              xcheck=cmd_xcheck, tuples=cmd_tuples)[args.cmd]
    sys.exit(0 if fn(args) else 1)


if __name__ == "__main__":
    main()
