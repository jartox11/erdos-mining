# Erdős #657: ¿7 puntos sin isósceles con solo 7 distancias?  Enumeración de los patrones combinatorios
# (casi-1-factorizaciones de K7: 7 emparejamientos de 3 aristas) salvo isomorfismo y búsqueda numérica.
import itertools, numpy as np, sys
from scipy.optimize import least_squares
V=range(7)
def matchings3(avail):  # emparejamientos de 3 aristas disjuntas dentro del conjunto de 6 vértices 'avail'
    a=sorted(avail)
    if not a: yield (); return
    x=a[0]
    for y in a[1:]:
        rest=[z for z in a if z not in (x,y)]
        for m in matchings3(rest): yield ((x,y),)+m
sols=[]
def rec(v,used,cur):
    if v==7: sols.append(tuple(cur)); return
    for m in matchings3([u for u in V if u!=v]):
        if any(e in used for e in m): continue
        rec(v+1,used|set(m),cur+[m])
rec(0,frozenset(),[])
print('casi-1-factorizaciones etiquetadas (color i omite el vértice i):',len(sols))
perms=list(itertools.permutations(V))
def canon(F):
    best=None
    for p in perms:
        G=tuple(sorted(tuple(sorted(tuple(sorted((p[a],p[b]))) for a,b in m)) for m in F))
        if best is None or G<best: best=G
    return best
classes={}
seen=set()
for F in sols:
    key=tuple(sorted(tuple(sorted(m)) for m in F))
    if key in seen: continue
    c=canon(F); classes.setdefault(c,0)
    # marcar toda la órbita
    for p in perms:
        seen.add(tuple(sorted(tuple(sorted(tuple(sorted((p[a],p[b]))) for a,b in m)) for m in F)))
    classes[c]+=1
print('clases de isomorfismo:',len(classes))
rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 0)
TR=int(sys.argv[2]) if len(sys.argv)>2 else 300
for ci,F in enumerate(classes):
    def resid(x):
        P=np.concatenate([[0,0,1,0],x]).reshape(7,2); r=[]
        for m in F:
            d=[np.hypot(*(P[a]-P[b])) for a,b in m]; r+= [d[0]-d[1],d[1]-d[2]]
        return np.array(r)
    best=1e9; good=0
    for t in range(TR):
        x0=rng.normal(size=10)*1.5
        s=least_squares(resid,x0,method='lm',max_nfev=2000)
        P=np.concatenate([[0,0,1,0],s.x]).reshape(7,2)
        D=np.sqrt(((P[:,None]-P[None])**2).sum(-1)); mn=D[np.triu_indices(7,1)].min()
        res=np.abs(s.fun).max()
        if mn>1e-3 and res<best: best=res
        if mn>1e-3 and res<1e-10:
            cl=sorted(np.hypot(*(P[m[0][0]]-P[m[0][1]])) for m in F)
            if min(np.diff(cl))>1e-6: good+=1; print('  SOLUCION clase',ci,P.tolist())
    print('clase',ci,'mejor residuo (puntos distintos):',best,'soluciones',good,flush=True)
