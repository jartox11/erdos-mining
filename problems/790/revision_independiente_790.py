"""Comprobaciones independientes para #790 (escritas sin mirar prove790.py, verify790.js ni check_examples.py).
  python revision_independiente_790.py t2          -> Teorema 2 (A16) por fuerza bruta
  python revision_independiente_790.py caja B n k  -> busqueda exhaustiva: todo n-subconjunto de [-B,B]
                                                      contiene un k-subconjunto libre de sumas?
  python revision_independiente_790.py azar M      -> M conjuntos aleatorios de 11 enteros/reales estructurados
Definicion: B es libre de sumas si ningun t de B es suma de dos o mas elementos distintos de B menos t."""
import sys, itertools, random
from fractions import Fraction
def libre(B):
    B=list(B)
    for i,t in enumerate(B):
        resto=B[:i]+B[i+1:]
        sums={0:0}                       # suma -> minimo numero de sumandos
        for v in resto:
            for s,c in list(sums.items()):
                ns=s+v
                if ns not in sums or sums[ns]>c+1: sums[ns]=c+1
        # hay que saber si t se alcanza con >= 2 sumandos: recorrer subconjuntos (B es pequeno)
        for r in range(2,len(resto)+1):
            for S in itertools.combinations(resto,r):
                if sum(S)==t: return False
    return True
def g(A,k):
    """True si A contiene un k-subconjunto libre de sumas"""
    return any(libre(Q) for Q in itertools.combinations(A,k))
def t2():
    A=[-11,-10,-8,-6,-5,-4,-3,-2,-1,1,2,3,4,5,7,9]
    assert len(set(A))==16
    n6=sum(1 for Q in itertools.combinations(A,6) if libre(Q))
    n5=sum(1 for Q in itertools.combinations(A,5) if libre(Q))
    print('A16: 6-subconjuntos libres de sumas:',n6,'de 8008;  5-subconjuntos libres:',n5,'; ejemplo',
          next(Q for Q in itertools.combinations(A,5) if libre(Q)))
    assert n6==0 and n5>0
def caja(B,n,k):
    """DFS: construye conjuntos crecientes sin k-subconjunto libre de sumas (propiedad hereditaria) y
    busca el mayor tamano alcanzable dentro de [-B,B]."""
    U=list(range(-B,B+1)); best=[0,None]; nodes=[0]
    def rec(cur,start,frees):
        # frees[j] = lista de j-subconjuntos libres de sumas de cur (j<k)
        nodes[0]+=1
        if len(cur)>best[0]: best[0]=len(cur); best[1]=list(cur)
        if len(cur)+ (len(U)-start) < n: return
        for idx in range(start,len(U)):
            v=U[idx]
            nf=[list(x) for x in frees]; ok=True
            for j in range(k-1,0,-1):            # nuevos (j+1)-subconjuntos = j-subconjunto libre + v
                for Q in frees[j] if j<k else []:
                    pass
            new=[[] for _ in range(k)]
            new[1]=[(v,)]
            for j in range(1,k):
                for Q in frees[j]:
                    Q2=Q+(v,)
                    if libre(Q2):
                        if j+1==k: ok=False; break
                        new[j+1].append(Q2)
                if not ok: break
            if not ok: continue
            rec(cur+[v],idx+1,[frees[j]+new[j] for j in range(k)])
    rec([],0,[[] for _ in range(k)])
    print('[-%d,%d]: mayor conjunto sin %d-subconjunto libre de sumas tiene %d elementos (nodos %d); ejemplo %s'%(B,B,k,best[0],nodes[0],best[1]))
    print('  => todo conjunto de %d elementos de [-%d,%d] contiene uno: %s'%(n,B,B,best[0]<n))
def azar(M):
    random.seed(790); malos=0
    for it in range(M):
        modo=it%5
        if modo==0: A=random.sample(range(-15,16),11)
        elif modo==1: A=random.sample(range(-40,41),11)
        elif modo==2: A=random.sample(range(1,60),11)
        elif modo==3:
            c=random.choice([3,5,7,11]); A=random.sample([x for x in range(-30,31)],11)
        else: A=[Fraction(random.randint(-60,60),random.choice([1,2,3,4,6])) for _ in range(11)]
        if len(set(A))<11: continue
        if not g(sorted(A),5): malos+=1; print('CONTRAEJEMPLO',sorted(A))
    print('conjuntos aleatorios de 11 elementos probados:',M,' contraejemplos:',malos)
if __name__=="__main__":
    m=sys.argv[1]
    if m=='t2': t2()
    elif m=='caja': caja(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
    else: azar(int(sys.argv[2]))
