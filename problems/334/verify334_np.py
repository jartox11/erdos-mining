#!/usr/bin/env python3
"""Erdős #334 — second, independent program (Python + numpy) for the census of cover334.mjs.

It recomputes, superblock by superblock (superblock = floor(n / 2^26)), the five numbers that cover334.mjs prints
in results/blocks_y<ymax>.txt and compares them:

  U     odd n of the superblock (and stage) with no representation n = s + t, s and t y-smooth, 1 <= t < D
  H     how many of those have no prime factor <= y
  sumT  sum over those H integers of t_min(n) = least t >= 1 with t and n - t both y-smooth
  maxT  largest t_min among them, and argn, the (least) n where it occurs

and, for every stage, the list of n that are not a sum of two y-smooth numbers at all.

What is different from cover334.mjs (so that an error in one is unlikely to be repeated in the other):
  * language and arithmetic: numpy int64 / uint64 instead of JavaScript doubles and WebAssembly;
  * y-smooth numbers: lists are built prime by prime with vector operations and windows by binary search
    (primes split at 31 instead of 23); on request (--sieve) windows are checked against a division sieve;
  * coverage: ONE bitmap over all n (even and odd) and ONE pattern of all y-smooth t < D (64 pre-shifted copies,
    OR-ed with numpy on 64-bit words), instead of two parity patterns on an odd-only bitmap and a WebAssembly kernel;
  * hard n: the candidates n - s are tested with a boolean table by a vectorised walk;
  * non-representable n: all y-smooth s <= n/2 are listed window by window and n - s is divided out.

usage:
  python verify334_np.py results/blocks_y139.txt [--part i/k] [--every m] [--seed s] [--ymin a] [--ymax b] [--small] [--sieve] [--out log]
      --part i/k   take the lines whose index is i modulo k (to run k processes)
      --every m    take one superblock out of m (pseudo-randomly; --seed s, default 334)
      --small      also redo the literal part n < 2^26 of every stage
      --sieve      first compare the window generator with a division sieve on 12 windows
"""
import sys, time, argparse
import numpy as np

SB = 1 << 26
N0 = 1 << 26
TB = 1 << 26          # the walk tests t below TB; larger t go to the exhaustive routine
SPLIT = 31
# (least y, largest y, predicted G(y)): the least negative pseudosquares; only used to delimit the stages
STAGES = [(2, 2, 7), (3, 3, 23), (5, 5, 71), (7, 7, 311), (11, 11, 479), (13, 13, 1559), (17, 17, 5711), (19, 19, 10559),
          (23, 23, 18191), (29, 29, 31391), (31, 31, 118271), (37, 41, 366791), (43, 53, 2155919), (59, 61, 6077111),
          (67, 67, 98538359), (71, 71, 120293879), (73, 79, 131486759), (83, 83, 508095719), (89, 109, 2570169839),
          (113, 127, 328878692999), (131, 131, 513928659191), (137, 137, 844276851239), (139, 139, 1043702750999),
          (149, 149, 4306732833311)]


def primes_upto(y):
    return [p for p in range(2, y + 1) if all(p % d for d in range(2, int(p ** 0.5) + 1))]


