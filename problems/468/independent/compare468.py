"""Revisión independiente del #468: compara la salida de rev468_bitmap.mjs con results/ del autor y con WRITEUP.md.

uso:  python compare468.py <carpeta de salida del revisor> [bytes del revisor] [bytes del autor] [b387502.txt] [b387503.txt]
Solo biblioteca estándar.  No escribe nada.
"""
import sys, os, json, re, math, hashlib

sys.stdout.reconfigure(encoding='utf-8')
mine = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
res = os.path.join(here, '..', 'results')
bad = 0


def check(ok, what):
    global bad
    if not ok:
        bad += 1
    print(('OK   ' if ok else 'DIFF ') + what)


def rows(path):
    out = []
    with open(path) as f:
        head = f.readline().split()
        for line in f:
            out.append(tuple(int(v) for v in line.split()))
    return head, out


fin = json.load(open(os.path.join(mine, 'rev_final.json')))
X = fin['X']
print(f'revisor: X = {X}, U = {fin["U"]}, sha256 = {fin["sha256"]}, {fin["seconds"]:.0f} s')

# 1. tabla
h1, r1 = rows(os.path.join(res, 'table468.tsv'))
h2, r2 = rows(os.path.join(mine, 'rev_table.tsv'))
t1 = {r[0]: r for r in r1 if r[0] <= X}
t2 = {r[0]: r for r in r2}
check(h1 == h2 and set(t1) == set(t2) and all(t1[x] == t2[x] for x in t1),
      f'table468.tsv: {len(t1)} filas (x, U, ceros, ceros en primos, pi, max) iguales a las del revisor')
h3, r3 = rows(os.path.join(res, 'table_indep468.tsv'))
check(all((t2[r[0]][0], t2[r[0]][1], t2[r[0]][2], t2[r[0]][5]) == r for r in r3 if r[0] <= X),
      f'table_indep468.tsv: {sum(1 for r in r3 if r[0] <= X)} filas iguales')

# 2. puntos de control, histogramas, R(x), mayor suma prefijo, SHA
ck1 = {c['x']: c for c in json.load(open(os.path.join(res, 'major468.json')))['checkpoints'] if c['x'] <= X}
ck2 = {c['x']: c for c in json.load(open(os.path.join(mine, 'rev_checkpoints.json')))['checkpoints']}
sha = json.load(open(os.path.join(res, 'sha468.json')))['digests']
check(set(ck1) == set(ck2), f'{len(ck1)} puntos de control en ambos')
for key in ['U', 'zeros', 'zeroPrimes', 'primes', 'max', 'covered', 'largestPrefixSum', 'hist']:
    check(all(ck1[x][key] == ck2[x][key] for x in ck1 if x in ck2), f'puntos de control: campo {key} igual en todos')
check(all(sha[str(x)] == ck2[x]['sha256'] for x in ck2 if str(x) in sha) and all(int(k) in ck2 for k in sha if int(k) <= X),
      f'sha468.json: {sum(1 for k in sha if int(k) <= X)} resúmenes SHA-256 de a(1..x) iguales a los del revisor')
if X >= 10 ** 6:
    check(ck2[10 ** 6]['sha256'] == 'd23bc50738ae2066183f9c8e99fe2cfcf4c3d89896575df7858be491242d7169', 'SHA de a(1..10^6) = el del informe del sitio')

# 3. récords y lista de a(n) >= 55
rec1 = [r for r in json.load(open(os.path.join(res, 'records468.json')))['records'] if r['n'] <= X]
rec2 = json.load(open(os.path.join(mine, 'rev_records.json')))['records']
check(len(rec1) == len(rec2) and all(a['n'] == b['n'] and a['a'] == b['a'] and a['debuts'] == sorted(b['debuts']) for a, b in zip(rec1, rec2)),
      f'records468.json: {len(rec1)} récords con sus listas de valores debutantes iguales')
top1 = [t for t in json.load(open(os.path.join(res, 'top468.json')))['n_and_a'] if t[0] <= X]
top2 = json.load(open(os.path.join(mine, 'rev_top.json')))['n_and_a']
check(top1 == top2, f'top468.json: {len(top1)} enteros con a(n) >= 55 iguales')

