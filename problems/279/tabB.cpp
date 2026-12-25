// Second, independent decision engine for F_k(A,B). Bitsets, fixed ascending prime order, no learned exclusions.
// Fix residues of p1<p2<... in order; prune when for some prefix [A,x] the uncovered count exceeds
// the sum over still-free primes p<=x/k of the largest class of p among uncovered n in [max(A,kp),x].
// When every remaining class has size <=1 the prefix condition is Hall's condition, hence exact.
#include <bitset>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <chrono>
using namespace std; typedef bitset<1024> BS;
int k,A,B; vector<int> P; vector<vector<BS>> C; unsigned long long nodes; int R[200];
bool rec(size_t i,const BS&U){ nodes++; if(U.none()){for(size_t j=i;j<P.size();j++)R[j]=0;return true;}
  vector<int> el; for(size_t b=U._Find_first();b<1024;b=U._Find_next(b)) el.push_back(b+A);
  vector<int> gain(el.size()+1,0); bool multi=false;
  vector<int> cnt; for(size_t j=i;j<P.size();j++){ int p=P[j],best=0; cnt.assign(p,0);
    for(size_t e=lower_bound(el.begin(),el.end(),k*p)-el.begin();e<el.size();e++){int v=++cnt[el[e]%p]; if(v>best){best=v;gain[e]++;}} if(best>1)multi=true; }
  int cap=0; for(size_t e=0;e<el.size();e++){cap+=gain[e]; if(cap<(int)e+1) return false;}
  if(!multi){ vector<char> used(P.size(),0); for(size_t j=i;j<P.size();j++)R[j]=0;
    for(int n:el){ int f=-1; for(size_t j=i;j<P.size()&&k*P[j]<=n;j++) if(!used[j]) f=(int)j<0?f:(f<0?(int)j:f); if(f<0){fprintf(stderr,"HALL?\n");exit(5);} used[f]=1;R[f]=n%P[f]; } return true; }
  if(i>=P.size()) return false;
  vector<pair<int,int>> o; for(int r=0;r<P[i];r++) o.push_back({-(int)(U&C[i][r]).count(),r}); sort(o.begin(),o.end());
  int slack=cap-(int)el.size();
  for(auto&q:o){ if(-q.first< -o[0].first-slack) break; if(q.first==0&&o[0].first<0) break; R[i]=q.second; if(rec(i+1,U&~C[i][q.second])) return true; if(o[0].first==0) break; }
  return false; }
bool F(int a,int b){A=a;B=b;P.clear();C.clear();for(int p=2;p*k<=b;p++){bool q=true;for(int d:P)if(p%d==0)q=false;if(q)P.push_back(p);}
  for(int p:P){vector<BS> v(p);for(int n=max(a,k*p);n<=b;n++)v[n%p].set(n-a);C.push_back(v);} BS U;for(int n=a;n<=b;n++)U.set(n-a);nodes=0;return rec(0,U);}
int main(int c,char**v){k=atoi(v[1]);int a=atoi(v[2]),a2=atoi(v[3]),b=c>4?atoi(v[4]):a; // tabla maxB(A), con certificado
  for(;a<=a2;a++){if(b<a)b=a;auto t=chrono::steady_clock::now();vector<int> ct;
    while(b+1-a<1024&&F(a,b)){ct.assign(R,R+P.size());b++;} if(b+1-a>=1024)exit(6);
    printf("k=%d A=%d maxB=%d refnodes=%llu t=%.2f cert",k,a,b-1,nodes,chrono::duration<double>(chrono::steady_clock::now()-t).count());
    for(int x:ct)printf(" %d",x);puts("");fflush(stdout);}}
