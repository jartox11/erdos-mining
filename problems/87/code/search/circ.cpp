// circ patterns.g6 nmin nmax : circulant colourings avoiding each pattern
#include <bits/stdc++.h>
using namespace std; typedef unsigned long long u; 
struct P{int n; vector<vector<int>> back; string s;}; vector<P> ps;
int n; u nb[64];
bool rec(const P&p,int i,int*im,u used){ if(i==p.n) return true; u c=~used&((n==64)?~0ull:(1ull<<n)-1); for(int j:p.back[i]) c&=nb[im[j]]; while(c){int v=__builtin_ctzll(c);c&=c-1;im[i]=v; if(rec(p,i+1,im,used|1ull<<v))return true;} return false;}
bool has(const P&p){int im[16];im[0]=0;return rec(p,1,im,1);}
void setc(u m,int h){ for(int i=0;i<n;i++)nb[i]=0; for(int d=1;d<=h;d++) if(m>>(d-1)&1) for(int i=0;i<n;i++){nb[i]|=1ull<<((i+d)%n)|1ull<<((i+n-d)%n);} }
int main(int c,char**v){ ifstream f(v[1]); string s; while(getline(f,s)){P p;p.n=s[0]-63;p.s=s; vector<vector<int>>a(p.n,vector<int>(p.n)); int k=0; for(int j=1;j<p.n;j++)for(int i=0;i<j;i++,k++)if((s[1+k/6]-63)>>(5-k%6)&1)a[i][j]=a[j][i]=1;
  // order: greedy max back-degree
  vector<int> o; vector<char> in(p.n,0); for(int t=0;t<p.n;t++){int b=-1,bs=-1; for(int x=0;x<p.n;x++)if(!in[x]){int q=0,d=0;for(int y=0;y<p.n;y++){d+=a[x][y]; if(in[y])q+=a[x][y];} if(q*100+d>bs){bs=q*100+d;b=x;}} in[b]=1;o.push_back(b);} p.back.resize(p.n); for(int i=0;i<p.n;i++)for(int j=0;j<i;j++)if(a[o[i]][o[j]])p.back[i].push_back(j); ps.push_back(p);}
 for(n=atoi(v[2]);n<=atoi(v[3]);n++){int h=n/2; vector<long> cnt(ps.size()); vector<u> ex(ps.size()); u full=(1ull<<h)-1; map<vector<int>,int> dummy; int done=0;
  // multiplier canonicity: only masks minimal under units; and distance 1 class red
  vector<vector<int>> mult; for(int q=2;q<=h;q++) if(__gcd(q,n)==1){vector<int>m(h);for(int d=1;d<=h;d++){int e=q*d%n;m[d-1]=min(e,n-e)-1;}mult.push_back(m);}
  for(u m=0;m<=full;m++){ int pc=__builtin_popcountll(m); if(pc*2<h*0.5||pc*2>h*1.5) continue; u cm=full&~m; if(cm<m) continue; bool can=true; for(auto&q:mult){u r=0;for(u t=m;t;t&=t-1)r|=1ull<<q[__builtin_ctzll(t)]; if(r<m||(full&~r)<m){can=false;break;}} if(!can)continue;
   vector<char> ok(ps.size(),1); setc(m,h); for(size_t i=0;i<ps.size();i++) if(has(ps[i])) ok[i]=0; setc(cm,h); for(size_t i=0;i<ps.size();i++) if(ok[i]&&has(ps[i])) ok[i]=0; for(size_t i=0;i<ps.size();i++)if(ok[i]){cnt[i]++;ex[i]=m;} }
  printf("n=%d:",n); for(size_t i=0;i<ps.size();i++)printf(" %ld",cnt[i]); puts(""); for(size_t i=0;i<ps.size();i++) if(cnt[i])printf("  E %d %zu %s %llu\n",n,i,ps[i].s.c_str(),ex[i]); fflush(stdout);} }