def smooth_upto(limit, primes):
    """sorted int64 array of all integers in [1, limit] whose prime factors are in `primes`"""
    arr = np.array([1], dtype=np.int64)
    for p in primes:
        parts = [arr]
        cur = arr
        while True:
            cur = cur[cur <= limit // p] * p
            if cur.size == 0:
                break
            parts.append(cur)
        arr = np.concatenate(parts)
    arr.sort()
    return arr


class Ctx:
    def __init__(self, y, gmax, D):
        self.y = y
        self.primes = primes_upto(y)
        self.L = smooth_upto(gmax, [p for p in self.primes if p <= SPLIT])
        big = [p for p in self.primes if p > SPLIT]
        self.M2 = smooth_upto(gmax, big) if big else np.array([1], dtype=np.int64)
        small = smooth_upto(TB - 1, self.primes)
        self.tb = np.zeros(TB, dtype=bool)
        self.tb[small] = True
        # pattern of the smooth t in [1, D), and its 64 shifts
        self.PW = D // 64
        bits = np.zeros(D, dtype=np.uint8)
        bits[small[small < D]] = 1
        P = np.packbits(bits, bitorder='little').view(np.uint64)
        self.Psh = []
        for sh in range(64):
            Q = np.zeros(self.PW + 1, dtype=np.uint64)
            Q[:self.PW] = P << np.uint64(sh)
            if sh:
                Q[1:] |= P >> np.uint64(64 - sh)
            self.Psh.append(Q)

    def window(self, A, B):
        """sorted y-smooth numbers v with A <= v < B"""
        A = max(A, 1)
        m = self.M2[self.M2 < B]
        i0 = np.searchsorted(self.L, -(-A // m))
        i1 = np.searchsorted(self.L, -(-B // m))
        cnt = i1 - i0
        keep = cnt > 0
        m, i0, cnt = m[keep], i0[keep], cnt[keep]
        tot = int(cnt.sum())
        if tot == 0:
            return np.zeros(0, dtype=np.int64)
        first = np.cumsum(cnt) - cnt
        idx = np.arange(tot, dtype=np.int64) + np.repeat(i0 - first, cnt)
        S = self.L[idx] * np.repeat(m, cnt)
        S.sort()
        return S

    def is_smooth(self, x):
        x = x.copy()
        for p in self.primes:
            while True:
                z = (x % p) == 0
                if not z.any():
                    break
                x[z] //= p
        return x == 1

    def direct(self, n):
        """least t >= 1 with t and n - t both y-smooth, trying every y-smooth t <= n/2; 0 if none"""
        lim = n // 2
        step = 1 << 34
        A = 1
        while A <= lim:
            B = min(A + step, lim + 1)
            S = self.window(A, B)
            ok = self.is_smooth(n - S)
            if ok.any():
                return int(S[ok][0])
            A = B
        return 0


def sieve_window(primes, A, W):
    """division sieve: boolean array, entry i says whether A + i is smooth"""
    x = np.arange(A, A + W, dtype=np.int64)
    for p in primes:
        q = p
        while q < A + W:
            x[(-A) % q::q] //= p
            q *= p
    return x == 1


def superblock(cx, D, base, nlo, nhi):
    """statistics of the n in [nlo, nhi), all inside [base, base + SB); returns (U, H, sumT, maxT, argn, nonrep)"""
    PW = cx.PW
    G = PW + 2
    C = np.zeros(G + SB // 64 + PW + 2, dtype=np.uint64)       # bit i of the bitmap stands for n = base + i
    S = cx.window(base - TB, base + SB)
    lo_i = np.searchsorted(S, base - D, side='right')          # s > base - D
    Psh = cx.Psh
    offs = (S[lo_i:] - base).tolist()
    for off in offs:
        w = G + (off >> 6)
        C[w:w + PW + 1] |= Psh[off & 63]
    words = C[G:G + SB // 64]
    wi = np.flatnonzero(words != np.uint64(0xFFFFFFFFFFFFFFFF))
    if wi.size == 0:
        return 0, 0, 0, 0, 0, []
    inv = ~words[wi]
    bit = (inv[:, None] >> np.arange(64, dtype=np.uint64)[None, :]) & np.uint64(1)
    r, c = np.nonzero(bit)
    n = base + wi[r].astype(np.int64) * 64 + c.astype(np.int64)
    n = n[(n >= nlo) & (n < nhi) & (n % 2 == 1)]
    U = int(n.size)
    rough = np.ones(n.size, dtype=bool)
    for p in cx.primes[1:]:
        rough &= (n % p) != 0
    n = np.sort(n[rough])
    t = np.zeros(n.size, dtype=np.int64)
    k = np.searchsorted(S, n - D, side='right') - 1            # S[k] <= n - D
    act = np.arange(n.size)
    act = act[k >= 0]
    while act.size:
        g = n[act] - S[k[act]]
        inside = g < TB
        hit = np.zeros(act.size, dtype=bool)
        hit[inside] = cx.tb[g[inside]]
        t[act[hit]] = g[hit]
        act = act[inside & ~hit]
        k[act] -= 1
        act = act[k[act] >= 0]
    nonrep = []
    for j in np.flatnonzero(t == 0):
        tj = cx.direct(int(n[j]))
        if tj == 0:
            nonrep.append(int(n[j]))
        t[j] = tj
    good = t > 0
    n, t = n[good], t[good]
    if n.size == 0:
        return U, 0, 0, 0, 0, nonrep
    assert int(t.min()) >= D, 'a representation with t < D was missed by the bitmap'
    j = int(np.argmax(t))                                       # first occurrence = least n
    return U, int(n.size), int(t.sum()), int(t[j]), int(n[j]), nonrep


def small_stage(y, lo, hi, D):
    """literal part: every n in [lo, hi], hi < 2^26; returns the non-representable ones"""
    sm = np.zeros(hi + 1, dtype=bool)
    S = smooth_upto(hi, primes_upto(y))
    sm[S] = True
    cov = np.zeros(hi + 1, dtype=bool)
    T = 1 << 15
    for s in S.tolist():                                        # n = s + t with 1 <= t <= min(s, T)
        w = min(s, hi - s, T)
        if w >= 1:
            cov[s + 1:s + w + 1] |= sm[1:w + 1]
    left = np.flatnonzero(~cov[lo:hi + 1]) + lo                 # the rest: every smooth t <= n/2
    bad = []
    for v in left.tolist():
        t = S[S <= v // 2]
        if not sm[v - t].any():
            bad.append(v)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('blocks')
    ap.add_argument('--part', default='0/1')
    ap.add_argument('--every', type=int, default=1)
    ap.add_argument('--ymin', type=int, default=0)
    ap.add_argument('--ymax', type=int, default=10 ** 9)
    ap.add_argument('--small', action='store_true')
    ap.add_argument('--sieve', action='store_true')
    ap.add_argument('--out', default='')
    ap.add_argument('--seed', type=int, default=334)
    a = ap.parse_args()
    pi, pk = map(int, a.part.split('/'))
    lines, D = [], None
    for ln in open(a.blocks):
        if ln.startswith('#'):
            if 'D = 2^' in ln:
                D = 1 << int(ln.split('D = 2^')[1].split(';')[0])
            continue
        lines.append(tuple(int(v) for v in ln.split()))
    assert D is not None
    stage = {}
    prev = 2
    for y, ymax, M in STAGES:
        stage[y] = (prev, M)
        prev = M
    gmax = max(stage[l[0]][1] for l in lines) + 1
    out = open(a.out, 'a') if a.out else None

    def say(s):
        print(s, flush=True)
        if out:
            out.write(s + '\n'); out.flush()

    say(f'# verify334_np: {a.blocks}, D = 2^{D.bit_length() - 1}, part {a.part}, every {a.every}, seed {a.seed}, ymin {a.ymin}, ymax {a.ymax}, numpy {np.__version__}')
    rng = np.random.default_rng(a.seed)
    pick = rng.integers(0, a.every, size=len(lines)) == 0
    todo = [l for i, l in enumerate(lines) if i % pk == pi and pick[i] and a.ymin <= l[0] <= a.ymax]
    t0 = time.time()
    if a.small and pi == 0:
        for y, ymax, M in STAGES:
            lo, M0 = stage[y]
            hi = min(M0, N0 - 1)
            if lo > hi or not (a.ymin <= y <= a.ymax) or M0 >= gmax:
                continue
            bad = small_stage(y, lo, hi, D)
            exp = [M0] if M0 <= hi else []
            say(f'literal y={y} n in [{lo}, {hi}]: non-representable {bad} {"OK" if bad == exp else "MISMATCH"}')
    cx = None
    nchk = nbad = ints = 0
    nonrep_all = {}
    for (y, sb, U, H, sumT, maxT, argn) in todo:
        if cx is None or cx.y != y:
            cx = Ctx(y, gmax, D)
            if a.sieve:
                for j in range(12):
                    A = int(rng.integers(max(stage[y][0], N0), stage[y][1]))
                    W = 1 << 20
                    ref = np.flatnonzero(sieve_window(cx.primes, A, W)) + A
                    got = cx.window(A, A + W)
                    assert np.array_equal(ref, got), f'window generator differs from the sieve at {A}'
                    assert np.array_equal(sieve_window(cx.primes, 1 + j * (1 << 20), 1 << 20), cx.tb[1 + j * (1 << 20):1 + (j + 1) * (1 << 20)])
                say(f'y={y}: window generator and table agree with a division sieve on 12 windows of 2^20')
        lo, M = stage[y]
        base = sb * SB
        nlo, nhi = max(base, lo, N0), min(base + SB, M + 1)
        res = superblock(cx, D, base, nlo, nhi)
        nchk += 1
        ints += nhi - nlo
        if res[5]:
            nonrep_all.setdefault(y, []).extend(res[5])
            say(f'y={y} superblock {sb}: non-representable {res[5]}')
        if res[:5] != (U, H, sumT, maxT, argn):
            nbad += 1
            say(f'MISMATCH y={y} superblock {sb}: file {(U, H, sumT, maxT, argn)} recomputed {res[:5]}')
        if nchk % 200 == 0:
            say(f'  {nchk}/{len(todo)} superblocks, {ints} integers, {nbad} mismatches, {time.time() - t0:.0f} s')
    say(f'# done: {nchk} superblocks ({ints} integers) recomputed, {nbad} mismatches, non-representable found: {nonrep_all}, {time.time() - t0:.0f} s')
    return 1 if nbad else 0


if __name__ == '__main__':
    sys.exit(main())
