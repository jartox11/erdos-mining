# compare_rev413.py <dirSalida> -- compara los registros de rev413.mjs (programa del revisor, omega y Omega,
# definicion por maximo acumulado) con results/ del autor. Solo lee resultados, no codigo.
import sys, json, glob, gzip, os
here = os.path.dirname(os.path.abspath(__file__))
res = os.path.join(here, '..', 'results')
outdir = sys.argv[1]
SUB = 10**6
recs = {}
for f in glob.glob(os.path.join(outdir, 'rec_*.json')):
    r = json.load(open(f)); recs[r['lo']] = r
los = sorted(recs)
print('bloques del revisor:', len(los), ' enteros cubiertos:', sum(recs[l]['hi'] - l for l in los))
print('aserciones internas: mismatch nivel/definicion =', sum(recs[l]['mismatch'] for l in los),
      '; barreras de Omega que no lo son de omega =', sum(recs[l]['notSubset'] for l in los),
      '; barreras de Omega > 8 no multiplos de 12 =', sum(recs[l]['not12'] for l in los))
tab = {}
with gzip.open(os.path.join(res, 'subblocks413.csv.gz'), 'rt') as f:
    for line in f:
        if line.startswith('#'): continue
        a = [int(x) for x in line.split(',')]; tab[a[0]] = a[1:]
mine = {}
for l in los:
    r = recs[l]
    for i in range(len(r['subCw'])):
        s = r['s0'] + i
        m = mine.setdefault(s, [0, 0, 0, 0])
        m[0] += int(r['subCw'][i]); m[1] += int(r['subSw'][i]); m[2] += int(r['subCW'][i]); m[3] += int(r['subSW'][i])
