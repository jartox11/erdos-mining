"""Erdős #413 — independent recount of the barriers of omega and Omega (Python + numpy).

Written apart from census413.mjs and by a different method:
  * every integer m of a window is factored completely by dividing it, in exact 64-bit integers, by each prime
    p <= sqrt(hi) as many times as p divides it; what is left is 1 or one prime above sqrt(hi).  No logarithms,
    no packed words, no wheel;
  * barriers are found from the definition through the running maximum
        M(n) = max_{m < n} (m + f(m)),      n is a barrier  <=>  M(n) <= n,
    started 64 integers before the window (window lemma of the write-up).

It recomputes, for every sub-block (s*10^6, (s+1)*10^6] it covers, the number of barriers of omega and of Omega
and the sum of their offsets n - s*10^6, and compares the four numbers with results/subblocks413.csv.gz.

usage:
  python indep413.py range  LO HI             all sub-blocks of (LO, HI]   (multiples of 10^6)
  python indep413.py sample SEED COUNT LO HI  COUNT pseudo-random sub-blocks inside (LO, HI]
options: --table PATH (default results/subblocks413.csv.gz), --out PATH (json summary), --excess (histograms)
"""
import sys, gzip, json, time, random, os
import numpy as np

SUB = 10 ** 6
PRE = 64


def primes_upto(r):
    s = np.ones(r + 1, dtype=bool); s[:2] = False
    for i in range(2, int(r ** 0.5) + 1):
        if s[i]: s[i * i::i] = False
    return np.nonzero(s)[0].astype(np.int64)


def factor_counts(start, end, primes):
    """omega and Omega of every m in [start, end], by exact division."""
    L = end - start + 1
    rem = np.arange(start, end + 1, dtype=np.int64)
    om = np.zeros(L, dtype=np.int64); Om = np.zeros(L, dtype=np.int64)
    firsts = (-start) % primes
    for p, f0 in zip(primes.tolist(), firsts.tolist()):
        if p * p > end: break
        if f0 < L:
            rem[f0::p] //= p; om[f0::p] += 1; Om[f0::p] += 1
        q = p * p
        while q <= end:
            f = (-start) % q
            if f < L:
                rem[f::q] //= p; Om[f::q] += 1
            q *= p
    big = rem > 1
    om += big; Om += big
    return om, Om


def window(lo, hi, primes, want_excess=False):
    """Barriers n in (lo, hi] from the running maximum.  Returns {s: [cw, sw, cW, sW]} and optional histograms."""
    start = max(1, lo - PRE)
    om, Om = factor_counts(start, hi, primes)
    m = np.arange(start, hi + 1, dtype=np.int64)
    out = {}; hist = {}
    for name, f in (('w', om), ('W', Om)):
        t = m + f
        run = np.maximum.accumulate(t)
        prev = np.empty_like(run); prev[1:] = run[:-1]
        prev[0] = start - 1          # m = 0 gives 0 when start = 1; irrelevant otherwise (64 integers of margin)
        sel = m > lo
        nn = m[sel]; pv = prev[sel]
        bar = nn[pv <= nn]
        s = (bar - 1) // SUB
        off = bar - s * SUB
        for si in range(lo // SUB, hi // SUB):
            k = s == si
            out.setdefault(si, [0, 0, 0, 0])
            j = 0 if name == 'w' else 2
            out[si][j] = int(k.sum()); out[si][j + 1] = int(off[k].sum())
        if want_excess:
            hist[name] = np.bincount((pv - nn + 1).astype(np.int64), minlength=48)
    return out, hist


def load_table(path):
    tab = {}
    with gzip.open(path, 'rt') as fh:
        for line in fh:
            if line.startswith('#') or not line.strip(): continue
            a = [int(x) for x in line.split(',')]
            tab[a[0]] = a[1:]
    return tab


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = sys.argv[1:]
    here = os.path.dirname(os.path.abspath(__file__))
    table = os.path.join(here, 'results', 'subblocks413.csv.gz')
    outp = None
    if '--table' in opts: table = opts[opts.index('--table') + 1]; args.remove(table)
    if '--out' in opts: outp = opts[opts.index('--out') + 1]; args.remove(outp)
    want_excess = '--excess' in opts
    mode = args[0]
    tab = load_table(table)
    if mode == 'range':
        lo, hi = int(float(args[1])), int(float(args[2]))
        subs = list(range(lo // SUB, hi // SUB))
    else:
        seed, count, lo, hi = int(args[1]), int(args[2]), int(float(args[3])), int(float(args[4]))
        rng = random.Random(seed)
        subs = sorted(rng.sample(range(lo // SUB, hi // SUB), count))
    assert lo % SUB == 0 and hi % SUB == 0
    primes = primes_upto(int(hi ** 0.5) + 2)
    t0 = time.time(); bad = []; tot = [0, 0]
    exc = {'w': np.zeros(48, dtype=np.int64), 'W': np.zeros(48, dtype=np.int64)}
    CH = 4          # sub-blocks per window when they are consecutive
    i = 0
    while i < len(subs):
        j = i
        while j + 1 < len(subs) and subs[j + 1] == subs[j] + 1 and j + 1 - i < CH: j += 1
        res, hist = window(subs[i] * SUB, (subs[j] + 1) * SUB, primes, want_excess)
        for si, v in res.items():
            tot[0] += v[0]; tot[1] += v[2]
            if tab.get(si) != v: bad.append((si, v, tab.get(si)))
        for k in hist: exc[k] += hist[k]
        i = j + 1
        if (i // CH) % 50 == 0:
            print(f'  {i}/{len(subs)} sub-blocks, {time.time() - t0:.0f} s, disagreements {len(bad)}', flush=True)
    summary = {
        'mode': mode, 'args': args[1:], 'sub_blocks': len(subs), 'first': subs[0], 'last': subs[-1],
        'omega_barriers': tot[0], 'Omega_barriers': tot[1], 'disagreements': len(bad), 'seconds': round(time.time() - t0, 1),
    }
    if want_excess:
        summary['excess_omega'] = exc['w'][:16].tolist(); summary['excess_Omega'] = exc['W'].tolist()
    print(json.dumps(summary))
    for b in bad[:20]: print('DISAGREE', b)
    if outp:
        with open(outp, 'w') as fh: json.dump(summary, fh, indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
