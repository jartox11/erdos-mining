// stdin graph6 -> keeps edge-5-critical graphs (chi=5, every edge deletion 4-colourable)
#include <bits/stdc++.h>
using namespace std; int n; unsigned a[16];
bool col(int v,int used,int K,unsigned*c){ if(v==n) return true; int m=min(used+1,K); for(int i=0;i<m;i++) if(!(a[v]&c[i])){c[i]|=1u<<v; if(col(v+1,max(used,i+1),K,c))return true; c[i]&=~(1u<<v);} return false;}
bool kc(int K){unsigned c[8]={0};return col(0,0,K,c);}
int main(){ string s; long in=0,out=0; while(getline(cin,s)){in++; n=s[0]-63; memset(a,0,sizeof a); int k=0; for(int j=1;j<n;j++)for(int i=0;i<j;i++,k++) if((s[1+k/6]-63)>>(5-k%6)&1){a[i]|=1u<<j;a[j]|=1u<<i;}
 if(kc(4))continue; bool ok=kc(5); for(int i=0;i<n&&ok;i++)for(int j=i+1;j<n&&ok;j++)if(a[i]>>j&1){a[i]^=1u<<j;a[j]^=1u<<i; if(!kc(4))ok=false; a[i]^=1u<<j;a[j]^=1u<<i;} if(ok){puts(s.c_str());out++;}} fprintf(stderr,"in %ld out %ld\n",in,out);}
