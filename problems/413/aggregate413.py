"""Erdős #413 — turns the block records of census413.mjs into the tables of results/.

usage: python aggregate413.py <production dir> <control dir>
  production dir: blocks.jsonl of   node census413.mjs 0 1e11 3 <dir> 1e9 0 0     (fast scan, blocks of 10^9)
  control dir:    blocks.jsonl and the lists of   node census413.mjs 0 1e9 3 <dir> 1e6 1 1   (full scan, blocks of 10^6)
writes results/census413.json and results/subblocks413.csv.gz
"""
import sys, json, gzip, os, hashlib

here = os.path.dirname(os.path.abspath(__file__))
prod_dir, ctrl_dir = sys.argv[1], sys.argv[2]


def load(d):
    rec = {}
    with open(os.path.join(d, 'blocks.jsonl')) as fh:
        for line in fh:
            if line.strip():
                r = json.loads(line); rec[r['lo']] = r
    return [rec[k] for k in sorted(rec)]


prod = load(prod_dir); ctrl = load(ctrl_dir)
assert all(prod[i]['hi'] == prod[i + 1]['lo'] for i in range(len(prod) - 1)) and prod[0]['lo'] == 0
assert all(ctrl[i]['hi'] == ctrl[i + 1]['lo'] for i in range(len(ctrl) - 1)) and ctrl[0]['lo'] == 0
HI = prod[-1]['hi']; CHI = ctrl[-1]['hi']
assert all(r['mismatch'] == 0 for r in prod + ctrl)
assert all(r['full'] == 1 for r in ctrl) and all(r['full'] == 0 for r in prod)

# ---- the control run (full double test) against the production run on (0, CHI] ----
nb = CHI // prod[0]['hi']
sub_ctrl = {k: [x for r in ctrl for x in r[k]] for k in ('subCw', 'subSw', 'subCW', 'subSW')}
sub_prod = {k: [x for r in prod[:nb] for x in r[k]] for k in ('subCw', 'subSw', 'subCW', 'subSW')}
assert sub_ctrl == sub_prod, 'control and production disagree'
for key, n in (('levw', 14), ('levW', 46)):
    a = [sum(r[key][i] for r in ctrl) for i in range(n)]
    b = [sum(r[key][i] for r in prod[:nb]) for i in range(n)]
    assert a == b, 'level tables of control and production disagree'
print(f'control (full scan, {len(ctrl)} blocks) and production agree on every sub-block and level of (0, {CHI}]')

# ---- lists of the control range, for the small decades ----
def read_list(prefix):
    out = []
    for r in ctrl:
        p = os.path.join(ctrl_dir, f"{prefix}_{r['lo']}.txt")
        with open(p) as fh: out.extend(int(x) for x in fh.read().split())
    return out


lw = read_list('list_omega'); lW = read_list('list_bigOmega')
assert lw == sorted(lw) and lW == sorted(lW) and len(lw) == sum(r['cw'] for r in ctrl) and len(lW) == sum(r['cW'] for r in ctrl)
lists_sha = {
    'omega_1_to_1e9_one_per_line': hashlib.sha256(('\n'.join(map(str, lw)) + '\n').encode()).hexdigest(),
    'omega_0_to_1e9_one_per_line': hashlib.sha256(('0\n' + '\n'.join(map(str, lw)) + '\n').encode()).hexdigest(),
    'omega_1_to_1e8_one_per_line': hashlib.sha256(('\n'.join(str(x) for x in lw if x <= 10 ** 8) + '\n').encode()).hexdigest(),
    'Omega_1_to_1e9_one_per_line': hashlib.sha256(('\n'.join(map(str, lW)) + '\n').encode()).hexdigest(),
}

# ---- cumulative tables ----
def cum_blocks(recs, key, upto):
    return sum(r[key] for r in recs if r['hi'] <= upto)


kmax = len(str(HI)) - 1
table = []
for k in range(1, kmax + 1):
    x = 10 ** k
    if x <= CHI:
        cw = sum(1 for v in lw if v <= x); cW = sum(1 for v in lW if v <= x)
        Lw = max(v for v in lw if v <= x); LW = max(v for v in lW if v <= x)
    else:
        cw = cum_blocks(prod, 'cw', x); cW = cum_blocks(prod, 'cW', x)
        blk = [r for r in prod if r['hi'] == x][0]
        assert blk['cw'] > 0 and blk['cW'] > 0
        Lw, LW = blk['lastw'], blk['lastW']
    if x < CHI:
        Nw = min(v for v in lw if v > x); NW = min(v for v in lW if v > x)
    elif x < HI:
        blk = [r for r in prod if r['lo'] == x][0]; Nw, NW = blk['firstw'], blk['firstW']
    else:
        Nw = NW = None
    table.append({'k': k, 'omega_count': cw, 'Omega_count': cW, 'omega_largest': Lw, 'Omega_largest': LW,
                  'omega_next': Nw, 'Omega_next': NW})
