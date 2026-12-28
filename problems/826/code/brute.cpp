// brute: divisor-count table to N+K, survivors after k<=j for n<=N (all n), and full solutions with tail k<=sqrt(n)+1
#include <bits/stdc++.h>
int main(int c,char**v){ long N=atol(v[1]); int K=60; long M=N+5000; std::vector<uint16_t> t(M+1,0);
 for(long d=1;d<=M;d++) for(long x=d;x<=M;x+=d) t[x]++;
 std::vector<long> ff(K+2,0); for(long n=1;n<=N;n++){ int f=0; for(int k=1;k<=K;k++) if(t[n+k]>2*k){f=k;break;} ff[f?f:K+1]++;
  if(!f){ bool ok=true; for(long k=K+1;k*k<=n+4*k && n+k<=M;k++) if(t[n+k]>2*k){ok=false;printf("late n=%ld k=%ld\n",n,k);break;} if(ok) printf("SOL %ld\n",n);} }
 printf("firstfail"); for(int k=1;k<=K+1;k++) if(ff[k]) printf(" %d:%ld",k,ff[k]); printf("\n"); }
