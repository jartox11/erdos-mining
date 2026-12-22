#!/usr/bin/env python3
"""Revision adversarial de problems/65: programa independiente (solo biblioteca estandar).
No importa ni copia verify_65.py. Un solo hilo. Version 2 (a = 2 y a = 3).
Los bloques 2-8 son pruebas, no demostraciones, salvo los pegados exhaustivos de 3 y 4 y los grafos de 6 vertices."""
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from random import Random
import time

T0 = time.time()
R = Random(20261222)

def need(cond, what):
    if not cond:
        raise SystemExit("FALLO: " + what)

def say(s):
    print(f"[{time.time()-T0:6.1f}s] {s}", flush=True)

# ---------------------------------------------------------------- grafos
class G:
    def __init__(self, n, edges=()):
        self.n = n; self.N = [set() for _ in range(n)]
        for a, b in edges: self.add(a, b)
    def add(self, a, b):
        need(a != b, "lazo"); self.N[a].add(b); self.N[b].add(a)
    def rem(self, a, b):
        self.N[a].discard(b); self.N[b].discard(a)
    def E(self):
        return [(a, b) for a in range(self.n) for b in self.N[a] if a < b]
    def m(self):
        return sum(len(x) for x in self.N) // 2
    def copy(self):
        return G(self.n, self.E())

def path_lengths(g, s, t, cap):
    """longitudes <= cap de caminos simples s-t"""
    out = set(); used = [False] * g.n; used[s] = True
    def rec(x, k):
        for y in g.N[x]:
            if y == t: out.add(k + 1)
            elif not used[y] and k + 1 < cap:
                used[y] = True; rec(y, k + 1); used[y] = False
    rec(s, 0)
    return out

def spectrum(g, cap=None):
    """quita aristas una a una: ciclos por la arista ab = caminos a-b en el resto"""
    cap = cap or g.n; h = g.copy(); out = set()
    for a, b in g.E():
        h.rem(a, b); out |= {k + 1 for k in path_lengths(h, a, b, cap - 1)}
    return out

def cycles_of_length(g, k):
    """conjuntos de aristas de los k-ciclos"""
    out = set()
    def rec(p):
        if len(p) == k:
            if p[0] in g.N[p[-1]]:
                out.add(frozenset((min(a, b), max(a, b)) for a, b in zip(p, p[1:] + p[:1])))
            return
        for y in g.N[p[-1]]:
            if y > p[0] and y not in p: rec(p + [y])
    for s in range(g.n): rec([s])
    return out

def girth(g):
    best = None
    for a, b in g.E():
        g.rem(a, b); dist = {a: 0}; layer = [a]
        while layer and b not in dist:
            nxt = []
            for x in layer:
                for y in g.N[x]:
                    if y not in dist: dist[y] = dist[x] + 1; nxt.append(y)
            layer = nxt
        g.add(a, b)
        if b in dist and (best is None or dist[b] + 1 < best): best = dist[b] + 1
    return best

# ---------------------------------------------------------------- 1. aritmetica
def dl(v): return Q(4) - Q(8, v)
def d3(v): return Q(6) - Q(18, v)
def et(v): return Q(2 * (3 * (v - 3) - (v - 1)), v)          # grado medio tras el Lema 5
def geo(d, r):
    x = d - 1
    return 2 * r if x == 1 else 2 * (x**r - 1) / (x - 1)
def nb(d, r): return d * (d - 1) ** (r - 1)
CASES = [("a=2 g=5", lambda v: Q(4, 5) * dl(v), geo, 10, 10, 4401),
         ("a=2 g=6 con 13", lambda v: Q(2, 3) * dl(v), nb, 12, 14, 696),
         ("a=2 g=6 sin 13", lambda v: Q(2, 3) * dl(v), geo, 7, 14, 87),
         ("a=2 g=7", dl, nb, 4, 10, 97), ("a=2 g>=8", dl, geo, 4, 10, 72),
         ("a=3 g=3", lambda v: Q(2, 3) * d3(v), geo, 6, 7, 709),
         ("a=3 g=4 con 7", et, nb, 6, 42, 940), ("a=3 g=4 con 8", lambda v: Q(3, 4) * et(v), geo, 12, 24, 8129),
         ("a=3 g=4 con 9", et, nb, 8, 18, 8706), ("a=3 g=4 resto", et, geo, 5, 11, 222),
         ("a=3 g=5 con 6", lambda v: Q(2, 3) * d3(v), geo, 10, 17, 10000),
         ("a=3 g=5 sin 6, g>=7", d3, nb, 3, 17, 139), ("a=3 g=6", d3, geo, 3, 17, 55)]
