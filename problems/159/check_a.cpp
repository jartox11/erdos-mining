// Exact checker A. Reads graph6 lines. No 4-cycle: every pair of vertices has at most one common neighbour.
// alpha(G) = maximum clique of the complement, by branch and bound with greedy colouring (Tomita style). Prints N, edges, c4free, alpha.
#include <cstdio>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <iostream>
#include <string>
using namespace std; typedef uint64_t q;
struct u{q w[3]; u(int a=0){w[0]=a;w[1]=w[2]=0;} explicit operator bool()const{return w[0]|w[1]|w[2];}
 u operator&(const u&b)const{u c;for(int i=0;i<3;i++)c.w[i]=w[i]&b.w[i];return c;} u operator~()const{u c;for(int i=0;i<3;i++)c.w[i]=~w[i];return c;}
 u&operator&=(const u&b){for(int i=0;i<3;i++)w[i]&=b.w[i];return *this;} u&operator|=(const u&b){for(int i=0;i<3;i++)w[i]|=b.w[i];return *this;}};
int n,best; vector<u> co; vector<int> cur,bs; static u bit(int v){u c;c.w[v>>6]=(q)1<<(v&63);return c;}
static int low(u x){for(int i=0;i<3;i++){q l=x.w[i];if(l)return 64*i+__builtin_ctzll(l);}return -1;}
static void ex(u P){ int ord[192],col[192],k=0,c=0; u R=P; while(R){c++;u Q=R;while(Q){int v=low(Q);R&=~bit(v);Q&=~bit(v);Q&=~co[v];ord[k]=v;col[k++]=c;}}
 for(int i=k-1;i>=0;i--){ if((int)cur.size()+col[i]<=best)return; int v=ord[i];cur.push_back(v);u N=P&co[v]; if(N)ex(N);else if((int)cur.size()>best){best=cur.size();bs=cur;} cur.pop_back();P&=~bit(v);} }
int main(){ string s; while(getline(cin,s)){ while(!s.empty()&&s.back()<32)s.pop_back(); if(s.empty())continue; size_t p=0; if(s[0]==126){n=((s[1]-63)<<12)|((s[2]-63)<<6)|(s[3]-63);p=4;}else{n=s[0]-63;p=1;}
 if(n>191){puts("too big");continue;} vector<vector<char>> a(n,vector<char>(n,0)); long b=0,e=0; for(int j=1;j<n;j++)for(int i=0;i<j;i++,b++)if((s[p+b/6]-63)>>(5-b%6)&1){a[i][j]=a[j][i]=1;e++;}
 bool c4=true; for(int i=0;i<n;i++)for(int j=0;j<i;j++){int c=0;for(int k=0;k<n;k++)c+=a[i][k]&a[j][k];if(c>1)c4=false;}
 // relabel: degeneracy-like order helps the colouring
 vector<int> o(n);vector<int> d(n);for(int i=0;i<n;i++){o[i]=i;for(int j=0;j<n;j++)d[i]+=a[i][j];} stable_sort(o.begin(),o.end(),[&](int x,int y){return d[x]<d[y];});
 co.assign(n,0);for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(i!=j&&!a[o[i]][o[j]])co[i]|=bit(j);
 best=0;cur.clear();u P;for(int i=0;i<n;i++)P|=bit(i);ex(P); bool ok=true;for(int x:bs)for(int y:bs)if(x!=y&&a[o[x]][o[y]])ok=false;
 printf("A N %d edges %ld c4free %d alpha %d witness_ok %d -> R(C4,K%d) >= %d\n",n,e,c4,best,ok,best+1,c4?n+1:0);fflush(stdout);}}
