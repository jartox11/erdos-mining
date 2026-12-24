// independent one-point extension: circumcentre route. p sees n old points in <=T classes, size<=3. Float candidates with tolerance (superset), no exact filter needed if none survive.
const fs=require('fs');const T=+process.argv[2],rm=process.argv[4]=='c';let sets=0,cands=0,surv=0,rec=0,gap=1;const s3=Math.sqrt(3);
function cnt(a){a.sort((x,y)=>x-y);let c=1;for(let i=1;i<a.length;i++){const g=(a[i]-a[i-1])/(1+a[i]);if(g>1e-9)c++;}return c;}
for(const l of fs.readFileSync(process.argv[3],'utf8').split('\n')){const m=l.match(/P=(\[.*\])/);if(!m)continue;const A=JSON.parse(m[1]).map(([u,v])=>[u,v*s3]);
 const list=rm?A.map((r,i)=>[A.filter((_,j)=>j!=i),r]):[[A,null]];
 for(const [P,r] of list){sets++;let ok=0;const B=[];const n=P.length;
  for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)B.push([P[j][0]-P[i][0],P[j][1]-P[i][1],(P[j][0]**2+P[j][1]**2-P[i][0]**2-P[i][1]**2)/2]);
  const seen=new Set();
  for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){const [a,b,c]=B[i],[d,e,f]=B[j],D=a*e-b*d;if(Math.abs(D)<1e-9)continue;
   const x=(c*e-b*f)/D,y=(a*f-c*d)/D,k=Math.round(x*1e6)+0+","+(Math.round(y*1e6)+0);if(seen.has(k))continue;seen.add(k);
   const ds=P.map(q=>(q[0]-x)**2+(q[1]-y)**2);if(Math.min(...ds)<1e-9)continue;if(cnt(ds.slice())>T)continue;cands++;
   if(P.some((q,t)=>cnt(P.filter((_,z)=>z!=t).map(w=>(w[0]-q[0])**2+(w[1]-q[1])**2).concat([ds[t]]))>T))continue;
   surv++;if(r&&Math.hypot(x-r[0],y-r[1])<1e-6)ok=1;}
  rec+=ok;}}
console.log({T,rm,sets,cands,survive_distance_conditions:surv,recovered:rec});
