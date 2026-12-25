# Comprueba cada certificado de tabla-279.txt por aritmética directa (no comprueba las imposibilidades).
import sys,re
from sympy import primerange
last={};n=0
for l in open(sys.argv[1]):
    m=re.match(r'k=(\d+) A=(\d+) maxB=(\d+) .* cert ?(.*)$',l); 
    if not m: continue
    k,A,B=map(int,m.groups()[:3]); a=list(map(int,m[4].split()))
    ps=list(primerange(2,B//k+1)); assert len(a)==len(ps) and all(0<=r<p for r,p in zip(a,ps)),l
    for x in range(A,B+1): assert any(k*p<=x and x%p==r for p,r in zip(ps,a)),(k,A,B,x)
    if k in last: assert last[k][0]+1==A and last[k][1]<B,l
    last[k]=(A,B);n+=1
print(n,'certificados correctos; ultima fila por k:',last)
