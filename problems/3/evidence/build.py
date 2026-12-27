# build.py ROOT COMMIT JOBS : fetch closure at COMMIT into up/, compile in dependency order with plain lean
import re,os,sys,time,subprocess,urllib.request,hashlib,threading
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
root,C,J=sys.argv[1],sys.argv[2],int(sys.argv[3]); H=os.getcwd()
def rel(m): return m.replace('.','/')+'.lean'
def get(m):
    p=f'{H}/up/lean/{rel(m)}'
    if not os.path.exists(p):
        for k in range(4):
            try: b=urllib.request.urlopen(f'https://raw.githubusercontent.com/openai/math/{C}/lean/{rel(m)}',timeout=30).read(); break
            except Exception:
                if k==3: raise
                time.sleep(1)
        os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(b)
    b=open(p,'rb').read()
    return m,hashlib.sha256(b).hexdigest(),b.count(b'\n'),re.findall(r'^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?([\w.«»\']+)',b.decode(),re.M)
dep={};sha={};ln={};ext=set()
with ThreadPoolExecutor(32) as ex:
    fr={root}
    while fr:
        nx=set()
        for m,h,l,i in ex.map(get,fr):
            sha[m]=h;ln[m]=l;dep[m]={x for x in i if x.startswith('OAI.')};ext|={x for x in i if not x.startswith('OAI.')};nx|=dep[m]
        fr=nx-set(dep)
tag=root.split('.')[-3] if root.split('.')[-2]=='Results' else root.split('.')[-2]
open(f'{tag}.sha256','w',newline='\n').write(''.join(f'{sha[m]}  lean/{rel(m)}\n' for m in sorted(sha)))
print(len(dep),'modulos',sum(ln.values()),'lineas; externos',ext,flush=True)
L=f'{H}/ws'
P=[f'{L}/.lake/packages/{d}/.lake/build/lib/lean' for d in os.listdir(f'{L}/.lake/packages')]
env=dict(os.environ,LEAN_PATH=':'.join([f'{H}/out']+P),LEAN_NUM_THREADS='2')
lean='/root/.elan/toolchains/leanprover--lean4---v4.34.1/bin/lean'
os.makedirs(f'logs/{tag}',exist_ok=True)
def comp(m):
    o=f'{H}/out/{rel(m)[:-5]}.olean'
    if os.path.exists(o): return m,0,0
    os.makedirs(os.path.dirname(o),exist_ok=True);t=time.time()
    r=subprocess.run(['nice','-n','19',lean,'-R',f'{H}/up/lean','-o',o+'.tmp','-i',o[:-6]+'.ilean',f'{H}/up/lean/{rel(m)}']+OPT,env=env,capture_output=True,text=True,encoding='utf8')
    open(f'logs/{tag}/{m}.log','w',encoding='utf8').write(r.stdout+r.stderr)
    if r.returncode==0: os.replace(o+'.tmp',o)
    return m,r.returncode,time.time()-t
OPT=[a for a in sys.argv[4:]]
def freegb():
    for l in open('/proc/meminfo'):
        if l.startswith('MemAvailable'): return int(l.split()[1])/2**20
# height = longest chain of lines above a module: schedule critical path first
rev={m:[] for m in dep}
for m in dep:
    for d in dep[m]: rev[d].append(m)
hgt={}
def order():
    st=[];seen=set()
    for r in dep:
        stack=[(r,0)]
        while stack:
            x,k=stack.pop()
            if k==0:
                if x in seen: continue
                seen.add(x);stack.append((x,1));stack+=[(y,0) for y in rev[x] if y not in seen]
            else: st.append(x)
    return st
for m in order(): hgt[m]=ln[m]+max([hgt[y] for y in rev[m]],default=0)
left={m:len(dep[m]) for m in dep}
ready=[m for m in dep if not left[m]];run={};tries={};bad=[];nd=0;T=time.time();lt=0
print('camino critico',max(hgt.values()),'lineas',flush=True)
with ThreadPoolExecutor(J) as ex:
    while ready or run:
        ready.sort(key=lambda m:-hgt[m])
        while ready and len(run)<J and (freegb()>5 or not run):
            m=ready.pop(0);run[ex.submit(comp,m)]=m;time.sleep(.05)
        for f in wait(run,return_when=FIRST_COMPLETED,timeout=20).done:
            m=run.pop(f);_,rc,t=f.result()
            if rc:
                tries[m]=tries.get(m,0)+1;print('ERROR',m,rc,'intento',tries[m],flush=True)
                if tries[m]<3: ready.append(m)
                else: bad.append(m)
                continue
            nd+=1;lt+=ln[m]
            for y in rev[m]:
                left[y]-=1
                if not left[y]: ready.append(y)
            print(f'{nd}/{len(dep)} lineas {lt} {m} {t:.0f}s [{time.time()-T:.0f}s] libre {freegb():.0f}GB activos {len(run)}',flush=True)
print('FIN',nd,'de',len(dep),'errores',bad,f'{time.time()-T:.0f}s')
sys.exit(bool(bad))