# subbloques completos: los de bloques de 1e9 y, si estan las 9 decadas, 0..999
covered = set()
contig = 0
while contig in recs: contig = recs[contig]['hi']
print('cobertura contigua desde 0 hasta', contig)
for l in los:
    if l >= contig or True:
        r = recs[l]
        if l % SUB == 0 and r['hi'] % SUB == 0:
            covered.update(range(l // SUB, r['hi'] // SUB))
if contig >= SUB: covered.update(range(0, contig // SUB))
bad = 0
for s in sorted(covered):
    if mine.get(s) != tab[s]:
        bad += 1
        if bad <= 10: print('DISCREPANCIA subbloque', s, 'revisor', mine.get(s), 'autor', tab[s])
print('subbloques comparados (4 cifras cada uno):', len(covered), ' discrepancias:', bad,
      ' barreras de omega en ellos:', sum(tab[s][0] for s in covered), ' de Omega:', sum(tab[s][2] for s in covered))

cen = json.load(open(os.path.join(res, 'census413.json')))
def cum(key, x, n):
    return [int(sum(recs[l][key][i] for l in los if recs[l]['hi'] <= x)) for i in range(n)]
nbad = 0
for xs, d in cen['first_failing_level_cumulative'].items():
    x = int(xs)
    if x > contig: continue
    a = cum('lvw', x, 48); b = cum('lvW', x, 48)
    okw = a[:len(d['omega'])] == d['omega'] and not any(a[len(d['omega']):])
    okW = b[:len(d['Omega'])] == d['Omega'] and not any(b[len(d['Omega']):])
    print('niveles acumulados hasta', xs, ': omega', 'OK' if okw else 'DISCREPANCIA', a[:10], '; Omega', 'OK' if okW else 'DISCREPANCIA')
    nbad += (not okw) + (not okW)
    N = [x - sum(a[1:K+1]) for K in range(1, 7)]
    print('   N_1..N_6 =', N)
for xs, d in cen['excess_cumulative'].items():
    x = int(xs)
    if x > contig: continue
    a = cum('exw', x, 48); b = cum('exW', x, 48)
    okw = a[:len(d['omega_from_minus1'])] == d['omega_from_minus1'] and not any(a[len(d['omega_from_minus1']):])
    okW = b[:len(d['Omega_from_minus1'])] == d['Omega_from_minus1']
    print('exceso acumulado hasta', xs, ': omega', 'OK' if okw else 'DISCREPANCIA', '; Omega', 'OK' if okW else 'DISCREPANCIA')
    nbad += (not okw) + (not okW)
if contig >= 3 * 10**9:
    ind = json.load(open(os.path.join(res, 'indep413_range_0_3e9.json')))
    a = cum('exw', 3 * 10**9, 48); b = cum('exW', 3 * 10**9, 48)
    print('exceso hasta 3e9 contra indep413_range_0_3e9.json: omega', 'OK' if a[:16] == ind['excess_omega'] and not any(a[16:]) else 'DISCREPANCIA',
          '; Omega', 'OK' if b == ind['excess_Omega'] else 'DISCREPANCIA')
    print('   exceso omega hasta 3e9 (desde -1):', a[:12])
for row in cen['by_power_of_ten']:
    x = 10**row['k']
    if x > contig: continue
    cw = sum(recs[l]['bw'] for l in los if recs[l]['hi'] <= x); cW = sum(recs[l]['bW'] for l in los if recs[l]['hi'] <= x)
    Lw = max(recs[l]['lastw'] for l in los if recs[l]['hi'] <= x); LW = max(recs[l]['lastW'] for l in los if recs[l]['hi'] <= x)
    nxt = recs.get(x)
    Nw = nxt['firstw'] if nxt else None; NW = nxt['firstW'] if nxt else None
    # la siguiente barrera puede caer mas alla del bloque siguiente (bloques pequenos): buscar
    y = x
    while (Nw == -1 or NW == -1) and y in recs:
        y = recs[y]['hi']
        if y in recs:
            if Nw == -1: Nw = recs[y]['firstw']
            if NW == -1: NW = recs[y]['firstW']
    ok = (cw, cW, Lw, LW) == (row['omega_count'], row['Omega_count'], row['omega_largest'], row['Omega_largest']) and \
         (Nw is None or Nw == row['omega_next']) and (NW is None or NW == row['Omega_next'])
    nbad += not ok
    print('10^%d' % row['k'], 'OK' if ok else 'DISCREPANCIA', (cw, Lw, Nw, cW, LW, NW))
# acumulados por 1e9: diferencias en los bloques cubiertos
prev = (0, 0, 0); nb = 0; nblk = 0
for x, cw, cW in cen['cumulative_at_each_1e9']:
    lo = x - 10**9
    if lo in recs and recs[lo]['hi'] == x:
        nblk += 1
        if (recs[lo]['bw'], recs[lo]['bW']) != (cw - prev[1], cW - prev[2]): nb += 1; print('DISCREPANCIA bloque', lo)
    prev = (x, cw, cW)
print('bloques de 1e9 comparados con los acumulados del autor:', nblk, ' discrepancias:', nb)
# estructura por decada
for st in cen['structure_by_decade']:
    k = st['decade']; x0, x1 = 10**(k-1), 10**k
    if x1 > contig: continue
    sel = [recs[l] for l in los if x0 < recs[l]['hi'] <= x1]
    mineS = (sum(r['bw'] for r in sel), sum(r['predPrime'] for r in sel), sum(r['predSafe'] for r in sel), sum(len(r['predPP']) for r in sel))
    ok = mineS == (st['barriers'], st['pred_prime'], st['pred_safe_prime'], st['pred_proper_prime_power'])
    nbad += not ok
    print('decada', k, 'OK' if ok else 'DISCREPANCIA', mineS)
pp = sorted(x for l in los for x in recs[l]['predPP'])
print('barreras de omega con n-1 potencia propia de primo en todo lo cubierto:', pp)
print('   lista del autor:', cen['omega_barriers_with_proper_prime_power_predecessor'])
# niveles 7 y 8 de omega y niveles altos de Omega en los bloques por encima de 1e10
hiw = [0]*48; hiW = [0]*48; n10 = 0
for l in los:
    if l >= 10**10:
        n10 += 1
        for i in range(48): hiw[i] += int(recs[l]['lvw'][i]); hiW[i] += int(recs[l]['lvW'][i])
print('bloques cubiertos en (1e10, 1e11]:', n10, ' niveles de omega >= 7 en ellos:', {k: hiw[k] for k in range(7, 48) if hiw[k]})
# huecos
gw = max((recs[l]['gapw'], recs[l]['gapwAfter']) for l in los)
print('mayor hueco de omega DENTRO de un bloque cubierto:', gw)
print('TOTAL discrepancias (aparte de subbloques):', nbad)