for k in range(1, kmax + 1):
    x = 10 ** k
    if x <= CHI and x >= ctrl[0]['hi']:      # the two ways of counting agree
        assert table[k - 1]['omega_count'] == cum_blocks(ctrl, 'cw', x) and table[k - 1]['Omega_count'] == cum_blocks(ctrl, 'cW', x)

# structure of the omega-barriers n > 2, per decade (10^(k-1), 10^k]
struct = []
for k in range(7, kmax + 1):
    x0, x1 = 10 ** (k - 1), 10 ** k
    recs = ctrl if x1 <= CHI else prod
    sel = [r for r in recs if x0 < r['hi'] <= x1]
    struct.append({'decade': k, 'barriers': sum(r['cw'] for r in sel), 'pred_prime': sum(r['cwPrime'] for r in sel),
                   'pred_safe_prime': sum(r['cwSafe'] for r in sel),
                   'pred_proper_prime_power': sum(len(r['powerBarriers']) for r in sel)})
power = sorted(set(x for r in prod for x in r['powerBarriers']))

# first failing level, cumulative at 10^k (k >= 6), and at every 10^10
def levels(key, n, x):
    recs = ctrl if x <= CHI else prod
    return [sum(r[key][i] for r in recs if r['hi'] <= x) for i in range(n)]


lev = {}
marks = [10 ** k for k in range(6, kmax + 1)]
for x in marks:
    a = levels('levw', 14, x); b = levels('levW', 46, x)
    assert sum(a) == x and sum(b) == x
    lev[str(x)] = {'omega': a, 'Omega': b}
# excess M(n) - n over the control range
exc = {}
for x in [10 ** k for k in range(6, len(str(CHI)))]:
    a = [sum(r['excw'][i] for r in ctrl if r['hi'] <= x) for i in range(16)]
    b = [sum(r['excW'][i] for r in ctrl if r['hi'] <= x) for i in range(48)]
    assert sum(a) == x and sum(b) == x
    exc[str(x)] = {'omega_from_minus1': a, 'Omega_from_minus1': b}

per1e9 = []; cw = cW = 0
for r in prod:
    cw += r['cw']; cW += r['cW']; per1e9.append([r['hi'], cw, cW])

census = {
    'range': [1, HI], 'control_range_full_scan': [1, CHI],
    'convention': 'barriers n >= 1 (n = 1 and n = 2 are barriers; n = 0 is not listed)',
    'by_power_of_ten': table, 'structure_by_decade': struct, 'omega_barriers_with_proper_prime_power_predecessor': power,
    'first_failing_level_cumulative': lev, 'excess_cumulative': exc, 'cumulative_at_each_1e9': per1e9,
    'sha256_of_lists': lists_sha,
    'seconds_production': round(sum(r['sec'] for r in prod), 1),
}
os.makedirs(os.path.join(here, 'results'), exist_ok=True)
with open(os.path.join(here, 'results', 'census413.json'), 'w') as fh: json.dump(census, fh, indent=1)

sub = {k: [x for r in prod for x in r[k]] for k in ('subCw', 'subSw', 'subCW', 'subSW')}
lines = ['# s,omega count,omega offset sum,Omega count,Omega offset sum   for n in (s*10^6, (s+1)*10^6], offset = n - s*10^6']
for s in range(len(sub['subCw'])):
    lines.append(f"{s},{sub['subCw'][s]},{int(sub['subSw'][s])},{sub['subCW'][s]},{int(sub['subSW'][s])}")
raw = ('\n'.join(lines) + '\n').encode()
with open(os.path.join(here, 'results', 'subblocks413.csv.gz'), 'wb') as fh:
    with gzip.GzipFile(fileobj=fh, mode='wb', mtime=0) as gz: gz.write(raw)
print('sub-block table:', len(lines) - 1, 'rows, sha256 of the uncompressed text', hashlib.sha256(raw).hexdigest())
for t in table: print(t)
for s in struct: print(s)
print('proper prime power predecessors:', power)
print(lists_sha)
