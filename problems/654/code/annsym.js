// Erdős #654: recocido con simetría impuesta. Puntos (X, Y*sqrt(K))/..., X,Y enteros.
// uso: node annsym.js n T K radio grupo semilla iters
// grupos: C1, C2 (simetría central), D1 (espejo Y->-Y), D2 (ambos espejos), y para K=3 (retículo de Eisenstein, X≡Y mód 2): C3, D3
const n=+process.argv[2],T=+process.argv[3],K=+process.argv[4],RAD=+process.argv[5],G=process.argv[6],seed=+process.argv[7]||1,ITERS=+process.argv[8]||1e6;
let s=seed>>>0;function rnd(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}
function ri(a){return Math.floor(rnd()*a);}
const EIS=(G==='C3'||G==='D3');
const id=p=>p, neg=p=>[-p[0],-p[1]], my=p=>[p[0],-p[1]], mx=p=>[-p[0],p[1]];
const r120=p=>[(-p[0]-3*p[1])/2,(p[0]-p[1])/2], r240=p=>r120(r120(p));
const maps={C1:[id],C2:[id,neg],D1:[id,my],D2:[id,neg,my,mx],C3:[id,r120,r240],D3:[id,r120,r240,my,p=>r120(my(p)),p=>r240(my(p))]}[G];
function okpt(u,v){return Math.abs(u)<=RAD&&Math.abs(v)<=RAD&&(!EIS||((u+v)&1)===0);}
function randpt(){for(;;){let u=ri(2*RAD+1)-RAD,v=ri(2*RAD+1)-RAD;
  
  if(G==='D3'){const t=ri(RAD+1)*(rnd()<0.5?1:-1);const c=ri(3);let p=[2*t,0];if(c===1)p=r120(p);if(c===2)p=r240(p);u=p[0];v=p[1];}
  if(okpt(u,v))return[u,v];}}
function build(gens){const m=new Map();for(const g of gens)for(const f of maps){const p=f(g);m.set(p[0]+','+p[1],p);}return [...m.values()];}
function d2(p,q){const a=p[0]-q[0],b=p[1]-q[1];return a*a+K*b*b;}
function det3(a,b,c,d,e,f,g,h,i){return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g);}
function energy(P){const N=P.length;let e=0,sum=0;const R=[];
 for(let i=0;i<N;i++){const S=new Set();for(let j=0;j<N;j++)if(j!==i)S.add(d2(P[i],P[j]));R.push(S.size);e+=Math.max(0,S.size-T);sum+=S.size;}
 let c=0;
 for(let a=0;a<N;a++)for(let b=a+1;b<N;b++)for(let cc=b+1;cc<N;cc++){
  const p=P[a],q=P[b],r=P[cc];const x1=q[0]-p[0],y1=q[1]-p[1],x2=r[0]-p[0],y2=r[1]-p[1];
  if(x1*y2-x2*y1===0)continue;const s1=x1*x1+K*y1*y1,s2=x2*x2+K*y2*y2;
  for(let d=cc+1;d<N;d++){const t=P[d];const x3=t[0]-p[0],y3=t[1]-p[1];if(det3(s1,x1,y1,s2,x2,y2,x3*x3+K*y3*y3,x3,y3)===0)c++;}}
 return [10*e+6*c+0.05*sum+50*Math.abs(N-n),e,c,R];}
const found=new Set();
for(let rep=0;;rep++){
 let gens,P;const ng=Math.floor(n/maps.length),rest=n-ng*maps.length;
 for(;;){gens=[];for(let i=0;i<ng;i++)gens.push(randpt());if(rest===1)gens.push([0,0]);P=build(gens);if(P.length===n)break;}
 let [E,e,c,R]=energy(P);
 for(let it=0;it<ITERS;it++){
  const temp=2.0*Math.pow(1-it/ITERS,2)+0.15;
  const i=ri(ng),old=gens[i];let np;
  if(rnd()<0.5){np=[old[0]+ri(5)-2,old[1]+ri(5)-2];if(!okpt(np[0],np[1]))continue;}else np=randpt();
  gens[i]=np;const P2=build(gens);if(P2.length!==n){gens[i]=old;continue;}const [E2,e2,c2,R2]=energy(P2);
  if(E2<=E||rnd()<Math.exp((E-E2)/temp)){E=E2;e=e2;c=c2;R=R2;P=P2;
   if(e===0&&c===0&&P.length===n){const key=JSON.stringify(P.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]));if(!found.has(key)){found.add(key);console.log('FOUND n='+n+' T='+T+' k='+K+' G='+G+' R='+R.join(',')+' P='+key);}break;}
  }else gens[i]=old;
 }
 if(rep%10===9)console.error('rep',rep,'lastE',E.toFixed(2),'found',found.size);
}
