// Exact decision of F_k(A,B): residues a_p (p<=B/k) such that every n in [A,B] has n=a_p mod p for some p<=n/k.
// Branch and bound; no SAT solver. Bound: for every prefix [A,x], uncovered(x) <= sum_{p<=x/k} max residue class.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <chrono>
#include <algorithm>
using namespace std; typedef unsigned char u8; typedef unsigned long long u64;
int k,A,B,P,off[200],pr[200],tot; int rm[1200][200],np[1200]; u64 nodes; int sol[200];
struct S{ u8 dead[12000]; short res[200]; short U[1200]; int nu; };
static vector<S> st;
static bool assign(S&s,int i,int r){ s.res[i]=r; int j=0,p=pr[i];
  for(int a=0;a<s.nu;a++){int m=s.U[a]; if(!(i<np[m]&&rm[m][i]==r)) s.U[j++]=m;} s.nu=j; (void)p; return true;}
bool dfs(int d){
  nodes++; if((int)st.size()<=d+2){fprintf(stderr,"depth\n");exit(3);} S&s=st[d];
  short c[12000]; int M[200],bi,bn,bm,bmn,slack;
  for(;;){
    if(!s.nu){for(int i=0;i<P;i++)sol[i]=s.res[i]<0?0:s.res[i];return true;}
    memset(c,0,tot*sizeof(short)); memset(M,0,sizeof M); int sum=0;
    for(int a=0;a<s.nu;a++){int m=s.U[a];
      for(int i=0;i<np[m];i++) if(s.res[i]<0){int q=off[i]+rm[m][i]; if(!s.dead[q]){int v=++c[q]; if(v>M[i]){M[i]=v;sum++;}}}
      if(sum<a+1) return false; }
    slack=sum-s.nu; bool big=false,ch=false; bi=-1;bn=1<<30;
    for(int i=0;i<P;i++) if(s.res[i]<0&&M[i]>0){ if(M[i]>1)big=true; int n=0;
      for(int r=0;r<pr[i];r++){int q=off[i]+r; if(c[q]&&!s.dead[q]){ if(c[q]<M[i]-slack){s.dead[q]=1;ch=true;} else n++; }}
      if(M[i]>slack&&n<bn){bn=n;bi=i;} }
    if(ch) continue;
    bm=-1;bmn=1<<30;
    for(int a=0;a<s.nu;a++){int m=s.U[a],n=0; for(int i=0;i<np[m];i++) if(s.res[i]<0&&!s.dead[off[i]+rm[m][i]])n++; if(n<bmn){bmn=n;bm=m;}}
    if(bmn==0) return false;
    (void)big; break; }
  // prime branching is exhaustive only when leaving p unused is impossible (M>slack)
  int cand[1200],nc=0,pi[1200];
  if(bi>=0&&bn<=bmn){ for(int r=0;r<pr[bi];r++) if(c[off[bi]+r]&&!s.dead[off[bi]+r]){pi[nc]=bi;cand[nc++]=r;} }
  else for(int i=0;i<np[bm];i++) if(s.res[i]<0&&!s.dead[off[i]+rm[bm][i]]){pi[nc]=i;cand[nc++]=rm[bm][i];}
  vector<pair<int,int>> o; for(int j=0;j<nc;j++) o.push_back({-c[off[pi[j]]+cand[j]],j}); sort(o.begin(),o.end());
  for(auto&e:o){int j=e.second; S&t=st[d+1]; memcpy(t.dead,s.dead,tot); memcpy(t.res,s.res,sizeof s.res); memcpy(t.U,s.U,s.nu*sizeof(short)); t.nu=s.nu;
    assign(t,pi[j],cand[j]); if(dfs(d+1)) return true; s.dead[off[pi[j]]+cand[j]]=1; }
  return false; }
bool solve(){ P=0;tot=0; for(int p=2;p<=B/k;p++){bool ok=true;for(int q=2;q*q<=p;q++)if(p%q==0)ok=false; if(ok){off[P]=tot;pr[P++]=p;tot+=p;}}
  if(P>199||tot>12000||B>=1200) exit(4);
  for(int m=A;m<=B;m++){np[m]=0;for(int i=0;i<P&&k*pr[i]<=m;i++){rm[m][i]=m%pr[i];np[m]++;}}
  S&s=st[0]; memset(s.dead,0,sizeof s.dead); for(int i=0;i<200;i++)s.res[i]=-1; s.nu=0; for(int m=A;m<=B;m++)s.U[s.nu++]=m;
  nodes=0; bool r=dfs(0); if(r) for(int m=A;m<=B;m++){bool ok=false;for(int i=0;i<P&&k*pr[i]<=m;i++)ok|=m%pr[i]==sol[i]; if(!ok){puts("BAD");exit(5);}} return r;}
int main(int c,char**v){ k=atoi(v[1]);A=atoi(v[2]);int A2=atoi(v[3]);int step=c>4?atoi(v[4]):1; B=c>5?atoi(v[5]):A; st.resize(400);
  // staircase: prints maxB(A) with the last certificate and the refutation cost
  for(;A<=A2;A+=step){ if(B<A)B=A; vector<int> cert; int cb=0; auto t0=chrono::steady_clock::now(); u64 tn=0; bool any=false;
    while(solve()){tn+=nodes;any=true;cb=B;cert.assign(sol,sol+P);B++;}
    double t=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
    printf("k=%d A=%d maxB=%d refnodes=%llu satnodes=%llu t=%.2f%s cert",k,A,B-1,nodes,tn,t,any?"":" (nocert)"); if(any)for(int x:cert)printf(" %d",x); puts(""); fflush(stdout); (void)cb; } }
