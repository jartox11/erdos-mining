"""Compara la tabla independiente con results/H820.txt y results/second820.txt del autor
y recalcula las cifras citadas en WRITEUP/RESULTADO. Uso: python compare820.py mia.txt carpeta_results [carpeta_oeis]"""
import sys, math, hashlib
from math import isqrt, log
from indep820 import divisors, is_prime

mine = {}
for line in open(sys.argv[1]):
    if line.startswith("#"):
        continue
    n, H, k, ex, nx, w, F, below = map(int, line.split())
    mine[n] = (H, k, ex, nx, w, F, below)
res = sys.argv[2]
raw = open(res + "/H820.txt", "rb").read()
print("sha256 H820.txt:", hashlib.sha256(raw).hexdigest())
theirs = {}
for line in raw.decode().splitlines():
    if line.startswith("#") or not line.strip():
        continue
    f = line.split()
    theirs[int(f[0])] = (int(f[1]), int(f[2]), f[3])
second = {}
for line in open(res + "/second820.txt"):
    if line.startswith("#") or not line.strip():
        continue
    f = line.split()
    second[int(f[0])] = (int(f[1]), int(f[2]), 0 if f[3] in ("0", "-") else None, f[3:])
N = max(mine)
print("n en mi tabla:", len(mine), " en la suya:", len(theirs), " en second:", len(second))
dH = [n for n in sorted(mine) if n in theirs and mine[n][0] != theirs[n][0]]
dk = [n for n in sorted(mine) if n in theirs and mine[n][1] != theirs[n][1]]
missing = [n for n in range(1, N + 1) if n not in theirs]
print("discrepancias en H:", len(dH), dH[:10], " en k:", len(dk), dk[:10], " faltan en la suya:", missing[:10])
H = {n: mine[n][0] for n in mine}
K = {n: mine[n][1] for n in mine}
vals = sorted(n for n in H if n <= 10000)
print("total de pares menores excluidos (mio):", sum(mine[n][2] for n in vals),
      " n sin ninguno:", sum(1 for n in vals if mine[n][2] == 0),
      " maximo:", max((mine[n][2], n) for n in vals),
      " mcd exactos > 1 (mio):", sum(mine[n][3] for n in vals))
print("H = F (ningun par candidato con l < H):", sum(1 for n in vals if mine[n][5] == mine[n][0]),
      " comprobacion (excluidos con l<H = 0):", sum(1 for n in vals if mine[n][6] == 0),
      " pares excluidos con l < H:", sum(mine[n][6] for n in vals),
      " pares excluidos con l = H, k < k(n):", sum(mine[n][2] - mine[n][6] for n in vals),
      " de ellos en n con H = F:", sum(mine[n][2] for n in vals if mine[n][5] == mine[n][0]))
print("valores distintos:", len(set(H[n] for n in vals)))
from collections import Counter
c = Counter(H[n] for n in vals)
print("mas frecuentes:", c.most_common(8))
print("H=3:", c[3], " impares:", sum(1 for n in vals if H[n] == 3 and n % 2), " pares:", sum(1 for n in vals if H[n] == 3 and n % 2 == 0))
for b in (10**6, 10**12, 10**20):
    print("H >", b, ":", sum(1 for n in vals if H[n] > b))
mx = max(vals, key=lambda n: H[n])
print("maximo:", mx, H[mx])
rec = []
best = 0
for n in vals:
    if H[n] > best:
        best = H[n]
        rec.append(n)
print("records:", len(rec), [(n, H[n]) for n in rec[-5:]])
print("lista de n record:", rec)
print("k=2:", sum(1 for n in vals if K[n] == 2), " max H con k=2:", max((H[n], n) for n in vals if K[n] == 2))
# P(n), razones
def Pn(n):
    P = 1; w = 0
    for d in divisors(n):
        if is_prime(d + 1):
            P *= d + 1; w += 1
    return P, w
ratio = {}
om = {}
viol = 0
for n in vals:
    P, w = Pn(n)
    om[n] = w
    if H[n] * H[n] <= P:
        viol += 1
    # razon H/sqrt(P) con 15 cifras: entero escalado
    s = isqrt(P * 10**30)
    ratio[n] = H[n] * 10**15 / s
print("violaciones de H^2 > P:", viol)
print("razon maxima:", max((ratio[n], n) for n in vals), " minima:", min((ratio[n], n) for n in vals))
for w0 in (15, 20, 25):
    S = [n for n in vals if om[n] >= w0]
    print("omega >=", w0, ": #n =", len(S), " razon maxima =", max((ratio[n], n) for n in S))
print("omega maximo:", max((om[n], n) for n in vals), [n for n in vals if om[n] == max(om.values())])
odd = [n for n in vals if n % 2]
mo = max(H[n] for n in odd)
print("n impar: max H =", mo, [n for n in odd if H[n] == mo])
np1 = [n for n in vals if is_prime(n + 1)]
print("n+1 primo:", len(np1), " con H = n+1:", sum(1 for n in np1 if H[n] == n + 1))
def cc(n, h):
    return log(log(h)) * log(log(n)) / log(n)
cv = [(cc(n, H[n]), n) for n in vals if n >= 16]
print("c(n) max en 16..N:", max(cv), " #c > log 2:", sum(1 for x, n in cv if x > log(2)))
# lema 5 y 6
bad5 = 0
for n in vals:
    for d in divisors(n):
        if H[d] > H[n]:
            bad5 += 1
def perfect_power(m):
    for j in range(2, m.bit_length() + 1):
        r = round(m ** (1.0 / j)) if m < 10**15 else None
        lo, hi = 1, 1 << (m.bit_length() // j + 1)
        while lo < hi:
            mid = (lo + hi) // 2
            if mid ** j < m:
                lo = mid + 1
            else:
                hi = mid
        if lo ** j == m and lo >= 2:
            return True
    return False
print("lema 5, excepciones:", bad5, " lema 6, potencias perfectas:", sum(1 for n in vals if perfect_power(H[n]) or perfect_power(K[n])))
# second820.txt: numero de pares excluidos
ds = [n for n in vals if n in second and (second[n][0], second[n][1]) != (H[n], K[n])]
print("discrepancias con second820.txt (H,k):", len(ds))
try:
    cnt = {n: int(second[n][3][0]) for n in vals}
    de = [n for n in vals if cnt[n] != mine[n][2]]
    print("discrepancias en el numero de pares excluidos con second820.txt:", len(de), de[:10], " suma suya:", sum(cnt.values()))
except Exception as e:
    print("no se pudo leer el recuento de second820.txt:", e)
if len(sys.argv) > 3:
    o = sys.argv[3]
    A263647 = [int(l.split()[1]) for l in open(o + "/b263647.txt") if l.strip() and not l.startswith("#")]
    A260119 = {int(l.split()[0]): int(l.split()[1]) for l in open(o + "/b260119.txt") if l.strip() and not l.startswith("#")}
    S3 = [n for n in vals if H[n] == 3]
    print("A263647 hasta 10^4:", len([a for a in A263647 if a <= 10000]), " igual a {H=3}:", S3 == [a for a in A263647 if a <= 10000])
    le = all(H[n] <= A260119[n] for n in vals if n >= 2)
    eq = [n for n in vals if n >= 2 and H[n] == A260119[n]]
    print("H <= A260119 para 2..10^4:", le, " igualdades:", len(eq), " = {k=2, n>=2}:", eq == [n for n in vals if n >= 2 and K[n] == 2])
    print("A260119(1) =", A260119.get(1))
