// independent exhaustive search: candidate-list filtering, cross-ratio test. usage: n T K W EIS [file to compare] [minW filter]
const fs=require('fs');const [n,T,K,W,E]=process.argv.slice(2,7).map(Number);const file=process.argv[7];
// Points processed from the largest lexicographic down is avoided: origin = lexicographic minimum.
const C=[];for(let u=W;u>=0;u--)for(let v=W;v>=-W;v--){if(u==0&&v<=0)continue;if(E&&((u+v)%2))continue;C.push([u,v]);}
function im(a,b,c,d){ // Im[(a-c)(b-d)conj((a-d)(b-c))]
 const m=(x,y,z,w)=>[x*z-K*y*w,x*w+y*z];
 const p=m(a[0]-c[0],a[1]-c[1],b[0]-d[0],b[1]-d[1]),q=m(a[0]-d[0],a[1]-d[1],b[0]-c[0],b[1]-c[1]);
 return p[1]*q[0]-p[0]*q[1];}
const col=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])==(c[0]-a[0])*(b[1]-a[1]);
const bad=(a,b,c,d)=>im(a,b,c,d)==0&&!(col(a,b,c)&&col(a,b,d));
const d2=(a,b)=>(a[0]-b[0])**2+K*(a[1]-b[1])**2;
const out=[];
function rec(S,DS,cand){ if(S.length==n){out.push(S.map(p=>p.join()).sort().join(' '));return;}
 for(let i=0;i<cand.length;i++){ if(cand.length-i<n-S.length)break; const p=cand[i];
  const S2=S.concat([p]);const DS2=DS.map((s,j)=>{const t=new Set(s);t.add(d2(S[j],p));return t;});DS2.push(new Set(S.map(q=>d2(p,q))));
  if(DS2.some(s=>s.size>T))continue;
  const nc=[];
  outer:for(let k=i+1;k<cand.length;k++){const q=cand[k];const own=new Set();
   for(let j=0;j<S2.length;j++){const d=d2(q,S2[j]);own.add(d);if(DS2[j].size==T&&!DS2[j].has(d))continue outer;}
   if(own.size>T)continue;
   for(let a=0;a<S.length;a++)for(let b=a+1;b<S.length;b++)if(bad(S[a],S[b],p,q))continue outer;
   nc.push(q);}
  rec(S2,DS2,nc);}}
const t0=Date.now();rec([[0,0]],[new Set()],C);
let msg=`n=${n} T=${T} K=${K} W=${W} EIS=${E}: ${out.length} sets, ${(Date.now()-t0)/1000}s`;
if(file){const A=new Set();for(const l of fs.readFileSync(file,'utf8').split('\n')){const m=l.match(/K=(\d+) EIS=(\d).*P=(\[.*\])/);if(!m||+m[1]!=K||+m[2]!=E)continue;const P=JSON.parse(m[3]);if(P.every(p=>p[0]<=W&&Math.abs(p[1])<=W))A.add(P.map(p=>p.join()).sort().join(' '));}
 const B=new Set(out);msg+=` | file in box ${A.size}, equal ${A.size==B.size&&[...A].every(x=>B.has(x))}`;}
console.log(msg);