for name, dv, f, r, lo, hi in CASES:
    v = lo
    while f(dv(v), r) > v:
        need(dv(v) >= 2, "grado medio >= 2: " + name); v += 1
    say(f"1 {name}: excluye {lo}..{v-1} (el escrito usa {hi})"); need(v - 1 >= hi, name)
v = 7
while nb(Q(2, 3) * d3(v), 6) > v: v += 1
say(f"1 mejora posible, a=3 g=3 con el Lema 2(a), r=6: excluye 7..{v-1}")
# longitudes admisibles, recalculadas por busqueda: (cota, presentes, ausentes, minimo de las demas)
B = Q(1, 4); B3 = Q(5, 12)
def harm(S): return sum((Q(1, x) for x in S), Q(0))
for b, have, absent, want in ((B, [5], [3, 4], 20), (B, [6], [3, 4, 5], 12), (B, [6, 13], [3, 4, 5], 156), (B, [7], [3, 4, 5, 6], 10),
        (B3, [3], [], 12), (B3, [4], [3], 6), (B3, [4, 7], [3, 5, 6], 42), (B3, [4, 8], [3, 5, 6, 7], 24),
        (B3, [4, 9], [3, 5, 6, 7, 8], 18), (B3, [5, 6], [3, 4], 20)):
    got = min(x for x in range(3, 999) if x not in have and x not in absent and harm(have) + Q(1, x) <= b)
    need(got == want, f"longitudes {have}: {got}")
