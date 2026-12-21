// Exhaustive search: all subsets A of the integer interval [-B, B] with |A| >= target that contain
// NO sum-free k-subset ("sum-free": no element equals a sum of two or more distinct other elements).
// Having no sum-free k-subset is hereditary, so a depth-first search over the elements in increasing
// order (include / exclude) with the lists F[j] of sum-free j-subsets (j < k) of the current set is exact.
// usage: node exhaust790.js B k target [maxprint]
const [B,k,target]=process.argv.slice(2,5).map(Number); const maxprint=Number(process.argv[5]||5);
const U=[]; for(let x=-B;x<=B;x++) U.push(x);
function sumfreeWith(S,x){ // S sum-free array, is S ∪ {x} sum-free?
  const v=S.concat([x]); const m=v.length; const full=1<<m; const sums=new Array(full); sums[0]=0;
  for(let q=1;q<full;q++){ const low=q&-q; const i=31-Math.clz32(low); sums[q]=sums[q^low]+v[i]; }
  for(let q=1;q<full;q++){ if((q&(q-1))===0) continue; const sm=sums[q]; for(let t=0;t<m;t++) if(!(q>>t&1) && v[t]===sm) return false; }
  return true; }
let count=0, nodes=0, maxsize=0, maxset=null; const found=[];
function dfs(pos,A,F){ nodes++;
  if(A.length>maxsize){maxsize=A.length;maxset=A.slice();}
  if(A.length>=target && pos===U.length){ count++; if(found.length<maxprint) found.push(A.slice()); }
  if(pos===U.length) return;
  if(A.length+(U.length-pos)<target) return;
  const x=U[pos];
  // include x
  let ok=true;
  for(const S of F[k-1]){ if(sumfreeWith(S,x)){ok=false;break;} }
  if(ok){ const NF=[F[0]]; for(let j=1;j<k;j++){ const L=F[j].slice(); for(const S of F[j-1]) if(sumfreeWith(S,x)) L.push(S.concat([x])); NF.push(L); }
    A.push(x); dfs(pos+1,A,NF); A.pop(); }
  dfs(pos+1,A,F);
}
const F0=[[[]]]; for(let j=1;j<k;j++) F0.push([]);
const t0=Date.now(); dfs(0,[],F0);
console.log(JSON.stringify({B,k,target,count,nodes,maxsize,maxset,found,seconds:(Date.now()-t0)/1000}));
