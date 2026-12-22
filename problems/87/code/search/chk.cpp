// circ patterns.g6 nmin nmax : circulant colourings avoiding each pattern
#include <bits/stdc++.h>
using namespace std; typedef unsigned long long u; 
struct P{int n; vector<vector<int>> back; string s;}; vector<P> ps;
int n; u nb[64];
bool rec(const P&p,int i,int*im,u used){ if(i==p.n) return true; u c=~used&((n==64)?~0ull:(1ull<<n)-1); for(int j:p.back[i]) c&=nb[im[j]]; while(c){int v=__builtin_ctzll(c);c&=c-1;im[i]=v; if(rec(p,i+1,im,used|1ull<<v))return true;} return false;}
bool has(const P&p){int im[16];for(int z=0;z<n;z++){im[0]=z; if(rec(p,1,im,1ull<<z))return true;} return false;}
void setc(u m,int h){ for(int i=0;i<n;i++)nb[i]=0; for(int d=1;d<=h;d++) if(m>>(d-1)&1) for(int i=0;i<n;i++){nb[i]|=1ull<<((i+d)%n)|1ull<<((i+n-d)%n);} }
int main(int c,char**v){ ifstream f(v[1]); string s; while(getline(f,s)){P p;p.n=s[0]-63;p.s=s; vector<vector<int>>a(p.n,vector<int>(p.n)); int k=0; for(int j=1;j<p.n;j++)for(int i=0;i<j;i++,k++)if((s[1+k/6]-63)>>(5-k%6)&1)a[i][j]=a[j][i]=1;
  // order: greedy max back-degree
  vector<int> o; vector<char> in(p.n,0); for(int t=0;t<p.n;t++){int b=-1,bs=-1; for(int x=0;x<p.n;x++)if(!in[x]){int q=0,d=0;for(int y=0;y<p.n;y++){d+=a[x][y]; if(in[y])q+=a[x][y];} if(q*100+d>bs){bs=q*100+d;b=x;}} in[b]=1;o.push_back(b);} p.back.resize(p.n); for(int i=0;i<p.n;i++)for(int j=0;j<i;j++)if(a[o[i]][o[j]])p.back[i].push_back(j); ps.push_back(p);}

 while(cin>>s){ n=s[0]-63; vector<u>A(n,0); int k=0; for(int j=1;j<n;j++)for(int i=0;i<j;i++,k++)if((s[1+k/6]-63)>>(5-k%6)&1){A[i]|=1ull<<j;A[j]|=1ull<<i;} printf("%d ",n); vector<char>ok(ps.size(),1); for(int c=0;c<2;c++){for(int i=0;i<n;i++)nb[i]=c?A[i]:(((1ull<<n)-1)&~A[i]&~(1ull<<i)); for(size_t i=0;i<ps.size();i++)if(ok[i]&&has(ps[i]))ok[i]=0;} for(size_t i=0;i<ps.size();i++)if(ok[i])printf("%zu,",i); printf(" %s\n",s.c_str()); fflush(stdout);} }
