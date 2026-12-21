# Erdős #657: búsqueda numérica de n puntos sin isósceles con <= D distancias.
# familias: gen:n (sin simetría) | mir:m (m pares simétricos respecto del eje y) | cen:m (m pares con simetría central: solo sirve de prueba)
# uso: python fewdist.py familia D semilla intentos
import numpy as np, itertools, sys, json
from scipy.optimize import least_squares
fam=sys.argv[1].split(':'); D=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3])); TR=int(sys.argv[4])
def pts(x):
    if fam[0]=='gen': return np.concatenate([[0.0,0.0,1.0,0.0],x]).reshape(int(fam[1]),2)
    if fam[0]=='mir':
        m=int(fam[1]); g=np.concatenate([[1.0,0.0],x]).reshape(m,2)   # (x_i, y_i), primer par = (±1, 0)
        return np.concatenate([g, g*np.array([-1.0,1.0])])
npar={'gen':lambda:2*int(fam[1])-4,'mir':lambda:2*int(fam[1])-2}[fam[0]]()
n=len(pts(np.zeros(npar))); iu=np.triu_indices(n,1); E=len(iu[0])
def dist(x):
    P=pts(x); return np.sqrt(((P[iu[0]]-P[iu[1]])**2).sum(-1))
def cluster(v,k):
    o=np.argsort(v); s=v[o]; m=len(s)
    cs=np.concatenate([[0],np.cumsum(s)]); cs2=np.concatenate([[0],np.cumsum(s*s)])
    dp=np.full((k+1,m+1),1e18); arg=np.zeros((k+1,m+1),int); dp[0,0]=0
    for c in range(1,k+1):
        for j in range(c,m+1):
            i=np.arange(c-1,j); val=dp[c-1,i]+(cs2[j]-cs2[i]-(cs[j]-cs[i])**2/(j-i))
            b=int(np.argmin(val)); dp[c,j]=val[b]; arg[c,j]=i[b]
    lab=np.zeros(m,int); j=m
    for c in range(k,0,-1):
        i=arg[c,j]; lab[o[i:j]]=c-1; j=i
    return lab
def resid(x,lab):
    d=dist(x); r=[]
    for c in range(D):
        idx=np.nonzero(lab==c)[0]
        if len(idx)>1: r.extend(d[idx]-d[idx].mean())
    r.extend(0.05*np.maximum(0,0.2-d))
    return np.array(r)
seen=set()
for t in range(TR):
    x=rng.normal(size=npar)*rng.choice([0.8,1.5,2.5]); lab=cluster(dist(x),D)
    for it in range(40):
        try: s=least_squares(resid,x,args=(lab,),method='lm',max_nfev=400)
        except Exception: break
        x=s.x; lab2=cluster(dist(x),D)
        if (lab2==lab).all(): break
        lab=lab2
    d=dist(x)
    if d.min()<0.02 or d.max()>80: continue
    sd=np.sort(d); nd=1+int((np.diff(sd)>1e-7*sd[-1]).sum())
    if nd>D: continue
    # isósceles: dos aristas iguales con vértice común
    P=pts(x); M=np.sqrt(((P[:,None]-P[None])**2).sum(-1)); iso=False
    for p in range(n):
        v=np.sort(np.delete(M[p],p))
        if (np.diff(v)<1e-6*sd[-1]).any(): iso=True;break
    key=tuple(np.round(sd/sd[0],4))
    if key in seen: continue
    seen.add(key); print(t,'ndist',nd,'isosceles' if iso else 'SIN ISOSCELES',flush=True)
    if not iso: print('   x=',json.dumps(x.tolist()),flush=True)
print('fin',len(seen))