# 4. recuento de sumas prefijo = suma de (tau(n) - 1), fórmula de la hipérbola
r_ = math.isqrt(X)
D = 2 * sum(X // k for k in range(1, r_ + 1)) - r_ * r_
check(fin['pairs'] == D - X, f'sumas prefijo generadas por el revisor = {fin["pairs"]} = suma de (tau(n) - 1) = {D - X}')
check(fin['bitmapPopcount'] == fin['U'], 'bits puestos en el mapa del revisor = U')

# 5. cifras del WRITEUP (tabla 4.1, tabla de récords, histograma, SHA final)
w = open(os.path.join(here, '..', 'WRITEUP.md'), encoding='utf-8').read()
n41 = 0
prev = None
for x in sorted(ck2):
    c = ck2[x]
    if x >= 1000:
        loc = f"{(c['U'] - prev['U']) / (x - prev['x']):.5f}"
        line = (f"| {x:,} | {c['U']:,} | {c['U'] / x:.6f} | {loc} | {c['zeros']:,} | {c['zeros'] / x:.6f} | {c['zeroPrimes']:,} | "
                f"{c['zeroPrimes'] / c['primes']:.5f} | {c['covered']:,} | {c['covered'] / x:.5f} | {c['largestPrefixSum']:,} | {c['max']} |")
        if line not in w:
            check(False, 'WRITEUP 4.1, fila ' + line)
        n41 += 1
    prev = c
print(f'     WRITEUP 4.1: {n41} filas rehechas con los datos del revisor (las que no aparezcan literalmente salen como DIFF)')


def factor(n):
    f, p = [], 2
    while p * p <= n:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        if e:
            f.append((p, e))
        p += 1
    if n > 1:
        f.append((n, 1))
    return f


nrec = 0
for r in rec2:
    n = r['n']
    f = factor(n)
    tau = 1
    for p, e in f:
        tau *= e + 1
    fs = ' · '.join(f'{p}^{e}' if e > 1 else str(p) for p, e in f)
    d = sorted(r['debuts'])
    line = f"| {n:,} | {r['a']} | {fs} | {tau} | {d[0] / n:.3f} | {d[-1] / n:.3f} | {r['a'] / math.log(n):.2f} |"
    if line not in w:
        check(False, 'WRITEUP 4.2, fila ' + line)
    nrec += 1
print(f'     WRITEUP 4.2: {nrec} filas de récords rehechas con los datos del revisor')
hist = ck2[X]['hist']
hs = ', '.join(f'{k}:{v}' for k, v in enumerate(hist) if v)
check(hs in w, 'WRITEUP 4.3: histograma en X literal')
check(fin['sha256'] in w, 'WRITEUP: SHA-256 final literal')

# 6. archivos de bytes
if len(sys.argv) > 3 and os.path.exists(sys.argv[2]) and os.path.exists(sys.argv[3]):
    same, pos = True, 0
    h = hashlib.sha256()
    with open(sys.argv[2], 'rb') as fa, open(sys.argv[3], 'rb') as fb:
        while True:
            a, b = fa.read(1 << 24), fb.read(1 << 24)
            if a != b:
                same = False
                i = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
                print('     primera diferencia en n =', pos + i + 1)
                break
            if not a:
                break
            h.update(a)
            pos += len(a)
    check(same and pos == X, f'archivo a(1..{pos}) del revisor idéntico byte a byte al abytes.bin del autor (sha256 {h.hexdigest()})')
if len(sys.argv) > 5:
    data = open(sys.argv[2], 'rb').read(10 ** 4)
    b1 = [int(l.split()[1]) for l in open(sys.argv[4]) if l.strip() and not l.startswith('#')]
    b2 = [int(l.split()[1]) for l in open(sys.argv[5]) if l.strip() and not l.startswith('#')]
    check(list(data) == b1, f'b-file de A387502 ({len(b1)} términos) = bytes del revisor')
    acc, s = [], 0
    for v in data:
        s += v
        acc.append(s)
    check(acc == b2, f'b-file de A387503 ({len(b2)} términos) = sumas parciales del revisor')
print('RESULTADO:', 'todo coincide' if bad == 0 else f'{bad} DIFERENCIAS')
