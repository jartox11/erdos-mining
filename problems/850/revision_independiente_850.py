"""Comprobaciones independientes para #850 (escritas sin mirar check850.py, brute.py ni collect850.py).
  python revision_independiente_850.py bruta N K      -> criba completa: lista de y <= N con rad(y(y+1)(y+2)) < K*y
  python revision_independiente_850.py muestra f1 ... -> para cada linea "m r": comprueba rad(m) = r y que
        y = m, m-1, m-2 cumplen rad(y(y+1)(y+2)) >= 3y, con cotas inferiores propias de los radicales
        (division por todos los primos <= 31699 y el Lema 2 del WRITEUP)."""
import sys, math
def criba(n):
    s=bytearray([1])*(n+1); s[0:2]=b'\0\0'
    for i in range(2,math.isqrt(n)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return [i for i in range(n+1) if s[i]]
def bruta(N,K):
    M=N+2; rad=[1]*(M+1)
    for p in criba(M):
        for j in range(p,M+1,p): rad[j]*=p
    hits=[]; mn=(10**9,0)
    for y in range(1,N+1):
        R=rad[y]*rad[y+1]*rad[y+2]//(2 if y%2==0 else 1)
        if R<K*y: hits.append(y)
        if R*mn[1]<mn[0]*y or mn[1]==0: mn=(R,y)
    print('y <= %d con rad(y(y+1)(y+2)) < %d*y: %d valores; minimo de rad/y = %d/%d en y = %d'%(N,K,len(hits),mn[0],mn[1],mn[1]))
    print('  ',hits)
PR=criba(31699)
def rad_cota(n):
    """(cota inferior de rad(n), exacta?) para 1 <= n < 31700^4"""
    assert 1<=n<31700**4
    r=1
    for p in PR:
        if p*p>n: break
        if n%p==0:
            r*=p
            while n%p==0: n//=p
    if n==1: return r,True
    if n<31700**2: return r*n,True          # sin factores <= su raiz (o <= 31699): primo
    s=math.isqrt(n)
    if s*s==n: return r*s,True
    c=round(n**(1/3))
    for cc in (c-1,c,c+1):
        if cc>0 and cc**3==n: return r*cc,True
    return r*s*178,False                    # primo, pq, pqr o p^2 q: rad >= sqrt(31700 n) >= 178*floor(sqrt n)
def factores_pequenos(r):
    f=[]; x=r; p=2
    while p*p<=x:
        if x%p==0:
            f.append(p); x//=p
            assert x%p!=0, 'r no es libre de cuadrados'
        p+=1 if p==2 else 2
    if x>1: f.append(x)
    return f
def muestra(files):
    Y=10**18; n=0; tr=0; noexact=0; minratio=None
    for fn in files:
        for line in open(fn):
            if not line.strip(): continue
            m,r=map(int,line.split()); n+=1
            x=m
            for p in factores_pequenos(r):
                assert x%p==0
                while x%p==0: x//=p
            assert x==1 and m<=Y+2, 'rad(m) != r'
            for off in range(3):
                y=m-off
                if y<1 or y>Y: continue
                tr+=1; prod=1; ex=True
                for i in range(3):
                    if y+i==m: v,e=r,True
                    else: v,e=rad_cota(y+i)
                    prod*=v; ex=ex and e
                lim=3*y*(2 if y%2==0 else 1)
                assert prod>=lim, ('FALLO',y)
                if not ex: noexact+=1
    print('muestra: %d pares (m, rad) comprobados; %d ternas con rad(y(y+1)(y+2)) >= 3y (cota inferior); %d de ellas con algun radical solo acotado'%(n,tr,noexact))
if __name__=="__main__":
    if sys.argv[1]=='bruta': bruta(int(sys.argv[2]),int(sys.argv[3]))
    else: muestra(sys.argv[2:])
