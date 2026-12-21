# Erdős #657: familias con una involución (espejo 'mir' o simetría central 'cen'), m pares de puntos, n = 2m.
# Tipos de arista: own_i (1 arista), same_ij, cross_ij (2 aristas cada uno).  Se enumeran todas las
# agrupaciones de los tipos en exactamente D clases que sean emparejamientos y se resuelve numéricamente.
# uso: python sympat.py mir|cen m D semilla arranques [mod rem]
import itertools, sys, json, numpy as np
from scipy.optimize import least_squares
kind=sys.argv[1]; m=int(sys.argv[2]); D=int(sys.argv[3]); rng=np.random.default_rng(int(sys.argv[4])); ST=int(sys.argv[5])
MOD=int(sys.argv[6]) if len(sys.argv)>6 else 1; REM=int(sys.argv[7]) if len(sys.argv)>7 else 0
types=[('o',i) for i in range(m)]+[(t,i,j) for i in range(m) for j in range(i+1,m) for t in 'sc']
sup=[frozenset(t[1:]) for t in types]; NT=len(types)
def pts(x):
    g=np.concatenate([[1.0,0.0],x]).reshape(m,2); return g
def len2(x):
    g=pts(x); out=[]
    for t in types:
        if t[0]=='o': out.append(4*g[t[1]][0]**2 if kind=='mir' else 4*(g[t[1]]@g[t[1]]))
        else:
            a,b=g[t[1]],g[t[2]]
            if kind=='mir': out.append(((a[0]-b[0])**2 if t[0]=='s' else (a[0]+b[0])**2)+(a[1]-b[1])**2)
            else: out.append(((a-b)@(a-b)) if t[0]=='s' else ((a+b)@(a+b)))
    return np.array(out)
# enumerar particiones de los tipos en D grupos con soportes disjuntos dentro de cada grupo
parts=[]
def rec(i,groups):
    if len(groups)>D: return
    if len(groups)+ (NT-i) < D: return
    if i==NT:
        if len(groups)==D: parts.append([list(g) for g in groups])
        return
    for g in groups:
        if all(not(sup[i]&sup[j]) for j in g):
            g.append(i); rec(i+1,groups); g.pop()
    groups.append([i]); rec(i+1,groups); groups.pop()
rec(0,[])
print('agrupaciones:',len(parts),flush=True)
def full_points(x):
    g=pts(x); return np.concatenate([g, g*np.array([-1.0,1.0]) if kind=='mir' else -g])
nsol=0
for pi,part in enumerate(parts):
    if pi%MOD!=REM: continue
    eqs=[(g[k],g[k+1]) for g in part for k in range(len(g)-1)]
    def F(x):
        L=len2(x); r=[L[a]-L[b] for a,b in eqs]; r+= [0.0]*max(0,len(x)-len(r)); return np.array(r)
    for st in range(ST):
        x0=rng.normal(size=2*m-2)*rng.choice([0.7,1.5])
        try: s=least_squares(F,x0,method='lm',max_nfev=300)
        except Exception: continue
        if np.abs(s.fun).max()>1e-10: continue
        P=full_points(s.x); n=len(P)
        M=np.sqrt(((P[:,None]-P[None])**2).sum(-1)); iu=np.triu_indices(n,1); d=M[iu]
        if d.min()<1e-3 or d.max()>1e3: continue
        iso=any((np.diff(np.sort(np.delete(M[p],p)))<1e-7).any() for p in range(n))
        if iso: continue
        nd=1+int((np.diff(np.sort(d))>1e-8).sum())
        nsol+=1; print('SOL patron',pi,'ndist',nd,[[types[i] for i in g] for g in part],'x=',json.dumps(s.x.tolist()),flush=True); break
print('fin soluciones',nsol)
