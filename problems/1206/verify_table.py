"""Erdos #1206: ensambla y comprueba la tabla exacta a(N) para N0 <= N <= N1 a partir de
  data/tau_N.json            (testigo: conjunto de Sidon de tamano N - tau)         -> a(N) >= N - tau
  certs/lower_N<J>_T<T>.json (certificado de tau(J) >= T en cada salto J)            -> a(N) <= N - T para N >= J
usando que tau es no decreciente en N.  Solo biblioteca estandar; llama a check_cert.py.
Uso: python verify_table.py N0 N1     (escribe table_N0_N1.csv)"""
import sys, json, glob, re, io, contextlib
import check_cert
def main(N0,N1):
    certs={}
    for fn in glob.glob('certs/lower_N*_T*.json'):
        m=re.search(r'lower_N(\d+)_T(\d+)(_cond)?\.json',fn); J=int(m.group(1))
        if J not in certs or not m.group(3): certs[J]=(int(m.group(2)),fn)     # se prefiere el incondicional
    checked={}
    rows=[]; ok=True
    for N in range(N0,N1+1):
        w=json.load(open('data/tau_%d.json'%N)); tau=w['tau']
        with contextlib.redirect_stdout(io.StringIO()): check_cert.upper('data/tau_%d.json'%N)
        assert len(w['hitting_set'])==tau and w['N']==N
        # mejor cota inferior certificada disponible: max T sobre saltos J <= N
        best=max([(T,J,fn) for J,(T,fn) in certs.items() if J<=N],default=None)
        if best is None or best[0]<tau:
            print('N=%d: a(N) >= %d comprobado, pero falta certificado de tau >= %d'%(N,N-tau,tau)); ok=False; break
        T,J,fn=best
        assert T==tau, 'certificado contradice al testigo'
        if fn not in checked:
            with contextlib.redirect_stdout(io.StringIO()): cond=check_cert.lower(fn)
            if cond:
                # condicional a tau(J-1) >= T-1: debe estar ya certificado en la fila anterior (o ser el dato de partida)
                assert J==N, 'certificado condicional usado fuera de su salto'
                assert rows and rows[-1][0]==N-1 and rows[-1][2]>=T-1, 'falta la hipotesis tau(%d) >= %d'%(N-1,T-1)
            checked[fn]=True
        rows.append((N,N-tau,tau,J))
    with open('table_%d_%d.csv'%(N0,rows[-1][0] if rows else N0),'w') as f:
        f.write('N,a(N),tau(N),certificado_cota_superior_en_el_salto\n')
        for r in rows: f.write('%d,%d,%d,%d\n'%r)
    if rows: print('TABLA CERTIFICADA: N = %d..%d, a(%d) = %d, a(%d) = %d; %d certificados de salto, %d testigos'%(rows[0][0],rows[-1][0],rows[0][0],rows[0][1],rows[-1][0],rows[-1][1],len(checked),len(rows)))
    return ok
if __name__=="__main__": sys.exit(0 if main(int(sys.argv[1]),int(sys.argv[2])) else 1)
