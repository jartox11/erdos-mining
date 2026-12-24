"""Floating-point experiment for section 5 (not a proof). usage: python discrete_experiment.py N seconds   (numpy, scipy)"""
import numpy as np, sys, time
from scipy.optimize import linprog, minimize_scalar
N=int(sys.argv[1]);TL=float(sys.argv[2]);rng=np.random.default_rng(0);k=np.arange(1,N+1)
t=np.linspace(3,6,20001)/N;v=2*(1-np.cos(np.outer(t,k))).sum(1);i=v.argmax()
r=minimize_scalar(lambda t:-2*(1-np.cos(t*k)).sum(),bounds=(t[max(i-1,0)],t[i+1]),method='bounded',options={'xatol':1e-14});LB=-r.fun;th=r.x
I=np.arange(N+1);D=np.abs(I[:,None]-I[None,:])
def law(X): # X: cols x (N+1)
    F=np.fft.rfft(X,2*N+2,axis=1);return np.fft.irfft(abs(F)**2,2*N+2,axis=1)[:,1:N+1]
def ascend(w,X,it):
    Q=np.r_[0,w][D]/2
    for _ in range(it):
        G=X@Q;X=X*G**2;X/=X.sum(1,keepdims=True)
    G=X@Q;return X,(X*G).sum(1)
w0=2*(1-np.cos(th*k));X=rng.random((400,N+1))**rng.integers(1,12,(400,1))+1e-9;X,_=ascend(w0,X/X.sum(1,keepdims=True),500)
C=X;L=law(C);c=w0.copy();t0=time.time();it=0
while 1:
    r=linprog(np.ones(len(C)),A_ub=-L.T,b_ub=-np.ones(N),method='highs');y=-r.ineqlin.marginals
    if it%10==0 or time.time()-t0>TL: print(N,it,'t%.0f'%(time.time()-t0),'phi',r.fun,'LB',LB,'exceso/N %.2e'%((r.fun-LB)/N),len(C),flush=True)
    if time.time()-t0>TL or r.fun-LB<1e-7*N:break
    keep=np.nonzero((r.x>1e-9)|(1-L@y<.02))[0];C=C[keep];L=L[keep];new=[]
    for al in(1,.4,.15,.04,.01):
        w=al*y+(1-al)*w0
        B=C[rng.integers(0,len(C),60)]+1e-5*rng.random((60,1));R=rng.random((60,N+1))**rng.integers(1,12,(60,1))+1e-9
        X=np.vstack([B,R]);X,_=ascend(w,X/X.sum(1,keepdims=True),400);new.append(X)
    X=np.vstack(new);X[X<1e-9]=0;C=np.vstack([C,X]);L=np.vstack([L,law(X)]);it+=1
s=r.x>1e-9
if len(sys.argv)>3:
    o=np.nonzero(s)[0]
    for i in o[np.argsort(-r.x[o])][:12]: print(round(r.x[i],3),[(j,round(z,3)) for j,z in enumerate(C[i]) if z>1e-4])
