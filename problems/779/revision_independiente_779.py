"""Verificador independiente de los registros de #779 (escrito sin mirar verify779.py).
Solo biblioteca estandar.  Uso: python revision_independiente_779.py archivo.jsonl [procesos]
Para cada registro comprueba, a partir del enunciado del WRITEUP:
  - 'trial': p primo, p_n < p < P_n, P_n + p primo, ambos por division entre todos los primos <= raiz.
  - 'bls'  : p = Q*k + 1 con Q = p_1...p_j, p_n < p < P_n, y para x = p y x = P_n + p:
        F = parte de x-1 formada por p_1..p_j (cada uno debe dividir), R = (x-1)/F, F par, gcd(F,R)=1,
        x <= 2F^3, R = 2F s + r (0 <= r < 2F) con s = 0 o r^2 - 8s no cuadrado,
        y para cada primo q | F un par (a, grupo) con a^(x-1) = 1 (mod x) y gcd(a^((x-1)/q) - 1, x) = 1."""
import sys, json, math
from multiprocessing import Pool
def criba(n):
    s=bytearray([1])*(n+1); s[0:2]=b'\0\0'
    for i in range(2,int(n**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return [i for i in range(n+1) if s[i]]
PR=criba(5_000_000)
def primo_por_division(x):
    assert x<PR[-1]**2
    r=math.isqrt(x)
    for q in PR:
        if q>r: return x>1
        if x%q==0: return False
def potencias(base, qs, x):
    """devuelve {q: base^(prod(qs)/q) mod x} con un arbol de productos"""
    if len(qs)==1: return {qs[0]: base}
    m=len(qs)//2; A=qs[:m]; B=qs[m:]
    pa=math.prod(A); pb=math.prod(B)
    out=potencias(pow(base,pb,x),A,x); out.update(potencias(pow(base,pa,x),B,x)); return out
def bls(x, j, cert):
    F=1; y=x-1
    for q in PR[:j]:
        assert y%q==0, ('no divide',q)
        while y%q==0: y//=q; F*=q
    R=y
    assert F%2==0 and math.gcd(F,R)==1 and F*R==x-1
    assert x<=2*F**3
    s,r=divmod(R,2*F)
    if s!=0:
        d=r*r-8*s
        assert d<0 or math.isqrt(d)**2!=d
    cubiertos=set(); acc=1
    for a,grupo in cert:
        assert isinstance(a,int) and 1<a<x-1 and len(grupo)>0 and len(set(grupo))==len(grupo)
        for q in grupo: assert q in PR[:j] and q not in cubiertos
        g=math.prod(grupo)
        base=pow(a,(x-1)//g,x)
        for q,b in potencias(base,list(grupo),x).items():
            assert pow(b,q,x)==1                     # a^(x-1) = 1
            acc=acc*(b-1)%x
        cubiertos|=set(grupo)
    assert cubiertos==set(PR[:j]), 'faltan primos'
    assert math.gcd(acc,x)==1
def uno(linea):
    r=json.loads(linea); n=r['n']
    try:
        assert isinstance(n,int) and n>=2
        P=math.prod(PR[:n]); pn=PR[n-1]
        if r['method']=='trial':
            p=r['p']; assert n<=12 and pn<p<P and primo_por_division(p) and primo_por_division(P+p)
        elif r['method']=='bls':
            j=r['j']; k=r['k']; assert isinstance(j,int) and isinstance(k,int) and 1<=j<=n and k>=1
            Q=math.prod(PR[:j]); p=Q*k+1
            assert pn<p<P
            bls(p,j,r['cert_p']); bls(P+p,j,r['cert_N'])
        else: raise AssertionError('metodo')
        return (n,True,'')
    except AssertionError as e:
        return (n,False,repr(e))
if __name__=="__main__":
    L=[l for l in open(sys.argv[1]) if l.strip()]
    with Pool(int(sys.argv[2]) if len(sys.argv)>2 else 4) as pool: res=pool.map(uno,L,chunksize=4)
    ok=sorted(n for n,g,_ in res if g); bad=[(n,m) for n,g,m in res if not g]
    print('registros',len(res),'validos',len(ok),'invalidos',bad[:10])
    if ok:
        falt=[n for n in range(2,max(ok)+1) if n not in set(ok)]
        print('n validos: de %d a %d; huecos: %s'%(ok[0],max(ok),falt))
        c=2
        while c in set(ok): c+=1
        print('rango contiguo verificado: 2..%d'%(c-1))
