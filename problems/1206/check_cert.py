"""Comprobador independiente (solo biblioteca estandar, aritmetica entera exacta) de los certificados de #1206.
  python check_cert.py lower certs/lower_N374_T73.json     -> comprueba tau(N) >= T
  python check_cert.py upper data/tau_374.json             -> comprueba el testigo: tau(N) <= |H|, es Sidon
No importa nada de los demas scripts: las cuadruplas se recalculan aqui de otra manera."""
import sys, json
def cuadruplas(N):
    # todas las representaciones s = a^3 + b^3 (a <= b <= N), agrupadas ordenando la lista de sumas
    L=sorted((a*a*a+b*b*b,a,b) for a in range(1,N+1) for b in range(a,N+1))
    E=set(); i=0
    while i<len(L):
        j=i
        while j<len(L) and L[j][0]==L[i][0]: j+=1
        for p in range(i,j):
            for q in range(p+1,j):
                E.add(tuple(sorted({L[p][1],L[p][2],L[q][1],L[q][2]})))
        i=j
    return sorted(E)
def lower(fn):
    c=json.load(open(fn)); N=c['N']; T=c['T']; DEN=c['DEN']; tree=c['tree']; B=T-1
    E=cuadruplas(N); assert len(E)==c['edges']
    pos=0; nodes=0; leaves=0
    cond=bool(c.get('assume_out_N'))
    stack=[(frozenset(),frozenset({N}) if cond else frozenset())]
    while stack:
        D,K=stack.pop()
        assert pos<len(tree),'arbol truncado'
        nd=tree[pos]; pos+=1; nodes+=1
        assert not (D&K)
        if nd[0]=='b':
            v=nd[1]; assert isinstance(v,int) and 1<=v<=N and v not in D and v not in K
            stack.append((D,K|{v})); stack.append((D|{v},K))      # se desapila primero el hijo DENTRO
        elif nd[0]=='c':
            assert len(D)>B; leaves+=1
        elif nd[0]=='i':
            assert any(all(v in K for v in e) for e in E); leaves+=1     # una cuadrupla entera dentro de K
        elif nd[0]=='l':
            load={}; tot=0
            for k,num in nd[1].items():
                e=E[int(k)]; assert isinstance(num,int) and num>0
                assert not any(v in D for v in e)                   # arista aun no cubierta
                tot+=num
                for v in e:
                    if v not in K: load[v]=load.get(v,0)+num
            assert all(x<=DEN for x in load.values())               # dual viable
            assert len(D)*DEN+tot>B*DEN                              # |D| + sum y > T-1
            leaves+=1
        else: raise AssertionError('nodo desconocido')
    assert pos==len(tree),'sobran nodos'
    print('OK  %s : %stau(%d) >= %d, es decir a(%d) <= %d   [%d nodos, %d hojas, %d cuadruplas]'%(fn,('SI tau(%d) >= %d ENTONCES '%(N-1,T-1)) if cond else '',N,T,N,N-T,nodes,leaves,len(E)))
    return cond
def upper(fn):
    c=json.load(open(fn)); N=c['N']; H=set(c['hitting_set']); assert all(1<=v<=N for v in H)
    S=[v for v in range(1,N+1) if v not in H]
    sums=set()
    for i,a in enumerate(S):
        for b in S[i:]:
            s=a**3+b**3; assert s not in sums,'no es Sidon'; sums.add(s)
    print('OK  %s : Sidon con %d elementos entre los %d primeros cubos, es decir a(%d) >= %d'%(fn,len(S),N,N,len(S)))
if __name__=="__main__":
    (lower if sys.argv[1]=='lower' else upper)(sys.argv[2])
