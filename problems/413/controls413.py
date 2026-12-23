"""Erdős #413 — controls against everything published (third-party lists are downloaded, not copied).

usage: python controls413.py <control dir> [download dir]
  control dir: output of   node census413.mjs 0 1e9 3 <dir> 1e6 1 1   (lists list_omega_<lo>.txt, list_bigOmega_<lo>.txt)

Downloads (and prints the SHA-256 of) the OEIS b-files of A005236 and A068597 and the list of C. Lu
(conglu1997/erdos_413_computation, data/barriers_100m.txt), and compares them term by term with our lists.
Compares the SHA-256 of our list 0..10^9 with the one published in ibrahimmian36/Signifer
(data/omega_barriers_1e9.SUMMARY.md), whose list is not distributed, and our counts with its tables.
Writes results/controls413.json.
"""
import sys, os, json, hashlib, tempfile, urllib.request

here = os.path.dirname(os.path.abspath(__file__))
ctrl = sys.argv[1]
dl = sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp(prefix='erdos413_')
os.makedirs(dl, exist_ok=True)

SOURCES = {
    'b005236.txt': 'https://oeis.org/A005236/b005236.txt',
    'b068597.txt': 'https://oeis.org/A068597/b068597.txt',
    'barriers_100m.txt': 'https://raw.githubusercontent.com/conglu1997/erdos_413_computation/cc352bdac135a4522c262b862878788f4cb39674/data/barriers_100m.txt',
}
# published by third parties
LU_SHA = 'eeded495d7b594485c4f96d2f8b36200c2f9d0d81be5ba15c14a866a3ad379d8'            # as quoted in Signifer
SIGNIFER_SHA_1E9 = 'ec35ba177efc176221b4556b5211538f4fa8b6ac6365cae20dec72a314e2b4e1'   # lines 0, 1, 2, ..., one per line
SIGNIFER_LINES_1E9 = 1288604            # includes 0
SIGNIFER_LARGEST_1E9 = 999998424
SIGNIFER_DECADES = {1: 6, 2: 23, 3: 58, 4: 195, 5: 905, 6: 4755, 7: 26931, 8: 167336, 9: 1088392}   # barriers n > 2 with that many digits
SIGNIFER_SAFE = {1: 1, 2: 5, 3: 18, 4: 83, 5: 417, 6: 2272, 7: 12888, 8: 81453, 9: 531668}
SIGNIFER_POWERS = [5, 9, 10, 17, 26, 28, 33, 50, 65, 82, 126, 129, 244, 290, 2188, 4914, 78126, 48828126]
SIGNIFER_OMEGA_LARGEST = {3: 888, 4: 9888, 5: 99840, 6: 999360, 7: 9982320, 8: 99996000}             # largest Omega-barrier below 10^k
SIGNIFER_OMEGA_CUM = {3: 21, 4: 48, 5: 139, 6: 542, 7: 2614, 8: 14052}                               # Omega-barriers below 10^k, counting n = 0

out = {'downloads': {}}
data = {}
for name, url in SOURCES.items():
    p = os.path.join(dl, name)
    if not os.path.exists(p):
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=120) as r, open(p, 'wb') as fh: fh.write(r.read())
    raw = open(p, 'rb').read()
    out['downloads'][name] = {'url': url, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
    data[name] = raw
    print(name, out['downloads'][name])


def read_list(prefix):
    res = []
    for lo in range(0, 10 ** 9, 10 ** 6):
        with open(os.path.join(ctrl, f'{prefix}_{lo}.txt')) as fh: res.extend(int(x) for x in fh.read().split())
    return res


lw = read_list('list_omega'); lW = read_list('list_bigOmega')
print('our lists up to 10^9:', len(lw), 'omega-barriers,', len(lW), 'Omega-barriers (n >= 1)')


def bfile(raw):
    return [int(line.split()[1]) for line in raw.decode().splitlines() if line.strip() and not line.startswith('#')]


b1 = bfile(data['b005236.txt']); b2 = bfile(data['b068597.txt'])
# the OEIS lists start at n = 2; ours start at n = 1
assert lw[1:1 + len(b1)] == b1, 'A005236 b-file differs'
assert lW[1:1 + len(b2)] == b2, 'A068597 b-file differs'
out['oeis'] = {'A005236_terms': len(b1), 'A005236_last': b1[-1], 'A068597_terms': len(b2), 'A068597_last': b2[-1], 'agree': True}
print('OEIS b-files agree term by term:', out['oeis'])

lu = [int(x) for x in data['barriers_100m.txt'].split()]
ours8 = [v for v in lw if v <= 10 ** 8]
assert lu == ours8, 'list of Lu differs'
out['lu_1e8'] = {'terms': len(lu), 'first': lu[0], 'last': lu[-1], 'agree': True,
                 'sha256_matches_value_quoted_in_Signifer': out['downloads']['barriers_100m.txt']['sha256'] == LU_SHA}
print('list of Lu (10^8) agrees term by term:', out['lu_1e8'])

h = hashlib.sha256(('0\n' + '\n'.join(map(str, lw)) + '\n').encode()).hexdigest()
out['signifer_1e9'] = {
    'our_sha256_of_0_to_1e9': h, 'published_sha256': SIGNIFER_SHA_1E9, 'sha256_agree': h == SIGNIFER_SHA_1E9,
    'lines_agree': len(lw) + 1 == SIGNIFER_LINES_1E9, 'largest_agree': lw[-1] == SIGNIFER_LARGEST_1E9,
}
dec = {d: sum(1 for v in lw if v > 2 and len(str(v)) == d) for d in range(1, 10)}
out['signifer_1e9']['decades_agree'] = dec == SIGNIFER_DECADES
out['signifer_1e9']['our_decades'] = dec
out['signifer_Omega'] = {
    'largest_below_agree': all(max(v for v in lW if v < 10 ** k) == SIGNIFER_OMEGA_LARGEST[k] for k in SIGNIFER_OMEGA_LARGEST),
    'cumulative_agree': all(sum(1 for v in lW if v < 10 ** k) + 1 == SIGNIFER_OMEGA_CUM[k] for k in SIGNIFER_OMEGA_CUM),
}
census_path = os.path.join(here, 'results', 'census413.json')
if os.path.exists(census_path):
    c = json.load(open(census_path))
    out['signifer_1e9']['prime_power_list_agree'] = [x for x in c['omega_barriers_with_proper_prime_power_predecessor'] if x <= 10 ** 9] == SIGNIFER_POWERS
    st = {s['decade']: s for s in c['structure_by_decade']}
    out['signifer_1e9']['safe_prime_counts_agree_decades_7_8_9'] = all(st[d]['pred_safe_prime'] == SIGNIFER_SAFE[d] for d in (7, 8, 9))
print(json.dumps(out['signifer_1e9'], indent=1)); print(out['signifer_Omega'])
with open(os.path.join(here, 'results', 'controls413.json'), 'w') as fh: json.dump(out, fh, indent=1)
ok = (all(v for k, v in out['signifer_1e9'].items() if k.endswith('agree')) and all(out['signifer_Omega'].values())
      and out['oeis']['agree'] and out['lu_1e8']['agree'])
print('CONTROLS', 'PASSED' if ok else 'FAILED')
