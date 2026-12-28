// Engine A for Erdos #942 / OEIS A119242: h°(n) = #{powerful m: n^2<m<(n+1)^2}, m=a^2 b^3, b squarefree>=2,
// m in (n^2,(n+1)^2) <=> n = floor(a b^{3/2}).  Window [L,L+W): small b (<=T) by exact fixed-point stepping in a,
// large b (>T, so a small) by long double + exact 128-bit fallback, iterating b for each a.
// usage: e942a START END threads outdir   (chunks of 2^32 n; resumable: skips chunks already done)
#include <bits/stdc++.h>
#include <omp.h>
using namespace std; typedef unsigned long long u64; typedef __uint128_t u128; typedef unsigned char u8;
static u64 isqrt128(u128 x){u64 r=(u64)sqrtl((long double)x);while((u128)r*r>x)r--;while((u128)(r+1)*(r+1)<=x)r++;return r;}
static u64 icbrt128(u128 x){u64 r=(u64)cbrtl((long double)x);while((u128)r*r*r>x)r--;while((u128)(r+1)*(r+1)*(r+1)<=x)r++;return r;}
static inline u64 nexact(u64 a,u64 b){u128 m=(u128)a*a*b*b*b;return isqrt128(m);} // floor(a b^1.5) since m non-square
vector<u64> sqf; vector<u8> sqfbit; // sqfbit[b>>3] bit = squarefree
static inline bool issf(u64 b){return sqfbit[b>>3]>>(b&7)&1;}
int main(int c,char**v){
 u64 S=strtoull(v[1],0,10),E=strtoull(v[2],0,10);int T_=atoi(v[3]);string od=v[4];omp_set_num_threads(T_);
 const u64 CH=1ull<<32; const u64 W=1ull<<23;
 u64 B=icbrt128((u128)(E+1)*(E+1))+2; // b^3 < (n+1)^2
 sqfbit.assign(B/8+2,0xff); sqfbit[0]&=~3; // 0,1 excluded
 for(u64 p=2;p*p<=B;p++)for(u64 j=p*p;j<=B;j+=p*p)sqfbit[j>>3]&=~(1<<(j&7));
 fprintf(stderr,"sieve done B=%llu\n",B);
 for(u64 cs=S;cs<E;cs+=CH){u64 ce=min(E,cs+CH);char fn[512];snprintf(fn,512,"%s/c_%015llu_%015llu.txt",od.c_str(),cs,ce);
  if(FILE*f=fopen(fn,"r")){fclose(f);continue;}
  double t0=omp_get_wtime();u64 T=max<u64>(64,(u64)pow((double)ce,0.4)*2);
  vector<u64> sm; for(u64 b=2;b<=T&&b<=B;b++)if(issf(b))sm.push_back(b);
  vector<u128> sh(sm.size()); for(size_t i=0;i<sm.size();i++){u64 b=sm[i];u128 b3=(u128)b*b*b;u64 r=isqrt128(b3);
    // floor(sqrt(b3)*2^64) = isqrt(b3*2^128) : compute bitwise via long double then correct with u128? do: frac = (b3-r^2)/(sqrt(b3)+r) ; correct exactly below
    // exact: find F=floor(2^64*(sqrt(b3)-r)); condition (r*2^64+F)^2 <= b3*2^128.  use 256-bit compare via splitting
    long double fr=((long double)(u64)(b3-(u128)r*r))/(sqrtl((long double)b3)+r); u64 F=(u64)(fr*18446744073709551616.0L);
    auto le=[&](u64 F)->bool{ // (r+F/2^64)^2 <= b3  <=> r^2*2^128 + 2rF*2^64 + F^2 <= b3*2^128 <=> 2rF*2^64 + F^2 <= (b3-r^2)*2^128
      u128 d=b3-(u128)r*r; // need 2rF + F^2/2^64 <= d*2^64 ; compare high and low parts
      u128 x=(u128)2*r*F; u128 f2=(u128)F*F; u128 lhs_hi=(x>>64)+0; u128 lhs_lo=(x<<64>>64); // lhs = x*2^64 + f2 ; rhs = d*2^128
      u128 low=(lhs_lo<<64)+f2; u128 carry = (low< f2)?1:0; // lhs = (x>>64)*2^128 + (lhs_lo*2^64 + f2)
      u128 hi=lhs_hi+carry; return hi<d || (hi==d && low==0);};
    while(F>0&&!le(F))F--; while(F<~0ull&&le(F+1))F++; sh[i]=((u128)r<<64)|F;}
  array<u64,32> hist{}; vector<pair<u64,int>> big; u64 events=0;
  #pragma omp parallel
  {vector<u8> cnt(W); array<u64,32> h{}; vector<pair<u64,int>> bg; u64 ev=0;
   #pragma omp for schedule(dynamic,1)
   for(u64 L=cs;L<ce;L+=W){u64 R=min(ce,L+W);fill(cnt.begin(),cnt.end(),0);
    for(size_t i=0;i<sm.size();i++){u64 b=sm[i];u128 s=sh[i];u64 I=(u64)(s>>64),F=(u64)s;
      // smallest a with floor(a s)>=L : a0 = ceil(L/s) approx
      u64 a=(u64)((long double)L/((long double)b*sqrtl((long double)b))); if(a<1)a=1; if(a>1)a--;
      auto P=[&](u64 a)->u128{return ((u128)(a*I)<<64)+(u128)a*F;};
      u128 p=P(a); while((u64)(p>>64)<L){p+=s;a++;}
      u128 RR=(u128)R<<64;
      while(p<RR){u64 n=(u64)(p>>64); u64 fr=(u64)p; if(fr>=~0ull-a-2) n=nexact(a,b); if(n>=L&&n<R){cnt[n-L]++;ev++;} p+=s;a++;}
    }
    u64 T15=(u64)((long double)T*sqrtl((long double)T)); u64 A1=R/T15+2;
    for(u64 a=1;a<=A1;a++){ // b>T with a b^1.5 in [L,R): b >= (L/a)^{2/3}
      long double lo=powl((long double)L/a,2.0L/3), hi=powl((long double)R/a,2.0L/3);
      u64 b0=max<u64>(T+1,(u64)lo>2?(u64)lo-2:2), b1=(u64)hi+2; if(b1>B)b1=B;
      for(u64 b=b0;b<=b1;b++){if(!issf(b))continue; long double x=(long double)a*b*sqrtl((long double)b); u64 n=(u64)x; long double fr=x-n;
        if(fr<1e-4L||fr>1-1e-4L) n=nexact(a,b); if(n>=L&&n<R){cnt[n-L]++;ev++;}}
    }
    for(u64 i=0;i<R-L;i++){int k=cnt[i];h[min(k,31)]++;if(k>=10)bg.push_back({L+i,k});}
   }
   #pragma omp critical
   {for(int k=0;k<32;k++)hist[k]+=h[k];big.insert(big.end(),bg.begin(),bg.end());events+=ev;}
  }
  sort(big.begin(),big.end()); string tmp=string(fn)+".tmp"; FILE*f=fopen(tmp.c_str(),"w");
  fprintf(f,"range %llu %llu events %llu time %.1f T %llu\nhist",cs,ce,events,omp_get_wtime()-t0,T);for(int k=0;k<32;k++)fprintf(f," %llu",hist[k]);fprintf(f,"\n");
  for(auto&x:big)fprintf(f,"n %llu %d\n",x.first,x.second); fclose(f); rename(tmp.c_str(),fn);
  fprintf(stderr,"chunk %llu done %.1fs ev %llu max>=13:%d\n",cs,omp_get_wtime()-t0,events,(int)count_if(big.begin(),big.end(),[](auto&x){return x.second>=13;}));
 }
}
