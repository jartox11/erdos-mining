"""Erdős #413 — publishes two by-products of the census that the tables of results/ do not contain.

usage: python lists413.py <production dir> <lists dir>
  production dir: blocks.jsonl of   node census413.mjs 0 1e11 3 <dir> 1e9 0 0     (fast scan, blocks of 10^9)
  lists dir:      the lists of      node census413.mjs 0 1e11 3 <dir> 1e9 1 0     (same census, lists written)
writes
  results/levels_by_block413.json       for each block (lo, lo + 10^9]: the number of n by first failing level
                                        (index 0 = barriers), for omega and for Omega
  results/bigOmega_barriers_1e11.txt.gz every barrier of Omega, 1 <= n <= 10^11, one per line
  results/lists413.json                 count, largest term and SHA-256 of that list (uncompressed text)
Nothing is computed here: the records are copied, and checked against results/census413.json and
results/subblocks413.csv.gz.
"""
import sys, json, gzip, os, hashlib

here = os.path.dirname(os.path.abspath(__file__))
prod_dir, lists_dir = sys.argv[1], sys.argv[2]
census = json.load(open(os.path.join(here, 'results', 'census413.json')))
HI = census['range'][1]

rec = {}
with open(os.path.join(prod_dir, 'blocks.jsonl')) as fh:
    for line in fh:
        if line.strip():
            r = json.loads(line); rec[r['lo']] = r
prod = [rec[k] for k in sorted(rec)]
assert prod[0]['lo'] == 0 and prod[-1]['hi'] == HI and all(prod[i]['hi'] == prod[i + 1]['lo'] for i in range(len(prod) - 1))


def trim(a):
    a = list(a)
    while a and a[-1] == 0: a.pop()
    return a


blocks = []
for r in prod:
    assert sum(r['levw']) == r['hi'] - r['lo'] == sum(r['levW']) and r['levw'][0] == r['cw'] and r['levW'][0] == r['cW']
    blocks.append({'lo': r['lo'], 'hi': r['hi'], 'omega': trim(r['levw']), 'Omega': trim(r['levW'])})
for x, lv in census['first_failing_level_cumulative'].items():
    x = int(x)
    if x % prod[0]['hi'] == 0:
        for key in ('omega', 'Omega'):
            n = len(lv[key])
            tot = [sum((b[key] + [0] * n)[i] for b in blocks if b['hi'] <= x) for i in range(n)]
            assert tot == lv[key], (x, key)
with open(os.path.join(here, 'results', 'levels_by_block413.json'), 'w') as fh:
    fh.write('{\n"note": "blocks (lo, hi] of 10^9 integers; omega[i], Omega[i] = number of n in the block whose first'
             ' failing level is i (i = 0: barriers); trailing zeros removed",\n"blocks": [\n')
    fh.write(',\n'.join(json.dumps(b) for b in blocks))
    fh.write('\n]\n}\n')
print('levels_by_block413.json:', len(blocks), 'blocks; cumulative sums equal the level tables of census413.json')

tab = {}
with gzip.open(os.path.join(here, 'results', 'subblocks413.csv.gz'), 'rt') as fh:
    for line in fh:
        if not line.startswith('#'):
            a = [int(x) for x in line.split(',')]; tab[a[0]] = a[1:]
big = []
for r in prod:
    with open(os.path.join(lists_dir, 'list_bigOmega_%d.txt' % r['lo'])) as fh:
        w = [int(x) for x in fh.read().split()]
    assert len(w) == r['cW'] and all(r['lo'] < x <= r['hi'] for x in w)
    big.extend(w)
assert all(big[i] < big[i + 1] for i in range(len(big) - 1))
sub = {}
for x in big:
    s = (x - 1) // 10 ** 6; e = sub.setdefault(s, [0, 0]); e[0] += 1; e[1] += x - s * 10 ** 6
assert all(sub.get(s, [0, 0]) == tab[s][2:4] for s in tab), 'list and sub-block table disagree'
T = census['by_power_of_ten'][-1]
assert len(big) == T['Omega_count'] and big[-1] == T['Omega_largest']
raw = ''.join('%d\n' % x for x in big).encode()
with open(os.path.join(here, 'results', 'bigOmega_barriers_1e11.txt.gz'), 'wb') as fh:
    with gzip.GzipFile(fileobj=fh, mode='wb', compresslevel=9, mtime=0) as gz: gz.write(raw)
info = {'file': 'bigOmega_barriers_1e11.txt.gz', 'content': 'barriers of Omega, 1 <= n <= 10^11, one per line',
        'count': len(big), 'largest': big[-1], 'uncompressed_bytes': len(raw),
        'sha256_uncompressed': hashlib.sha256(raw).hexdigest()}
with open(os.path.join(here, 'results', 'lists413.json'), 'w') as fh: json.dump(info, fh, indent=1)
print(info)
