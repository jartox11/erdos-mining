// Simulated annealing: look for an n-set of integers in [-B,B] with no sum-free k-subset.
// "sum-free": no element equals a sum of two or more distinct other elements of the subset.
// usage: node anneal790.js n k B seed iters [init.json]
const [n,k,B,seed,iters]=process.argv.slice(2,7).map(Number);
let s=seed>>>0; function rnd(){s^=s<<13;s>>>=0;s^=s>>>17;s^=s<<5;s>>>=0;return s/4294967296;}
const subs=[]; (function rec(st,cur){ if(cur.length===k){subs.push(Int8Array.from(cur));return;} for(let i=st;i<n;i++){cur.push(i);rec(i+1,cur);cur.pop();}})(0,[]);
const byIdx=[]; for(let i=0;i<n;i++) byIdx.push([]);
subs.forEach((S,j)=>{ for(const i of S) byIdx[i].push(j); });
const sums=new Float64Array(1<<k), pc=new Int8Array(1<<k);
for(let m=1;m<(1<<k);m++) pc[m]=pc[m>>1]+(m&1);
const v=new Float64Array(k);
function sumfree(){ // uses v
  sums[0]=0; const full=1<<k;
  for(let m=1;m<full;m++){ const low=m&-m; const i=31-Math.clz32(low); sums[m]=sums[m^low]+v[i]; }
  for(let m=1;m<full;m++){ if(pc[m]<2) continue; const sm=sums[m];
    for(let t=0;t<k;t++){ if(!(m>>t&1) && v[t]===sm) return false; } }
  return true; }
const flag=new Uint8Array(subs.length);
function evalSub(A,j){ const S=subs[j]; for(let i=0;i<k;i++) v[i]=A[S[i]]; return sumfree()?1:0; }
let best=1e9;
for(let restart=0; restart<1000000; restart++){
  let A=[];
  if(process.argv[7] && restart===0){ A=JSON.parse(process.argv[7]); }
  while(A.length<n){ const x=Math.floor(rnd()*(2*B+1))-B; if(x!==0 && !A.includes(x)) A.push(x); }
  let c=0; for(let j=0;j<subs.length;j++){ flag[j]=evalSub(A,j); c+=flag[j]; }
  let T=3;
  for(let it=0; it<iters; it++){
    const i=Math.floor(rnd()*n); let x;
    if(rnd()<0.5){ x=A[i]+(rnd()<0.5?-1:1)*(1+Math.floor(rnd()*3)); } else x=Math.floor(rnd()*(2*B+1))-B;
    if(x<-B||x>B||A.includes(x)) continue;
    const old=A[i]; A[i]=x; const L=byIdx[i]; const nf=new Uint8Array(L.length); let d=0;
    for(let q=0;q<L.length;q++){ nf[q]=evalSub(A,L[q]); d+=nf[q]-flag[L[q]]; }
    if(d<=0 || rnd()<Math.exp(-d/T)){ c+=d; for(let q=0;q<L.length;q++) flag[L[q]]=nf[q];
      if(c<best){best=c;console.log(best,JSON.stringify(A.slice().sort((a,b)=>a-b)));} if(c===0){process.exit(0);} } else A[i]=old;
    T=Math.max(0.15,T*0.9995);
  }
}
