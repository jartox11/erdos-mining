"""Erdos #1206: certificado de la cota inferior tau(N) >= T  (equivale a a(N) <= N - T).
Arbol de ramificacion sobre vertices (v DENTRO del transversal / v FUERA) con hojas justificadas por una
solucion dual racional del programa lineal de recubrimiento (o por inviabilidad).  Las soluciones duales se
obtienen con HiGHS en coma flotante y se redondean a enteros / DEN; la validez la comprueba check_cert.py
con aritmetica entera exacta, sin SciPy.
Uso: python certify.py N T [out]  ->  certs/lower_N<N>_T<T>[_cond].json
'out': certificado CONDICIONAL a tau(N-1) >= T-1.  Si un transversal de [1..N] de tamano <= T-1 contuviera a N,
al quitar N quedaria un transversal de [1..N-1] de tamano <= T-2, imposible; luego se puede suponer N FUERA."""
import sys, json, time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from hitting import quads
DEN=10**6
sys.setrecursionlimit(100000)
def main(N,T,assume_out=False):
    B=T-1
    E=quads(N); nE=len(E)
    out=[]; stats=dict(nodes=0,leaves=0); t0=time.time()
    def node(D,K):
        stats['nodes']+=1
        if len(D)>B:
            out.append(['c']); stats['leaves']+=1; return
        res=[(i,[v for v in e if v not in K]) for i,e in enumerate(E) if not any(v in D for v in e)]
        if any(len(f)==0 for _,f in res):
            out.append(['i']); stats['leaves']+=1; return
        if not res:
            raise SystemExit('ERROR: existe un transversal de tamano %d <= %d: la cota es falsa'%(len(D),B))
        V=sorted(set(v for _,f in res for v in f)); ix={v:k for k,v in enumerate(V)}
        rows=[];cols=[]
        for r,(_,f) in enumerate(res):
            for v in f: rows.append(r); cols.append(ix[v])
        A=csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(res),len(V)))
        lp=linprog(np.ones(len(V)),A_ub=-A,b_ub=-np.ones(len(res)),bounds=(0,1),method='highs')
        y=np.maximum(-lp.ineqlin.marginals,0.0)
        load=A.T.dot(y); L=max(1.0,float(load.max()))*(1+1e-9)
        yi=np.floor(y*DEN/L).astype(np.int64)
        # comprobacion entera de viabilidad y del valor
        li=A.T.dot(yi)
        if li.max()<=DEN and len(D)*DEN+int(yi.sum())>B*DEN:
            out.append(['l',{str(res[r][0]):int(yi[r]) for r in range(len(res)) if yi[r]>0}]); stats['leaves']+=1; return
        # ramificar: entre los vertices con valor LP fraccionario, el de mayor grado (desempate: mas cerca de 1/2)
        deg=np.asarray(A.sum(axis=0)).ravel()
        frac=np.abs(lp.x-0.5)
        cand=[k for k in range(len(V)) if 1e-6<lp.x[k]<1-1e-6]
        if not cand: cand=list(range(len(V)))
        k=max(cand,key=lambda k:(deg[k],-frac[k])); v=V[k]
        out.append(['b',v])
        node(D|{v},K); node(D,K|{v})
        if stats['nodes']%500<2: print('  nodos',stats['nodes'],'%.0fs'%(time.time()-t0),flush=True)
    node(frozenset(),frozenset({N}) if assume_out else frozenset())
    json.dump(dict(problem='Erdos 1206',N=N,assume_out_N=bool(assume_out),requires=('tau(%d) >= %d'%(N-1,T-1) if assume_out else ''),claim='tau(N) >= %d, i.e. a(N) <= %d'%(T,N-T),T=T,DEN=DEN,edges=nE,
                   format="preorden: ['b',v] = ramifica en v (primero hijo v DENTRO, luego hijo v FUERA); ['l',{arista:num}] = hoja con dual y_e = num/DEN (aristas indexadas en la lista ordenada de cuadruplas); ['i'] = hoja inviable; ['c'] = hoja con |D| > T-1",
                   tree=out),open('certs/lower_N%d_T%d%s.json'%(N,T,'_cond' if assume_out else ''),'w'),separators=(',',':'))
    print('N',N,'T',T,'nodos',stats['nodes'],'hojas',stats['leaves'],'%.0fs'%(time.time()-t0),flush=True)
if __name__=="__main__": main(int(sys.argv[1]),int(sys.argv[2]),len(sys.argv)>3 and sys.argv[3]=="out")
