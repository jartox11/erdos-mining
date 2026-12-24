// Erdős #654: recocido sobre puntos (u, v*sqrt(k)) con u,v enteros.
// Busca n puntos sin cuatro concíclicos con R(p) <= T para todo p.
// uso: node anneal654.js n T k radio semilla iteraciones [eis]
const n=+process.argv[2],T=+process.argv[3],K=+process.argv[4],RAD=+process.argv[5],seed=+process.argv[6]||1,ITERS=+process.argv[7]||2e6,EIS=process.argv[8]==='eis';
let s=seed>>>0;function rnd(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}
function ri(a){return Math.floor(rnd()*a);}
function okpt(u,v){return Math.abs(u)<=RAD&&Math.abs(v)<=RAD&&(!EIS||((u+v)&1)===0);}
function randpt(){for(;;){const u=ri(2*RAD+1)-RAD,v=ri(2*RAD+1)-RAD;if(okpt(u,v))return[u,v];}}
function d2(p,q){const a=p[0]-q[0],b=p[1]-q[1];return a*a+K*b*b;}
function Rvec(P){const R=[];for(let i=0;i<n;i++){const S=new Set();for(let j=0;j<n;j++)if(j!==i)S.add(d2(P[i],P[j]));R.push(S.size);}return R;}
// concíclicos: det de filas [u^2+K v^2, u, v, 1] = 0 y no colineales
function det3(a,b,c,d,e,f,g,h,i){return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g);}
function concyc(P){let c=0;
 for(let a=0;a<n;a++)for(let b=a+1;b<n;b++)for(let cc=b+1;cc<n;cc++){
  const p=P[a],q=P[b],r=P[cc];
  const x1=q[0]-p[0],y1=q[1]-p[1],x2=r[0]-p[0],y2=r[1]-p[1];
  const col=x1*y2-x2*y1; if(col===0)continue;
  const s1=x1*x1+K*y1*y1,s2=x2*x2+K*y2*y2;
  for(let d=cc+1;d<n;d++){const t=P[d];const x3=t[0]-p[0],y3=t[1]-p[1];const s3=x3*x3+K*y3*y3;
   if(det3(s1,x1,y1,s2,x2,y2,s3,x3,y3)===0)c++;}}
 // cuádruplas con los tres primeros colineales pero el conjunto no: no pueden ser concíclicas
 return c;}
function energy(P){const R=Rvec(P);let e=0,sum=0;for(const r of R){e+=Math.max(0,r-T);sum+=r;}const c=concyc(P);return [10*e+6*c+0.05*sum,e,c,R];}
let found=new Set();
for(let rep=0;;rep++){
 let P=[];while(P.length<n){const p=randpt();if(!P.some(q=>q[0]===p[0]&&q[1]===p[1]))P.push(p);}
 let [E,e,c,R]=energy(P);
 for(let it=0;it<ITERS;it++){
  const temp=2.0*Math.pow(1-it/ITERS,2)+0.15;
  const i=ri(n),old=P[i];let np;
  if(rnd()<0.6){const st=EIS?[[2,0],[-2,0],[1,1],[1,-1],[-1,1],[-1,-1]]:[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]];const d=st[ri(st.length)];np=[old[0]+d[0],old[1]+d[1]];}else np=randpt();
  if(!okpt(np[0],np[1])||P.some(q=>q[0]===np[0]&&q[1]===np[1]))continue;
  P[i]=np;const [E2,e2,c2,R2]=energy(P);
  if(E2<=E||rnd()<Math.exp((E-E2)/temp)){E=E2;e=e2;c=c2;R=R2;
   if(e===0&&c===0){const key=JSON.stringify(P.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]));if(!found.has(key)){found.add(key);console.log('FOUND n='+n+' T='+T+' k='+K+' R='+R.join(',')+' P='+key);}break;}
  }else P[i]=old;
 }
 if(rep%5===4)console.error('rep',rep,'lastE',E.toFixed(2),'found',found.size);
}
