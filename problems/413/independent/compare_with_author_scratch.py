# compare_with_author_scratch.py <dir registros revisor (rev413)> <dir registros revisor (Omega12)> <dir prod del autor> <dir dump del autor>
# Comparaciones adicionales contra los archivos intermedios del autor (no estan en results/; estaban en su carpeta
# temporal el 23-12-2026):  prod/blocks.jsonl (registros por bloque de 1e9) y dump/list_*.txt (listas completas).
#  (1) histogramas de niveles POR BLOQUE (omega y Omega) en los bloques que recalculo el revisor;
#  (2) lista completa de barreras de Omega del autor contra la del revisor, elemento a elemento;
#  (3) hash FNV de 64 bits (constante de backlands420) y hueco maximo de la lista de omega del autor,
#      recalculados aqui con otra implementacion, y coherencia de esas listas con results/subblocks413.csv.gz.
import sys, json, glob, os, gzip
here = os.path.dirname(os.path.abspath(__file__))
rev_dir, o12_dir, prod_dir, dump_dir = sys.argv[1:5]
prod = {}
for line in open(os.path.join(prod_dir, 'blocks.jsonl')):
    if line.strip():
        r = json.loads(line); prod[r['lo']] = r
print('registros de produccion del autor:', len(prod))
# (1)
nb = bad = 0
for f in glob.glob(os.path.join(rev_dir, 'rec_*.json')):
    r = json.load(open(f))
    if r['lo'] % 10**9 or r['hi'] - r['lo'] != 10**9: continue
    p = prod[r['lo']]; nb += 1
    a = [int(x) for x in r['lvw']]; b = [int(x) for x in r['lvW']]
    ok = a[:len(p['levw'])] == p['levw'] and not any(a[len(p['levw']):]) and b[:len(p['levW'])] == p['levW'] and not any(b[len(p['levW']):])
    ok = ok and (r['bw'], r['bW'], r['firstw'], r['lastw'], r['firstW'], r['lastW'], r['predPrime'], r['predSafe'], r['predPP']) == \
        (p['cw'], p['cW'], p['firstw'], p['lastw'], p['firstW'], p['lastW'], p['cwPrime'], p['cwSafe'], p['powerBarriers'])
    if not ok: bad += 1; print('DISCREPANCIA en el bloque', r['lo'])
print('(1) bloques de 1e9 comparados por niveles (omega y Omega), recuentos, primera/ultima barrera y estructura:', nb, ' discrepancias:', bad)
# bloque 0 (el revisor lo tiene en decadas)
dec = [json.load(open(f)) for f in glob.glob(os.path.join(rev_dir, 'rec_*.json'))]
dec = [r for r in dec if r['hi'] <= 10**9]
if sum(r['hi'] - r['lo'] for r in dec) == 10**9:
    a = [int(sum(r['lvw'][i] for r in dec)) for i in range(48)]; b = [int(sum(r['lvW'][i] for r in dec)) for i in range(48)]
    p = prod[0]
    print('    bloque (0, 1e9]:', 'OK' if a[:14] == p['levw'] and b[:46] == p['levW'] else 'DISCREPANCIA')
# (2)
mineW = []
for f in sorted(glob.glob(os.path.join(o12_dir, 'O12_*.json')), key=lambda f: int(os.path.basename(f).split('_')[1])):
    mineW.extend(json.load(open(f))['barriers'])
theirsW = []; theirs_small = []
M = (1 << 64) - 1; h = 1469598103934665603; P = 1099511628211
cnt = 0; prev = 0; gap = (0, 0); last = 0
tab = {}
with gzip.open(os.path.join(here, '..', 'results', 'subblocks413.csv.gz'), 'rt') as f:
    for line in f:
        if not line.startswith('#'):
            a = [int(x) for x in line.split(',')]; tab[a[0]] = a[1:]
badsub = 0
for lo in range(0, 10**11, 10**9):
    w = [int(x) for x in open(os.path.join(dump_dir, 'list_omega_%d.txt' % lo)).read().split()]
    W = [int(x) for x in open(os.path.join(dump_dir, 'list_bigOmega_%d.txt' % lo)).read().split()]
    assert all(lo < x <= lo + 10**9 for x in w) and all(lo < x <= lo + 10**9 for x in W)
    theirsW.extend(W)
    sub = {}
    for x in w:
        assert x > last; last = x; cnt += 1
        if x >= 13:
            if prev >= 13 and x - prev > gap[0]: gap = (x - prev, prev)
            h = ((h ^ x) * P) & M
        prev = x
        s = (x - 1) // 10**6; e = sub.setdefault(s, [0, 0, 0, 0]); e[0] += 1; e[1] += x - s * 10**6
    for x in W:
        s = (x - 1) // 10**6; e = sub.setdefault(s, [0, 0, 0, 0]); e[2] += 1; e[3] += x - s * 10**6
    for s in range(lo // 10**6, lo // 10**6 + 1000):
        if sub.get(s, [0, 0, 0, 0]) != tab[s]: badsub += 1
theirs_gt = [x for x in theirsW if x > 10**6]
print('(2) barreras de Omega > 1e6: autor', len(theirs_gt), ' revisor', len(mineW), ' listas identicas:', theirs_gt == mineW)
print('(3) lista de omega del autor:', cnt, 'barreras, ultima', last, ', hash FNV-64 de las >= 13:', '%016x' % h,
      '(publicado por backlands420: 1235966bffa39e45), mayor hueco', gap)
print('    subbloques de las listas volcadas que no coinciden con results/subblocks413.csv.gz:', badsub)
