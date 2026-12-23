# check_tables.py -- comprobaciones del revisor que no necesitan recalcular el censo:
#  (1) nivel 1 de omega y de Omega contra valores conocidos de pi(x) (independiente de toda criba del autor);
#  (2) aritmetica de las tablas 2 y 3 del WRITEUP a partir de results/census413.json.
import json, os, math
here = os.path.dirname(os.path.abspath(__file__))
cen = json.load(open(os.path.join(here, '..', 'results', 'census413.json')))
PI = {6: 78498, 7: 664579, 8: 5761455, 9: 50847534, 10: 455052511, 11: 4118054813}   # pi(10^k), valores clasicos
R = 316228
s = bytearray([1]) * (R + 1); s[0:2] = b'\x00\x00'
for i in range(2, int(R**0.5) + 1):
    if s[i]: s[i*i::i] = bytearray(len(range(i*i, R + 1, i)))
primes = [i for i in range(R + 1) if s[i]]
def proper_powers(x):
    c = 0
    for p in primes:
        q = p * p
        if q > x: break
        while q <= x: c += 1; q *= p
    return c
ok = True
for k in range(6, 12):
    x = 10**k
    lv = cen['first_failing_level_cumulative'][str(x)]
    # n <= x con nivel != 1:  omega: n = 1, n - 1 = 1, o n - 1 potencia de primo;  Omega: n = 1, n - 1 = 1, o n - 1 primo
    exp_w = x - (PI[k] + proper_powers(x) + 2)
    exp_W = x - (PI[k] + 2)
    good = lv['omega'][1] == exp_w and lv['Omega'][1] == exp_W
    ok &= good
    print('10^%d nivel 1: omega %d (esperado %d), Omega %d (esperado %d) %s' % (k, lv['omega'][1], exp_w, lv['Omega'][1], exp_W, 'OK' if good else 'DISCREPANCIA'))
print('N_1 por pi(x):', 'OK' if ok else 'DISCREPANCIA')
# Tabla 3
for k in range(6, 12):
    x = 10**k; a = cen['first_failing_level_cumulative'][str(x)]['omega']
    N = [x - sum(a[1:K+1]) for K in range(1, 7)]
    L = math.log(x); LL = math.log(L)
    rho = [N[K-1] * L**K / (x * LL**(K*(K-1)/2)) for K in range(1, 5)]
    print('10^%d N_1..N_6 = %s  rho_1..4 = %s  niveles>=7: %s' % (k, N, ['%.3f' % r for r in rho], {i: a[i] for i in range(7, len(a)) if a[i]}))
    W = cen['first_failing_level_cumulative'][str(x)]['Omega']
    if k == 11: print('   niveles de Omega presentes hasta 1e11:', [i for i in range(1, len(W)) if W[i]])
# Tabla 2
T = {t['k']: t for t in cen['by_power_of_ten']}
for k in range(7, 12):
    Dw = T[k]['omega_count'] - T[k-1]['omega_count']; Dw0 = T[k-1]['omega_count'] - T[k-2]['omega_count']
    DW = T[k]['Omega_count'] - T[k-1]['Omega_count']; DW0 = T[k-1]['Omega_count'] - T[k-2]['Omega_count']
    aw = -math.log(Dw / (10 * Dw0)) / math.log(k / (k-1)); aW = -math.log(DW / (10 * DW0)) / math.log(k / (k-1))
    st = [s for s in cen['structure_by_decade'] if s['decade'] == k][0]
    print('decada %d: omega %d alpha %.2f; Omega %d alpha %.2f; primos seguros %.4f; n-1 potencia propia %d' % (k, Dw, aw, DW, aW, st['pred_safe_prime'] / st['barriers'], st['pred_proper_prime_power']))
