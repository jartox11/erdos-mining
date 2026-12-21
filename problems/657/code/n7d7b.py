# Erdős #657: ¿7 puntos sin isósceles con 7 distancias?  Una clase de isomorfismo por proceso.
# uso: python n7d7b.py enumerar   |   python n7d7b.py clase semilla intentos
import itertools, numpy as np, sys, json, os
V=range(7)
if sys.argv[1]=='enumerar':
    def matchings3(a):
        a=sorted(a)
        if not a: yield (); return
        x=a[0]
        for y in a[1:]:
            for m in matchings3([z for z in a if z not in (x,y)]): yield ((x,y),)+m
    sols=[]
    def rec(v,used,cur):
        if v==7: sols.append(tuple(cur)); return
        for m in matchings3([u for u in V if u!=v]):
            if any(e in used for e in m): continue
            rec(v+1,used|set(m),cur+[m])
    rec(0,frozenset(),[])
    perms=list(itertools.permutations(V))
    def norm(F,p): return tuple(sorted(tuple(sorted(tuple(sorted((p[a],p[b]))) for a,b in m)) for m in F))
    seen=set(); reps=[]
    for F in sols:
        k=norm(F,tuple(V))
        if k in seen: continue
        orb={norm(F,p) for p in perms}; seen|=orb; reps.append((min(orb),len(orb)))
    print(len(sols),'etiquetadas;',len(reps),'clases; tamaños de órbita',[r[1] for r in reps])
    json.dump([r[0] for r in reps],open('n7_clases.json','w'))
    sys.exit()
from scipy.optimize import least_squares
classes=json.load(open('n7_clases.json')); ci=int(sys.argv[1]); F=classes[ci]
rng=np.random.default_rng(int(sys.argv[2])); TR=int(sys.argv[3])
ia=np.array([[m[k][0] for k in range(3)] for m in F]); ib=np.array([[m[k][1] for k in range(3)] for m in F])
def resid(x):
    P=np.concatenate([[0,0,1,0],x]).reshape(7,2); d=((P[ia]-P[ib])**2).sum(-1)   # 7x3 distancias al cuadrado
    return np.concatenate([d[:,0]-d[:,1],d[:,1]-d[:,2]])
best=1e9; good=0; degen=0
for t in range(TR):
    x0=rng.normal(size=10)*rng.choice([0.6,1.2,2.5])
    s=least_squares(resid,x0,method='lm',max_nfev=500)
    P=np.concatenate([[0,0,1,0],s.x]).reshape(7,2)
    M=np.sqrt(((P[:,None]-P[None])**2).sum(-1)); mn=M[np.triu_indices(7,1)].min(); res=np.abs(s.fun).max()
    if mn<1e-2 or M.max()>1e3: continue
    best=min(best,res)
    if res<1e-11:
        iso=any((np.diff(np.sort(np.delete(M[p],p)))<1e-7).any() for p in range(7))
        if iso: degen+=1
        else: good+=1; print('SOLUCION clase',ci,json.dumps(P.tolist()),flush=True)
print('clase',ci,'intentos',TR,'mejor residuo no degenerado',best,'soluciones sin isósceles',good,'soluciones con isósceles',degen,flush=True)
