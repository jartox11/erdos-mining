#!/usr/bin/env python3
"""compare_blocks_323.py -- compare the block counts recomputed by the independent program
(review_gpu/mine_<table>.txt, lines "x count" = number of representable n in (x - step, x])
with the differences of consecutive lines of the GPU tables results/<table>.txt.

Usage:  python compare_blocks_323.py        (run in this folder; reads files only, computes nothing)
"""
import os, re

def load(path):
    return {int(l.split()[0]): int(l.split()[1]) for l in open(path) if l.strip() and not l.startswith('#')}

total = bad_total = 0
for name in sorted(os.listdir('review_gpu')):
    m = re.match(r'mine_(g1[345])_(\d\d)\.txt$', name)
    if not m: continue
    table = f'{m.group(1)}_{m.group(2)}'
    f = load(f'results/{table}.txt')
    xs = sorted(f); step = xs[1] - xs[0]
    mine = load(os.path.join('review_gpu', name))
    bad = sum(1 for x, c in mine.items() if f[x] - (f[x - step] if x > step else 0) != c)
    ms = sorted(mine)
    contiguous = all(b - a == step for a, b in zip(ms, ms[1:]))
    print(f'{table}: {len(mine)} blocks of width {step} recomputed, last lines x = {ms[0]} .. {ms[-1]}, '
          f'{"all consecutive" if contiguous else "scattered"}, differences: {bad}')
    total += len(mine); bad_total += bad
print(f'TOTAL: {total} blocks, {bad_total} differences')
