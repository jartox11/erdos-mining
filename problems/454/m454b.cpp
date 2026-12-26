// Erdos #454, engine B (independent of engine A): ordered stream of primes.
// Segments are sieved in parallel (byte sieve over odd numbers) and consumed strictly in
// order, so every prime gets its global index p_1=2, p_2=3, ... directly. A ring buffer
// keeps the last 2W+1 primes; the centre prime is a candidate if
// p_{n+i}+p_{n-i}-2p_n > T for every 1<=i<=min(W,n-1). Exact primes p_k with k % S == 1 are
// stored in a flat table. Phase 2 bounds blocks of offsets with that table (monotonicity of
// p_k) and evaluates the others prime by prime with a fresh sieve.
// Usage: m454b N T W threads   -> prints RECORD lines (strict prefix maxima of M_n above T)
#include <bits/stdc++.h>
#include <omp.h>
using namespace std; typedef uint64_t u64; typedef int64_t i64;
static vector<u64> sp; // odd sieving primes
static const u64 S=4096, BL=32768, SEG=1ULL<<26; // SEG numbers per segment
static void primes_in(u64 lo,u64 hi,vector<u64>&out){ // [lo,hi)
  out.clear(); if(lo<=2&&2<hi) out.push_back(2);
  if(lo<3) lo=3; if(!(lo&1)) lo++; if(lo>=hi) return;
  u64 n=(hi-lo+1)/2; vector<unsigned char> f(n,1);
  for(u64 p:sp){ if(p*p>=hi) break; u64 s=max(p*p,((lo+p-1)/p)*p); if(!(s&1)) s+=p; for(u64 j=(s-lo)>>1;j<n;j+=p) f[j]=0; }
  for(u64 j=0;j<n;j++) if(f[j]) out.push_back(lo+2*j);
}
int main(int argc,char**argv){
  u64 N=strtoull(argv[1],0,10); i64 T=atoll(argv[2]); u64 W=strtoull(argv[3],0,10); int th=atoi(argv[4]);
  omp_set_num_threads(th);
  u64 K=2*N+2; // need p_1..p_K
  long double lk=logl((long double)K); u64 X=(u64)(K*(lk+logl(lk)))+1000000; // p_k < k(ln k+ln ln k), k>=6
  { u64 r=(u64)sqrtl((long double)X)+2; vector<char> c(r+1,1); for(u64 i=2;i<=r;i++) if(c[i]){ if(i>2) sp.push_back(i); for(u64 j=i*i;j<=r;j+=i) c[j]=0; } }
  vector<u64> tab; tab.reserve(K/S+2); // tab[t] = p_{t*S+1}
  u64 R=2*W+1; vector<u64> ring(R); u64 cnt=0; // primes seen
  struct C{u64 n,p; i64 m; u64 am;}; vector<C> cand;
  u64 nseg=(X+SEG-1)/SEG; bool stop=false; double t0=omp_get_wtime();
  auto centre=[&](){ // ring holds p_{cnt-2W}..p_{cnt}; centre index n=cnt-W
    u64 n=cnt-W; if(n<2||n>N) return; u64 c=(n-1)%R; i64 pn=ring[c]; u64 lim=min(W,n-1); i64 m=INT64_MAX; u64 am=0;
    for(u64 i=1;i<=lim;i++){ i64 v=(i64)(ring[(n-1+i)%R]+ring[(n-1-i)%R])-2*pn; if(v<=T) return; if(v<m){m=v;am=i;} }
    cand.push_back({n,(u64)pn,m,am}); };
  #pragma omp parallel for ordered schedule(dynamic,1)
  for(i64 s=0;s<(i64)nseg;s++){
    vector<u64> loc; if(!stop) primes_in((u64)s*SEG,(u64)(s+1)*SEG,loc);
    #pragma omp ordered
    { if(!stop) for(u64 p:loc){ cnt++; ring[(cnt-1)%R]=p; if((cnt-1)%S==0) tab.push_back(p);
        if(cnt>2*W) centre(); else if(cnt<=W+1){} // small n handled below
        if(cnt>=K){stop=true;break;} }
      if(s%1024==0) fprintf(stderr,"B phase1 seg %lld/%llu %.0fs cand %zu\n",(long long)s,(unsigned long long)nseg,omp_get_wtime()-t0,cand.size()); }
  }
  if(cnt<K){fprintf(stderr,"not enough primes\n");return 1;}
  // small n (n <= 2W): direct
  { vector<u64> P; primes_in(0,1000000,P); // contains far more than 4W primes
    for(u64 n=2;n<=min<u64>(2*W,N);n++){ i64 m=INT64_MAX; u64 am=0; for(u64 i=1;i<n;i++){ i64 v=(i64)(P[n+i-1]+P[n-i-1])-2*(i64)P[n-1]; if(v<m){m=v;am=i;} }
      if(m>T) cand.push_back({n,P[n-1],m,am}); } }
  sort(cand.begin(),cand.end(),[](const C&a,const C&b){return a.n<b.n;});
  fprintf(stderr,"B phase1 %.0fs, %zu candidates\n",omp_get_wtime()-t0,cand.size());
  auto low=[&](u64 k)->u64{ return tab[(k-1)/S]; }; // p_k >= p_{floor} (exact table entry)
  auto exact=[&](u64 k,u64 len,vector<u64>&o){ u64 t=(k-1)/S; u64 k0=t*S+1; u64 lo=tab[t]; vector<u64> a,b; u64 need=k-k0+len; u64 w=max<u64>(need*48,1<<20);
    while(a.size()<need){ primes_in(lo,lo+w,b); a.insert(a.end(),b.begin(),b.end()); lo+=w; }
    o.assign(a.begin()+(k-k0),a.begin()+(k-k0)+len); };
  i64 best=T; vector<i64> M(cand.size()); vector<u64> AM(cand.size()); vector<char> ok(cand.size());
  for(size_t q0=0;q0<cand.size();q0+=1024){ size_t q1=min(cand.size(),q0+1024); i64 thr=best;
    #pragma omp parallel for schedule(dynamic,1)
    for(i64 q=q0;q<(i64)q1;q++){ u64 n=cand[q].n; i64 pn=cand[q].p, m=cand[q].m; u64 am=cand[q].am; vector<u64> A,Bv;
      for(u64 L=W+1;L<n&&m>thr;L+=BL){ u64 U=min(L+BL-1,n-1);
        if((i64)(low(n+L)+low(n-U))-2*pn>=m) continue;
        u64 len=U-L+1; exact(n+L,len,A); exact(n-U,len,Bv);
        for(u64 t=0;t<len;t++){ i64 v=(i64)(A[t]+Bv[len-1-t])-2*pn; if(v<m){m=v;am=L+t;} } }
      M[q]=m; AM[q]=am; ok[q]=m>thr; }
    for(size_t q=q0;q<q1;q++) if(ok[q]&&M[q]>best){best=M[q]; printf("RECORD n=%llu p=%llu M=%lld i=%llu\n",(unsigned long long)cand[q].n,(unsigned long long)cand[q].p,(long long)M[q],(unsigned long long)AM[q]); fflush(stdout);} }
  fprintf(stderr,"B done %.0fs\n",omp_get_wtime()-t0);
}
