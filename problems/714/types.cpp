// Reads connected graphs (graph6, n <= 40) on stdin.  For every graph K prints, once per distinct value,
//   n e S0 S1 S2
// where bit a of S_d is set iff one can delete d vertices of K and colour the components of the rest
// with colours A, B so that exactly a vertices get colour A.   The line count of the input goes to stderr.
#include <bits/stdc++.h>
using namespace std; typedef unsigned long long u64;
int n; u64 nb[64];
u64 sums(u64 alive){ u64 m=1; while(alive){ u64 c=alive&-alive,f=c; while(f){int v=__builtin_ctzll(f); f&=f-1; u64 w=nb[v]&alive&~c; c|=w; f|=w;}
  alive&=~c; m|=m<<__builtin_popcountll(c);} return m; }
int main(){ string s; set<array<u64,5>> S; long cnt=0;
 while(getline(cin,s)){ if(s.empty()||s[0]=='>')continue; cnt++; n=s[0]-63; memset(nb,0,sizeof nb); int k=0; u64 e=0;
  for(int j=1;j<n;j++)for(int i=0;i<j;i++,k++) if((s[1+k/6]-63)>>(5-k%6)&1){nb[i]|=1ull<<j;nb[j]|=1ull<<i;e++;}
  u64 all=(1ull<<n)-1,a=sums(all),b=0,c=0;
  for(int i=0;i<n;i++){ b|=sums(all&~(1ull<<i)); for(int j=0;j<i;j++) c|=sums(all&~(1ull<<i)&~(1ull<<j)); }
  S.insert({(u64)n,e,a,b,c}); }
 for(auto&t:S) printf("%llu %llu %llu %llu %llu\n",t[0],t[1],t[2],t[3],t[4]);
 fprintf(stderr,"%ld\n",cnt); }
