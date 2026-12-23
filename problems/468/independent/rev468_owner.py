"""Revisión independiente del #468: segundo programa del revisor, en otro lenguaje (Python + numpy) y con otro
principio: SIN orden y SIN mapa de bits.

Para cada valor s se guarda owner[s] = min{n <= N : s es suma prefijo de los divisores > 1 de n}, es decir, la f(s)
del enunciado truncada a N; la actualización es un mínimo, así que el orden en que se generan los pares (s, n) da
igual.  Al final a(n) = #{s : owner[s] = n}.

Generación: dos barridos globales sobre el vector entero r[1..N] (suma acumulada de cada n): d = 2..sqrt(N)
creciente suma d a los múltiplos n >= d^2; luego d = sqrt(N)..1 decreciente suma el cociente n/d a los múltiplos
n > d^2.  Enteros de 64 bits de numpy, sin coma flotante.

uso:  python rev468_owner.py <N> <sha468.json del autor> <table468.tsv del autor>
"""
import sys, json, math, hashlib, time
import numpy as np

N = int(sys.argv[1])
sha_ref = json.load(open(sys.argv[2]))['digests']
t0 = time.time()
BIG = np.uint32(0xFFFFFFFF)
owner = np.full(6 * N + 1, BIG, dtype=np.uint32)      # un índice fuera de rango lanzaría IndexError
r = np.zeros(N + 1, dtype=np.int64)
rt = math.isqrt(N)
pairs = 0
for d in range(2, rt + 1):
    sl = slice(d * d, N + 1, d)
    r[sl] += d
    s = r[sl]
    n = np.arange(d * d, N + 1, d, dtype=np.uint32)
    np.minimum.at(owner, s, n)
    pairs += len(n)
print(f'barrido 1 hecho, {time.time() - t0:.0f} s', flush=True)
for d in range(rt, 0, -1):
    q = np.arange(d + 1, N // d + 1, dtype=np.int64)  # cocientes n/d con n > d^2
    if len(q) == 0:
        continue
    sl = slice(d * d + d, N + 1, d)
    r[sl] += q
    s = r[sl]
    n = (q * d).astype(np.uint32)
    np.minimum.at(owner, s, n)
    pairs += len(n)
print(f'barrido 2 hecho, {time.time() - t0:.0f} s', flush=True)
assert int(r[1]) == 0
D = 2 * sum(N // k for k in range(1, rt + 1)) - rt * rt
assert pairs == D - N, (pairs, D - N)
largest = int(r.max())
valid = owner[owner != BIG]
a = np.bincount(valid, minlength=N + 1)
assert a[0] == 0 and a.max() < 256 and len(a) == N + 1
ab = a.astype(np.uint8)[1:].tobytes()
U = int(a.sum())
print(f'N = {N}: U = {U}, ceros = {int((a[1:] == 0).sum())}, max = {int(a.max())} en n = {int(a.argmax())}, '
      f'mayor suma prefijo = {largest}, pares = {pairs}, valores distintos = {len(valid)}')
bad = 0
h = hashlib.sha256()
last = 0
for key in sorted((int(k) for k in sha_ref)):
    if key > N:
        break
    h.update(ab[last:key])
    last = key
    ok = h.copy().hexdigest() == sha_ref[str(key)]
    bad += not ok
    if not ok or key in (10 ** 6, 10 ** 7, 10 ** 8, N):
        print(('OK   ' if ok else 'DIFF ') + f'sha256 de a(1..{key}) = {h.copy().hexdigest()}')
# tabla del autor: U y ceros acumulados
cum = np.cumsum(a[1:])
zer = np.cumsum(a[1:] == 0)
mx = np.maximum.accumulate(a[1:])
nrow = 0
with open(sys.argv[3]) as f:
    f.readline()
    for line in f:
        x, Ux, z, zp, pi, m = (int(v) for v in line.split())
        if x <= N:
            nrow += 1
            if (int(cum[x - 1]), int(zer[x - 1]), int(mx[x - 1])) != (Ux, z, m):
                bad += 1
                print('DIFF fila', x)
print(f'{nrow} filas de table468.tsv comparadas (U, ceros, max)')
print('RESULTADO:', 'todo coincide' if bad == 0 else f'{bad} DIFERENCIAS', f'({time.time() - t0:.0f} s)')
