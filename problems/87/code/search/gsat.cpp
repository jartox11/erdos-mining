// sat patfile idx m b f seed tlimit : CEGAR over colourings of K_{mb+f} invariant under Z_m (b free orbits, f fixed pts)
// idx = -1: avoid all patterns in file simultaneously
#include <bits/stdc++.h>
#include "cadical.hpp"
using namespace std; typedef unsigned long long u;
struct P{int n; vector<vector<int>> back; string s;}; vector<P> ps; int n; u nb[64]; int var[64][64]; mt19937 rng;
vector<vector<int>> found; int lim; int im[16],colr;
long nodes; 
bool rec(const P&p,int i,u used){ if(i==p.n){ set<int> S; for(int x=0;x<p.n;x++)for(int j:p.back[x])S.insert(var[im[x]][im[j]]); found.emplace_back(S.begin(),S.end()); return true;}
 u c=~used&((1ull<<n)-1); for(int j:p.back[i])c&=nb[im[j]]; if(!c)return false; int r=rng()%n; // random rotation of candidate order
 for(int half=0;half<2;half++){u d=half? c&((1ull<<r)-1): c&~((1ull<<r)-1); while(d){int v=__builtin_ctzll(d);d&=d-1;im[i]=v; if(rec(p,i+1,used|1ull<<v))return true;}} return false;}
int main(int c,char**v){ ifstream f(v[1]); string s; while(getline(f,s)){P p;p.n=s[0]-63;p.s=s; vector<vector<int>>a(p.n,vector<int>(p.n)); int k=0; for(int j=1;j<p.n;j++)for(int i=0;i<j;i++,k++)if((s[1+k/6]-63)>>(5-k%6)&1)a[i][j]=a[j][i]=1;
  vector<int> o; vector<char> in(p.n,0); for(int t=0;t<p.n;t++){int b=-1,bs=-1; for(int x=0;x<p.n;x++)if(!in[x]){int q=0,d=0;for(int y=0;y<p.n;y++){d+=a[x][y]; if(in[y])q+=a[x][y];} if(q*100+d>bs){bs=q*100+d;b=x;}} in[b]=1;o.push_back(b);} p.back.resize(p.n); for(int i=0;i<p.n;i++)for(int j=0;j<i;j++)if(a[o[i]][o[j]])p.back[i].push_back(j); ps.push_back(p);}

 int idx=atoi(v[2]),seed=atoi(v[3]); double tl=atof(v[4]); if(idx>=0){P q=ps[idx];ps={q};} string name; int g; cin>>name>>n>>g; vector<pair<int,vector<int>>> G(g); for(auto&x:G){cin>>x.first; x.second.resize(n); for(int&y:x.second)cin>>y;}
 rng.seed(seed); int nv=0; memset(var,0,sizeof var); bool conf=false;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(!var[i][j]){ nv++; var[i][j]=var[j][i]=nv; vector<pair<int,int>> q{{i,j}}; while(q.size()){auto [x,y]=q.back();q.pop_back(); for(auto&h:G){int X=h.second[x],Y=h.second[y],l=var[x][y]*h.first; if(!var[X][Y]){var[X][Y]=var[Y][X]=l;q.push_back({X,Y});} else if(var[X][Y]!=l)conf=true;}}}
 if(conf){printf("CONFLICT %s\n",name.c_str());return 0;}
 vector<int> starts; {vector<char> sn(n,0); for(int i=0;i<n;i++)if(!sn[i]){starts.push_back(i); vector<int>q{i};sn[i]=1; while(q.size()){int x=q.back();q.pop_back();for(auto&h:G)if(!sn[h.second[x]]){sn[h.second[x]]=1;q.push_back(h.second[x]);}}}}
 CaDiCaL::Solver S; S.set("seed",seed); S.set("phase",seed&1); S.set("quiet",1); auto t0=chrono::steady_clock::now(); long it=0,cl=0; set<vector<int>> seen;
 while(true){ double el=chrono::duration<double>(chrono::steady_clock::now()-t0).count(); if(el>tl){printf("TIME %s n=%d nv=%d idx=%d it=%ld cl=%ld\n",name.c_str(),n,nv,idx,it,cl);return 2;}
  it++; struct T:CaDiCaL::Terminator{chrono::steady_clock::time_point t0;double tl;bool terminate(){return chrono::duration<double>(chrono::steady_clock::now()-t0).count()>tl;}} t; t.t0=t0;t.tl=tl; S.connect_terminator(&t); int r=S.solve(); S.disconnect_terminator(); if(r==20){printf("UNSAT %s n=%d nv=%d idx=%d it=%ld cl=%ld t=%.0f\n",name.c_str(),n,nv,idx,it,cl,el);return 0;} if(r!=10)continue;
  vector<char> val(nv+1); for(int i=1;i<=nv;i++)val[i]=S.val(i)>0; bool any=false; found.clear(); vector<vector<int>> add;
  auto V=[&](int l)->int{return l>0?val[l]:!val[-l];}; for(int col=0;col<2;col++){ colr=col; for(int i=0;i<n;i++){nb[i]=0;for(int j=0;j<n;j++)if(i!=j&&V(var[i][j])==col)nb[i]|=1ull<<j;} for(auto&p:ps) for(int rep=0;rep<(ps.size()>1?1:4);rep++) for(int s0:starts){im[0]=s0; bool g=rec(p,1,1ull<<s0); if(!g&&rep==0)continue; if(!g)break; any=true;} }
  if(!any){ // full verification happened: every start tried rep 0
   printf("SAT %s n=%d nv=%d idx=%d it=%ld t=%.0f ",name.c_str(),n,nv,idx,it,el); string g; g+=char(63+n); int acc=0,k=0; for(int j=1;j<n;j++)for(int i=0;i<j;i++){acc=acc*2+V(var[i][j]); if(++k==6){g+=char(63+acc);acc=k=0;}} if(k)g+=char(63+(acc<<(6-k))); puts(g.c_str()); return 0;}
  for(auto&q:found) if(seen.insert(q).second){ bool tau=false; for(int x:q)if(binary_search(q.begin(),q.end(),-x))tau=true; if(tau)continue; for(int x:q)S.add(x); S.add(0); for(int x:q)S.add(-x); S.add(0); cl+=2;} } }
