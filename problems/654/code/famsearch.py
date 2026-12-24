# Erdős #654: búsqueda numérica en familias de pocos parámetros (agrupamiento tipo Lloyd + mínimos cuadrados).
# uso: python famsearch.py familia T semilla intentos    familias: ax:r:s:o  c3:m:o  c2:m:o  d1:m:a (m pares espejo, a puntos en el eje)  gen:n
import numpy as np, itertools, sys, json
from scipy.optimize import least_squares
fam=sys.argv[1].split(':'); k=int(sys.argv[2]); seed=int(sys.argv[3]); TR=int(sys.argv[4])
rng=np.random.default_rng(seed)
def pts(x):
    f=fam[0]
    if f=='ax':
        r,s,o=int(fam[1]),int(fam[2]),int(fam[3]); a=np.concatenate([[1.0],x[:r-1]]); c=x[r-1:r-1+s]; P=[]
        for t in a: P+= [[t,0],[-t,0]]
        for t in c: P+= [[0,t],[0,-t]]
        if o: P.append([0,0])
        return np.array(P)
    if f in('c3','c2'):
        m,o=int(fam[1]),int(fam[2]); g=np.concatenate([[1.0,0.0],x]).reshape(m,2); q=3 if f=='c3' else 2; P=[]
        for j in range(q):
            th=2*np.pi*j/q; Rm=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]); P+= list(g@Rm.T)
        if o: P.append(np.zeros(2))
        return np.array(P)
    if f=='d1':
        m,a=int(fam[1]),int(fam[2]); g=x[:2*m].reshape(m,2); ax=np.concatenate([[0.0,1.0][:max(0,min(a,2))],x[2*m:]])[:a] if a>=2 else x[2*m:2*m+a]
        P=[]
        for u,v in g: P+= [[u,v],[u,-v]]
        for t in ax: P.append([t,0])
        return np.array(P)
    if f=='gen':
        n=int(fam[1]); return np.concatenate([[0.0,0.0,1.0,0.0],x]).reshape(n,2)
def nparam():
    f=fam[0]
    if f=='ax': return int(fam[1])-1+int(fam[2])
    if f in('c3','c2'): return 2*int(fam[1])-2
    if f=='d1': m,a=int(fam[1]),int(fam[2]); return 2*m+(a-2 if a>=2 else a)
    if f=='gen': return 2*int(fam[1])-4
def dists(P): return np.sqrt(((P[:,None,:]-P[None,:,:])**2).sum(-1))
def cluster(v,k):
    o=np.argsort(v); s=v[o]; m=len(s)
    cs=np.concatenate([[0],np.cumsum(s)]); cs2=np.concatenate([[0],np.cumsum(s*s)])
    INF=1e18; dp=np.full((k+1,m+1),INF); arg=np.zeros((k+1,m+1),int); dp[0,0]=0
    for c in range(1,k+1):
        for j in range(c,m+1):
            i=np.arange(c-1,j); val=dp[c-1,i]+(cs2[j]-cs2[i]-(cs[j]-cs[i])**2/(j-i))
            b=int(np.argmin(val)); dp[c,j]=val[b]; arg[c,j]=i[b]
    lab=np.zeros(m,int); j=m
    for c in range(k,0,-1):
        i=arg[c,j]; lab[o[i:j]]=c-1; j=i
    return lab
def assign(P):
    n=len(P); D=dists(P); A=[]
    for p in range(n):
        idx=[q for q in range(n) if q!=p]; lab=cluster(D[p,idx],min(k,n-1))
        A.append(tuple(tuple(idx[t] for t in range(n-1) if lab[t]==c) for c in range(k)))
    return A
def resid(x,A):
    P=pts(x); D=dists(P); r=[]
    for p in range(len(P)):
        for cl in A[p]:
            if len(cl)>1:
                cl=list(cl); m=D[p,cl].mean(); r.extend(D[p,cl]-m)
    iu=np.triu_indices(len(P),1); r.extend(0.05*np.maximum(0,0.15-D[iu]))
    return np.array(r)
def cr(u,v): return u[0]*v[1]-u[1]*v[0]
def concyc(P,tol=1e-7):
    out=0
    for Q in itertools.combinations(range(len(P)),4):
        M=np.array([[P[i]@P[i],P[i][0],P[i][1],1] for i in Q])
        if abs(np.linalg.det(M))<tol*(1+np.abs(M).max()**2):
            a,b,c,d=[P[i] for i in Q]
            if not(abs(cr(b-a,c-a))<1e-6 and abs(cr(b-a,d-a))<1e-6): out+=1
    return out
seen={}; npar=nparam()
for t in range(TR):
    x=rng.normal(size=npar)*rng.choice([0.7,1.5,3.0]); P=pts(x); A=assign(P)
    for it in range(30):
        try: sol=least_squares(resid,x,args=(A,),method='lm',max_nfev=300)
        except Exception: break
        x=sol.x; A2=assign(pts(x))
        if A2==A: break
        A=A2
    P=pts(x); D=dists(P); iu=np.triu_indices(len(P),1)
    if D[iu].min()<0.03 or D[iu].max()>60: continue
    cnt=[1+int((np.diff(np.sort(np.delete(D[p],p)))>1e-7).sum()) for p in range(len(P))]
    if max(cnt)<=k:
        key=tuple(np.round(np.sort(D[iu]/D[iu].min()),4)); cc=concyc(P)
        if key not in seen:
            seen[key]=1; print(t,'counts',cnt,'concyclic4',cc,flush=True)
            if cc==0: print('  *** NO4 ***',json.dumps(x.tolist()),flush=True)
print('done',len(seen))