need(harm([6, 12]) == B and harm([3, 12]) == B3 == harm([4, 6]) and harm([3, 4]) > B3, "igualdades")
gen = {}
for g0, v in ((5, 4402), (6, 88), (7, 98), (8, 73)):
    x = Q((v - 2) * (g0 - 4), g0); gen[g0] = -(-x.numerator // x.denominator)
need(gen == {5: 880, 6: 29, 7: 42, 8: 36}, "genero"); say(f"1 longitudes admisibles; genero de Euler minimo {gen}")

# ---------------------------------------------------------------- 2. lemas 1 y 2
def walks(g, r):
    """caminatas sin retroceso de longitud r por vertice inicial (recursion hacia atras)"""
    f = {(a, b): 1 for a in range(g.n) for b in g.N[a]}
    for _ in range(r - 1):
        tot = [sum(f[b, c] for c in g.N[b]) for b in range(g.n)]
        f = {(a, b): tot[b] - f[b, a] for (a, b) in f}
    return [sum(f[a, b] for b in g.N[a]) for a in range(g.n)]

def union(*gs):
    n = 0; E = []
    for g in gs: E += [(a + n, b + n) for a, b in g.E()]; n += g.n
    return G(n, E)
def cyc(n): return G(n, [(i, (i + 1) % n) for i in range(n)])
def comp_g(n): return G(n, combinations(range(n), 2))
def theta(k, l):
    E = []; n = 2
    for _ in range(k):
        p = [0] + list(range(n, n + l - 1)) + [1]; n += l - 1; E += list(zip(p, p[1:]))
    return G(n, E)
def star_subdiv(k):          # k triangulos por un vertice
    return G(2 * k + 1, [e for i in range(k) for e in ((0, 2*i+1), (0, 2*i+2), (2*i+1, 2*i+2))])
def bip(a, b): return G(a + b, [(i, a + j) for i in range(a) for j in range(b)])
def pg(q):                   # incidencia de PG(2,q), q primo
    P = [p for p in ((a, b, c) for a in range(q) for b in range(q) for c in range(q))
         if any(p) and next(x for x in p if x) == 1]
    return G(2 * len(P), [(i, len(P) + j) for i, p in enumerate(P) for j, l in enumerate(P)
                          if sum(x * y for x, y in zip(p, l)) % q == 0])
def w3():                    # cuadrangulo W(3) por lineas totalmente isotropas
    P = [p for p in ((a, b, c, d) for a in range(3) for b in range(3) for c in range(3) for d in range(3))
         if any(p) and next(x for x in p if x) == 1]
    f = lambda p, q: (p[0]*q[2] - p[2]*q[0] + p[1]*q[3] - p[3]*q[1]) % 3
    ix = range(len(P)); per = [{j for j in ix if f(P[i], P[j]) == 0} for i in ix]
    L = {frozenset(per[i] & per[j]) for i in ix for j in per[i] if i != j}
    need(len(P) == 40 and len(L) == 40 and all(len(l) == 4 for l in L), "W(3)")
    return G(80, [(p, 40 + k) for k, l in enumerate(sorted(map(sorted, L))) for p in l])

patho = [cyc(5), union(cyc(3), cyc(9)), union(cyc(4), comp_g(6)), theta(2, 7), theta(6, 3), star_subdiv(9),
         bip(2, 15), bip(2, 2), union(comp_g(8), cyc(40)), pg(2), pg(3), w3()]
def rnd(n, p):
    g = G(n, [e for e in combinations(range(n), 2) if R.random() < p]); return g
def core2(g):
    alive = set(range(g.n)); h = g.copy()
    while True:
        low = [v for v in alive if len(h.N[v]) < 2]
        if not low: break
        for v in low:
            for u in list(h.N[v]): h.rem(u, v)
            alive.discard(v)
    ix = {v: i for i, v in enumerate(sorted(alive))}
    return G(len(ix), [(ix[a], ix[b]) for a, b in h.E()])
cnt = 0
for g in patho + [core2(rnd(R.randint(5, 25), R.uniform(.08, .5))) for _ in range(400)]:
    if g.n == 0: continue
    d = Q(2 * g.m(), g.n); need(min(map(len, g.N)) >= 2, "grado minimo")
    for r in range(1, 10): need(sum(walks(g, r)) >= g.n * nb(d, r), "Lema 1")
    cnt += 1
say(f"2 Lema 1: {cnt} grafos (disconexos, grado medio 2, muy irregulares), r <= 9")
# el supuesto de grado minimo >= 2 en el Lema 1 hace falta:
st = lambda k: G(k + 1, [(0, i) for i in range(1, k + 1)])
g = union(comp_g(4), st(10), st(10)); d = Q(2 * g.m(), g.n)
say(f"2 control sin grado minimo 2: K4 + 2 K_(1,10), grado medio {d}: r=3 da {sum(walks(g,3))} < {g.n*nb(d,3)}")
need(d == 2 and sum(walks(g, 3)) < g.n * nb(d, 3), "control del Lema 1")

used_a = used_b = 0
def lemma2(g):
    global used_a, used_b
    if g.n == 0 or 2 * g.m() < 2 * g.n: return
    d = Q(2 * g.m(), g.n); gi = girth(g); S = spectrum(g, min(g.n, 2 * gi))
    for r in range(1, gi):
        if not any(x % 2 == 0 and x <= 2 * r for x in S): need(g.n >= nb(d, r), "Lema 2a"); used_a += 1
    for r in range(1, gi // 2 + 1): need(g.n >= geo(d, r), "Lema 2b"); used_b += 1
def pend(g, k):              # cuelga arboles: grado medio cae pero sigue >= 2
    n = g.n; E = g.E()
    for i in range(k): E.append((R.randrange(n + i), n + i))
    return G(n + k, E)
for g in [x for x in patho if x.n < 40] + [pend(pg(2), 9), pend(theta(6, 3), 20), pend(comp_g(5), 30)]: lemma2(g)
def greedy(n, bad, tries, cap, start=()):
    """anade aristas al azar mientras ningun ciclo nuevo tenga longitud en bad"""
    g = G(n, start)
    for _ in range(tries):
        a, b = R.sample(range(n), 2)
        if b in g.N[a]: continue
        if not any(k + 1 in bad for k in path_lengths(g, a, b, cap - 1)): g.add(a, b)
    return g
for _ in range(150): lemma2(greedy(R.randint(8, 30), {4, 6}, 300, 6))
for _ in range(150): lemma2(greedy(R.randint(8, 30), {3, 4}, 300, 4))
for _ in range(100): lemma2(greedy(R.randint(8, 30), {4}, 300, 4))
say(f"2 Lema 2: {used_a} aplicaciones de (a), {used_b} de (b)")
need(geo(Q(4), 4) == 80, "W(3) alcanza la cota de Moore")

# ---------------------------------------------------------------- 3. lemas 3 y 4
def classes(g, ks):
    """clases de ciclos con longitud en ks, unidas por aristas comunes: (aristas, numero de ciclos)"""
    blobs = []
    for c in set().union(*(cycles_of_length(g, k) for k in ks)):
        tot, num = set(c), 1; rest = []
        for e, m in blobs:                       # las clases previas son disjuntas en aristas
            if e & c: tot |= e; num += m
            else: rest.append((e, m))
        blobs = rest + [(tot, num)]
    return blobs
def arms(e):
    """caminos entre los dos vertices de grado > 2; falla si no es un theta"""
    nb_ = {}
    for a, b in e: nb_.setdefault(a, set()).add(b); nb_.setdefault(b, set()).add(a)
    P = [x for x in nb_ if len(nb_[x]) > 2]; need(len(P) == 2, "polos"); out = []
    for y in nb_[P[0]]:
        path = [P[0], y]
        while path[-1] != P[1]:
            nx = nb_[path[-1]] - {path[-2]}; need(len(nx) == 1, "camino interior"); path.append(nx.pop())
        out.append(path)
    need(sum(len(p) - 1 for p in out) == len(e) and len({x for p in out for x in p[1:-1]}) == sum(len(p) - 2 for p in out),
         "caminos no disjuntos"); return out
def hit(g, ks, lens):
    D = set(); big = 0
    for e, num in classes(g, ks):
        if num == 1: D.add(R.choice(sorted(e))); continue
        A = sorted(arms(e), key=lambda p: (len(p), R.random())); k = len(A)
        need({len(p) - 1 for p in A} <= set(lens) and num == comb(k, 2), "clase"); big = max(big, k)
        for p in A[1:]: i = R.randrange(len(p) - 1); D.add((min(p[i:i+2]), max(p[i:i+2])))
    h = g.copy()
    for a, b in D: h.rem(a, b)
    need(not any(cycles_of_length(h, k) for k in ks), "queda un ciclo corto"); return D, big
def thetas(lens):            # theta con longitudes dadas
    E = []; n = 2
    for l in lens:
        p = [0] + list(range(n, n + l - 1)) + [1]; n += l - 1; E += list(zip(p, p[1:]))
    return G(n, E)
JOBS = [("3(a) j=1", [3], {4}, [], Q(1, 3), 4, 150, lambda: cyc(3)),
        ("3(a) j=2", [5], {3, 4, 6, 8}, [], Q(1, 5), 8, 200, lambda: cyc(5)),
        ("3(a) j=3", [7], {3, 4, 5, 6, 8, 10, 12}, [], Q(1, 7), 12, 60, lambda: cyc(7)),
        ("3(b) j=2", [4], {3, 6}, [2], Q(1, 2), 6, 200, lambda: bip(2, R.randint(2, 6))),
        ("3(b) j=3", [6], {3, 4, 5, 8, 10}, [3], Q(1, 3), 10, 200, lambda: theta(R.randint(2, 6), 3)),
        ("3(b) j=4", [8], {3, 4, 5, 6, 7, 10, 12, 14}, [4], Q(1, 4), 14, 60, lambda: theta(R.randint(2, 5), 4)),
        ("4", [5, 6], {3, 4, 7, 8, 9, 10}, [2, 3], Q(1, 3), 10, 300, lambda: thetas([R.choice([2, 3])] + [3] * R.randint(1, 5)))]
for name, ks, bad, lens, frac, cap, trials, seed in JOBS:
    mx = Q(0); bigm = many = 0; seen = set()
    for _ in range(trials):
        s_ = union(*(seed() for _ in range(R.randint(1, 4))))
        g = greedy(s_.n + R.randint(0, 8), bad, 220, cap, s_.E())
        S = spectrum(g, cap); need(not S & bad, "generador"); seen |= S
        D, big = hit(g, ks, lens); need(len(D) <= frac * g.m(), "fraccion"); mx = max(mx, Q(len(D), g.m())); bigm = max(big, bigm)
    say(f"3 Lema {name}: {trials} grafos, max |D|/e = {float(mx):.3f} <= {frac}, mayor clase {bigm} caminos, longitudes vistas {sorted(seen)}")
def glue(g, h, a, b):
    m = lambda v: a if v == b else g.n + v - (v > b)
    return G(g.n + h.n - 1, g.E() + [(m(x), m(y)) for x, y in h.E()])
for g in [thetas([2] + [3] * k) for k in range(1, 9)] + [thetas([3] * k) for k in range(2, 9)] + \
         [glue(thetas([2, 3, 3]), thetas([2, 3, 3, 3]), 0, 0), glue(thetas([2, 3, 3]), thetas([3, 3, 3]), 3, 4), union(thetas([2, 3, 3]), cyc(5), cyc(11))]:
    D, _ = hit(g, [5, 6], [2, 3]); need(3 * len(D) < g.m(), "1/3 estricto")

# --- pegados exhaustivos: C fijo y dos caminos P, Q con polos distintos, identificando de todas las maneras sus vertices interiores
def injections(src, dst):
    if not src: yield {}; return
    for f in injections(src[1:], dst):
        yield f
        for y in dst:
            if y not in f.values(): yield {**f, src[0]: y}
def compact(E):
    ix = {}
    for e in E:
        for x in e: ix.setdefault(x, len(ix))
    return G(len(ix), {tuple(sorted((ix[a], ix[b]))) for a, b in E})
def two_paths(c, ends1, l1, ends2, l2, bad):
    """numero de pegados y cuantos carecen de longitudes prohibidas"""
    P = [ends1[0]] + [("p", i) for i in range(l1 - 1)] + [ends1[1]]; tot = free = 0
    for f in injections([("q", i) for i in range(l2 - 1)], P[1:-1]):
        Qp = [ends2[0]] + [f.get(("q", i), ("q", i)) for i in range(l2 - 1)] + [ends2[1]]
        E = [(i, (i + 1) % c) for i in range(c)] + list(zip(P, P[1:])) + list(zip(Qp, Qp[1:]))
        tot += 1; free += not spectrum(compact(E), max(bad)) & bad
    return tot, free
for j in range(2, 7):
    bad = set(range(3, 2 * j)) | set(range(2 * j + 2, 4 * j - 1, 2)); tot = free = 0
    for s_ in range(1, j):
        t, f = two_paths(2 * j, (0, j), j, (s_, s_ + j), j, bad); tot += t; free += f
    need(free == 0, "Lema 3(b): polos"); say(f"3 polos del Lema 3(b), j={j}: {tot} pegados de P y Q, ninguno sin longitud prohibida")
bad4 = {3, 4, 7, 8, 9, 10}; tot = 0
for c, dists, ls in ((6, (3,), (2, 3)), (5, (2,), (3,))):
    pairs = [(i, (i + d) % c) for i in range(c) for d in dists]; pairs = [p for i, p in enumerate(pairs) if set(p) not in map(set, pairs[:i])]
    for a, b in combinations(pairs, 2):
        for l1 in ls:
            for l2 in ls:
                t, f = two_paths(c, a, l1, b, l2, bad4); tot += t; need(f == 0, "Lema 4: polos")
say(f"3 polos del Lema 4: {tot} pegados (hexagono y pentagono, todos los pares de polos), ninguno admisible")
# --- dos ciclos cortos cualesquiera con una arista comun: la union admisible es siempre un theta
def pairs_of_cycles(c1, c2, bad, lens):
    tot = good = 0
    for f in injections(list(range(2, c2)), list(range(2, c1))):      # comparten la arista 01 (basta: hay una arista comun)
        C2 = [0, 1] + [f.get(i, ("n", i)) for i in range(2, c2)]
        E1 = {frozenset((i, (i + 1) % c1)) for i in range(c1)}; E2 = {frozenset((C2[i], C2[(i + 1) % c2])) for i in range(c2)}
        if E1 == E2: continue
        tot += 1; g = compact([tuple(e) for e in E1 | E2])
        if spectrum(g, max(bad)) & bad: continue
        good += 1; A = arms(g.E()); need(len(A) == 3 and {len(p) - 1 for p in A} <= set(lens), "union que no es theta")
    return tot, good
for c1, c2 in ((5, 5), (5, 6), (6, 5), (6, 6)): say(f"3 Lema 4, uniones C{c1}+C{c2}: {pairs_of_cycles(c1, c2, bad4, [2, 3])} (total, admisibles)")
for j in (2, 3, 4):
    say(f"3 Lema 3(b) j={j}, uniones: {pairs_of_cycles(2*j, 2*j, set(range(3, 2*j)) | set(range(2*j+2, 4*j-1, 2)), [j])} (total, admisibles)")

# ---------------------------------------------------------------- 3bis. lema 5
def blocks4(g):
    out = []
    for e, num in classes(g, [4]):
        V = {x for f in e for x in f}
        if num == 1:
            a = min(V); c = [a] + [x for x in V if x != a and (min(a, x), max(a, x)) not in e]
        else:
            A = arms(e); need(all(len(p) == 3 for p in A), "bloque"); c = [A[0][0], A[0][-1]]
        need(len(e) == 2 * (len(V) - 2), "K_{2,t}"); out.append((V, frozenset(c)))
    return out
def rigid(b, x, y):
    V, c = b
    return {x, y} == c or (len(V) == 4 and not {x, y} & c)
def least_rigid(bl):
    """minimo de pasos rigidos entre todos los anillos (None si no hay anillos)"""
    best = [None]; m = len(bl)
    def rec(first, w0, cur, w, used, ws, r):
        # estamos en el bloque cur, entrando por w; w0 es el vertice que cierra en first
        for x in bl[cur][0]:
            if x == w: continue
            rr = r + rigid(bl[cur], w, x)
            if x == w0 and len(used) > 1:
                if best[0] is None or rr < best[0]: best[0] = rr
            if x in ws: continue
            for nx in range(first + 1, m):
                if nx not in used and x in bl[nx][0]: rec(first, w0, nx, x, used | {nx}, ws | {x}, rr)
    for f in range(m):
        for w0 in bl[f][0]: rec(f, w0, f, w0, {f}, {w0}, 0)
    return best[0]
st5 = [0, 0, 0, 0]; mxd = Q(0)
def lemma5(g):
    """devuelve False si g no cumple cintura 4 sin 5 ni 6"""
    global mxd
    S = spectrum(g, 6)
    if S != {4}: return False
    bl = blocks4(g)
    for (V, _), (U, _) in combinations(bl, 2): need(len(V & U) <= 1, "dos bloques con dos vertices comunes")
    lr = least_rigid(bl); full = spectrum(g); st5[0] += 1
    if lr is not None: st5[1] += 1
    if lr is not None and lr <= 2: st5[2] += 1; need(harm(full) >= Q(1, 2), "anillo con <= 2 pasos rigidos y L < 1/2")
    if harm(full) < Q(1, 2):
        st5[3] += 1; d = sum(len(V) - 3 for V, _ in bl); need(d <= g.n - 1, "Lema 5"); D, _ = hit(g, [4], [2])
        need(len(D) == d, "recuento"); mxd = max(mxd, Q(d, g.n - 1))
    return True
# anillos explicitos: q bloques K_{2,t}, todas las elecciones de tipo de paso
kinds = [(2, "cc"), (2, "cl"), (3, "cc"), (3, "cl"), (3, "ll")]
from itertools import combinations_with_replacement, product
def ring(ks):
    E = []; q = len(ks)
    for i, (t, k) in enumerate(ks):
        V = [("b", i, z) for z in range(t + 2)]; a, b = {"cc": (0, 1), "cl": (0, 2), "ll": (2, 3)}[k]
        V[a] = ("w", i); V[b] = ("w", (i + 1) % q)
        E += [(V[c], V[2 + l]) for c in (0, 1) for l in range(t)]
    return compact(E)
bad5 = 0
for q in (3, 4, 5):
    for ks in combinations_with_replacement(kinds, q):
        g = ring(ks)
        if not lemma5(g): bad5 += 1                 # aparece un 5 o un 6: fuera de las hipotesis
say(f"3b anillos simples q=3,4,5: {st5[0]} admisibles, {bad5} con ciclos de 5 o 6; {st5[2]} con <= 2 pasos rigidos (todos L >= 1/2); {st5[3]} con L < 1/2")
# pegados al azar: bloques con vertices identificados (anillos que se cruzan, vertices en tres bloques), cadenas y arboles
for _ in range(60000):
    b = R.randint(3, 6); lab = []; E = []
    for i in range(b):
        t = R.choice([2, 2, 2, 3, 3, 4]); V = []
        pool = list(dict.fromkeys(lab)); take = set(R.sample(range(t + 2), R.choice([1, 1, 2, 2, 3]))) if pool else set()
        for z in range(t + 2):
            c = [x for x in pool if x not in V]; V.append(R.choice(c) if z in take and c else (i, z))
        lab += V; E += [(V[c], V[2 + l]) for c in (0, 1) for l in range(t)]
    g = compact(E)
    if g.n <= 20: lemma5(g)
say(f"3b mas pegados al azar: {st5[0]} admisibles, {st5[1]} con anillos, {st5[2]} con <= 2 pasos rigidos, {st5[3]} con L < 1/2, max borradas/(v-1) = {float(mxd):.3f}")
need(st5[2] > 100 and st5[3] > 100, "cobertura del Lema 5")

# ---------------------------------------------------------------- 4. Paso 1: todos los grafos etiquetados, n <= 7
def blocks(g):
    """bloques por Tarjan (pila de aristas), y numero de componentes"""
    num = {}; low = {}; st = []; out = []; c = 0
    def dfs(u, p):
        num[u] = low[u] = len(num)
        for w in g.N[u]:
            if w not in num:
                st.append((u, w)); dfs(w, u); low[u] = min(low[u], low[w])
                if low[w] >= num[u]:
                    b = []
                    while True:
                        e = st.pop(); b.append(e)
                        if e == (u, w): break
                    out.append(b)
            elif w != p and num[w] < num[u]: st.append((u, w)); low[u] = min(low[u], num[w])
    for v in range(g.n):
        if v not in num: c += 1; dfs(v, None)
    return out, c
def is_k2m(edges):
    V = sorted({x for e in edges for x in e}); E = {frozenset(e) for e in edges}
    return any(E == {frozenset((p, x)) for p in pq for x in V if x not in pq} for pq in combinations(V, 2)) and len(V) >= 4

def grow(n):
    """todos los grafos etiquetados sin triangulos, por vecindades independientes (mascaras)"""
    def rec(ad):
        k = len(ad)
        if k == n: yield ad; return
        ind = [0]                                    # conjuntos independientes
        for v in range(k): ind += [s | 1 << v for s in ind if not s & ad[v]]
        for s in ind: yield from rec([ad[v] | (s >> v & 1) << k for v in range(k)] + [s])
    yield from rec([])
for n in range(4, 8):
    tf = only4 = dense = eq = 0; mn = None
    for ad in grow(n):
        tf += 1; m = sum(x.bit_count() for x in ad) // 2
        c4 = any((ad[a] & ad[b]).bit_count() > 1 for a, b in combinations(range(n), 2))
        if not c4 and m < 2 * (n - 2): continue
        if m < 2 * (n - 2) and n == 7 and R.random() > .1: continue
        g = G(n, [(a, b) for a in range(n) for b in range(a) if ad[a] >> b & 1]); S = spectrum(g)
        if S == {4}:
            only4 += 1; bl, c = blocks(g); s = sum(len(b) == 1 for b in bl); big = [b for b in bl if len(b) > 1]
            need(all(is_k2m(b) for b in big), "bloque que no es K_{2,m}")
            need(m == 2 * (n - c) - s - 2 * len(big), "recuento por bloques")
        if m >= 2 * (n - 2):
            dense += 1; h = harm(S); need(h >= B, "Teorema 1"); mn = h if mn is None else min(mn, h)
            if h == B: need(S == {4} and is_k2m(g.E()) and m == 2 * (n - 2), "unicidad"); eq += 1
    need(mn == B and eq == (3 if n == 4 else comb(n, 2)), "numero de extremales")
    say(f"4 n={n}: {tf} sin triangulos, {only4} con C(G)={{4}} revisados por bloques, {dense} con e>=2(n-2) "
        f"(cualquier numero de aristas), {eq} igualdades")
sol = [(c, s, t) for c in range(1, 4) for s in range(5) for t in range(3) if 2 * c + s + 2 * t <= 4]
say(f"4 soluciones de 2c+s+2t<=4: {sol}; solo (1,0,1) admite n>=4")
# (c,s,t) sin bloques grandes: n = c + s
need(all(t == 1 and (c, s) == (1, 0) or t == 0 and c + s <= 3 for c, s, t in sol), "soluciones")

# a = 3: con triangulo y 4-ciclo L >= 7/12; sin 4-ciclos hay a lo sumo 7 y 9 aristas en 6 y 7 vertices (se comprueba n = 6 entero)
eq = tot = 0
for k in range(9, 16):
    for E in combinations(list(combinations(range(6), 2)), k):
        g = G(6, E); tot += 1
        if any(g.N[a] & g.N[b] for a, b in E) and any(len(g.N[a] & g.N[b]) > 1 for a, b in combinations(range(6), 2)): continue
        h = harm(spectrum(g)); need(h >= B3, "a=3, n=6"); eq += h == B3
need(eq == 10, "K_{3,3}"); say(f"4 a=3, n=6: {tot} grafos con >= 9 aristas, igualdad solo en los 10 etiquetados de K_{{3,3}}")
eq = tot = 0
for ad in grow(7):
    if sum(x.bit_count() for x in ad) < 24: continue
    tot += 1; g = G(7, [(a, b) for a in range(7) for b in range(a) if ad[a] >> b & 1]); h = harm(spectrum(g)); need(h >= B3, "a=3, n=7")
    if h == B3: need(g.m() == 12 and sorted(map(len, g.N)) == [3, 3, 3, 3, 4, 4, 4], "K_{3,4}"); eq += 1
need(eq == 35, "K_{3,4}"); say(f"4 a=3, n=7: {tot} sin triangulos con >= 12 aristas, 35 igualdades")
for a in (2, 3):                                     # reinsercion
    for s_ in range(a, a + 4):
        for S in combinations(range(a + s_), a):
            g = G(a + s_ + 1, bip(a, s_).E() + [(x, a + s_) for x in S]); C = spectrum(g)
            good = set(S) == set(range(a)) or (s_ == a and min(S) >= a)
            need((C == set(range(4, 2 * a + 1, 2))) == good and (good or 3 in C or 2 * a + 2 in C), "reinsercion")
say("4 reinsercion de un vertice de grado a en K_{a,s}, a = 2, 3")

# ---------------------------------------------------------------- 5. Bondy-Vince (contraste) y Paso 2
bv = 0
for _ in range(400):
    g = rnd(R.randint(4, 11), R.uniform(.3, .7))
    if min(map(len, g.N)) < 3: continue
    S = spectrum(g); need(any(x + 1 in S or x + 2 in S for x in S), "Bondy-Vince"); bv += 1
say(f"5 Bondy-Vince: {bv} grafos aleatorios de grado minimo >= 3")
fc = 0
for _ in range(400):
    g = rnd(R.randint(5, 10), R.uniform(.5, .9))
    if min(map(len, g.N)) >= 4: need(len(spectrum(g)) >= 3, "(F)"); fc += 1
need(len(spectrum(bip(4, 4))) == 3, "(F) es justo en K_{4,4}"); say(f"5 hecho (F): {fc} grafos; K_{{4,4}} da exactamente 3")
need(all(set(spectrum(G(4, E))) & {3, 4} for k in (4, 5, 6) for E in combinations(list(combinations(range(4), 2)), k)),
     "orden 4 con 4 aristas")

# ---------------------------------------------------------------- 6. W(3) menos un camino de tres vertices
g = w3(); need(girth(g) == 8 and set(map(len, g.N)) == {4}, "W(3): cintura y grado")
x = 0; y = min(g.N[0]); z = min(g.N[y] - {0}); gone = {x, y, z}
keep = [v for v in range(80) if v not in gone]; ix = {v: i for i, v in enumerate(keep)}
h = G(77, [(ix[a], ix[b]) for a, b in g.E() if a in ix and b in ix])
need(h.m() == 150 and girth(h) == 8, "77 vertices"); say("6 W(3) menos un camino: 77 vertices, 150 aristas, cintura 8 (calculada)")
g = pg(5); need(g.n == 62 and g.m() == 186 >= 3 * 59 and girth(g) == 6, "PG(2,5)")
h = g; keep = list(range(62)); best = 62
while True:                                          # quitar vertices de grado minimo mientras e >= 3(v-3)
    v = min(range(h.n), key=lambda x: len(h.N[x]))
    if h.m() - len(h.N[v]) < 3 * (h.n - 1 - 3): break
    h = G(h.n - 1, [(a - (a > v), b - (b > v)) for a, b in h.E() if v not in (a, b)])
need(girth(h) == 6, "cintura"); say(f"6 PG(2,5) recortado: {h.n} vertices, {h.m()} >= {3*(h.n-3)} aristas, cintura 6: limite del recuento en a=3, g=6")
say("TODO CORRECTO")
