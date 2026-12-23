# compare_Omega12.py <dirSalida> -- compara el censo independiente de Omega (rev413_Omega12.mjs)
# con results/subblocks413.csv.gz y results/census413.json del autor. Solo lee resultados, no codigo.
import sys, json, glob, gzip, os, hashlib
here = os.path.dirname(os.path.abspath(__file__))
res = os.path.join(here, '..', 'results')
outdir = sys.argv[1]
SUB = 10**6

# n <= 10^6 por la definicion literal (criba de Omega elemental)
N0 = 10**6
Om = [0]*(N0+1)
for p in range(2, N0+1):
    if Om[p] == 0:
        q = p
        while q <= N0:
            for m in range(q, N0+1, q): Om[m] += 1
            q *= p
small = []
M = -1
for n in range(1, N0+1):
    M = max(M, (n-1) + Om[n-1])
    if M <= n: small.append(n)

files = sorted(glob.glob(os.path.join(outdir, 'O12_*.json')), key=lambda f: int(os.path.basename(f).split('_')[1]))
recs = [json.load(open(f)) for f in files]
# cobertura contigua
cov_hi_t = recs[0]['tlo']
assert cov_hi_t == 83334
for r in recs:
    if r['tlo'] != cov_hi_t: break
    cov_hi_t = r['thi']
recs = [r for r in recs if r['thi'] <= cov_hi_t]
nmax = 12*(cov_hi_t-1)          # todo n <= nmax+11 esta cubierto
print('trozos contiguos:', len(recs), ' cubierto n <=', nmax + 11)
bar = small[:]
for r in recs: bar.extend(r['barriers'])
assert all(bar[i] < bar[i+1] for i in range(len(bar)-1))
print('barreras de Omega halladas (n>=1):', len(bar), ' mayor:', bar[-1])

cnt = {}; sm = {}
for n in bar:
    s = (n-1)//SUB
    cnt[s] = cnt.get(s, 0) + 1; sm[s] = sm.get(s, 0) + (n - s*SUB)
full_subs = (nmax + 11)//SUB      # subbloques 0..full_subs-1 completos
bad = 0; tot = 0; rows = 0
with gzip.open(os.path.join(res, 'subblocks413.csv.gz'), 'rt') as f:
    for line in f:
        if line.startswith('#'): continue
        s, cw, sw, cW, sW = map(int, line.split(','))
        if s >= full_subs: continue
        rows += 1; tot += cW
        if cnt.get(s, 0) != cW or sm.get(s, 0) != sW:
            bad += 1
            if bad <= 10: print('DISCREPANCIA subbloque', s, 'autor', cW, sW, 'revisor', cnt.get(s, 0), sm.get(s, 0))
print('subbloques comparados:', rows, ' discrepancias:', bad, ' suma de recuentos del autor en ellos:', tot)

cen = json.load(open(os.path.join(res, 'census413.json')))
import bisect
for row in cen['by_power_of_ten']:
    x = 10**row['k']
    if x > nmax + 11: continue
    i = bisect.bisect_right(bar, x)
    mine = (i, bar[i-1], bar[i] if i < len(bar) else None)
    theirs = (row['Omega_count'], row['Omega_largest'], row.get('Omega_next'))
    print('10^%d' % row['k'], 'revisor', mine, 'autor', theirs, 'OK' if mine[:2] == theirs[:2] and (mine[2] is None or mine[2] == theirs[2]) else 'DISCREPANCIA')
nb = 0
for x, cw, cW in cen['cumulative_at_each_1e9']:
    if x > nmax + 11: continue
    if bisect.bisect_right(bar, x) != cW: nb += 1; print('DISCREPANCIA acumulado', x, cW, bisect.bisect_right(bar, x))
print('acumulados en multiplos de 10^9: discrepancias', nb)
# mayor hueco
g = max((bar[i+1]-bar[i], bar[i]) for i in range(len(bar)-1))
print('mayor hueco entre barreras de Omega:', g)
# niveles >= 3 en (10^6, x]
if nmax + 11 >= 10**11:
    lv = [0]*40; s1 = s2 = s3 = 0
    for r in recs:
        s1 += r['s1']; s2 += r['s2']; s3 += r['s3']
        for k in range(40): lv[k] += r['lv'][k]
    a = cen['first_failing_level_cumulative']['100000000000']['Omega']; b = cen['first_failing_level_cumulative']['1000000']['Omega']
    d = [a[k]-b[k] for k in range(len(a))]
    mine = {0: lv[0], 3: s1 - s2, 4: s2 - s3}
    for k in range(5, 37): mine[k] = lv[k]
    ok = all(mine[k] == d[k] for k in mine)
    print('niveles de Omega 0 y 3..36 en (10^6, 10^11]:', 'OK' if ok else 'DISCREPANCIA', {k: (mine[k], d[k]) for k in mine if mine[k] or d[k]})
    print('multiplos de 12 con 12t-1 y 6t-1 primos (niveles 0 y >= 3):', s1, ' autor:', sum(d) - d[1] - d[2])
# sha de la lista hasta 1e9
if nmax + 11 >= 10**9:
    h = hashlib.sha256(''.join('%d\n' % n for n in bar if n <= 10**9).encode()).hexdigest()
    print('sha256 lista Omega 1..1e9:', h, 'autor:', cen['sha256_of_lists']['Omega_1_to_1e9_one_per_line'], 'OK' if h == cen['sha256_of_lists']['Omega_1_to_1e9_one_per_line'] else 'distinto (puede ser formato)')
