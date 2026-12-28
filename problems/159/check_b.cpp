// Exact checker B, a different method: works on G itself. 4-cycles are looked for as pairs of 2-paths with the same ends.
// alpha by branching on a vertex of maximum degree in the remaining graph (take it / leave it), after taking every vertex of degree <= 1;
// graphs of maximum degree 2 are solved directly (cycles). Bound: remaining vertices minus a greedy matching.
#include <cstdio>
#include <vector>
#include <set>
#include <string>
#include <iostream>
using namespace std; int n,best; vector<vector<int>> g; long nodes;
struct L{vector<char> in;vector<int> deg;int left;};
static void del(L&s,int v){s.in[v]=0;s.left--;for(int w:g[v])if(s.in[w])s.deg[w]--;}
static void take(L&s,int v){del(s,v);for(int w:g[v])if(s.in[w])del(s,w);}
static void go(L s,int z){ nodes++; bool ch=true; int mv=-1; while(ch){ch=false;mv=-1;for(int v=0;v<n;v++)if(s.in[v]){if(s.deg[v]<=1){take(s,v);z++;ch=true;}else if(mv<0||s.deg[v]>s.deg[mv])mv=v;}}
 mv=-1;for(int v=0;v<n;v++)if(s.in[v]&&(mv<0||s.deg[v]>s.deg[mv]))mv=v;
 if(mv<0){if(z>best)best=z;return;}
 if(s.deg[mv]==2){ take(s,mv); go(s,z+1); return; } // disjoint cycles: any vertex lies in some maximum set
 // matching bound, triangles count double
 vector<char> u(n,0);int cut=0; for(int v=0;v<n;v++)if(s.in[v]&&!u[v]){int a=-1,b=-1;for(int w:g[v])if(s.in[w]&&!u[w]){if(a<0)a=w;for(int x:g[w])if(x!=v&&s.in[x]&&!u[x]){for(int y:g[v])if(y==x){a=w;b=x;}}if(b>=0)break;}
   if(b>=0){u[v]=u[a]=u[b]=1;cut+=2;}else if(a>=0){u[v]=u[a]=1;cut++;}}
 if(z+s.left-cut<=best)return;
 {L t=s;take(t,mv);go(t,z+1);} del(s,mv);go(s,z);}
int main(){string s;while(getline(cin,s)){while(!s.empty()&&s.back()<32)s.pop_back();if(s.empty())continue;size_t p;if(s[0]==126){n=((s[1]-63)<<12)|((s[2]-63)<<6)|(s[3]-63);p=4;}else{n=s[0]-63;p=1;}
 g.assign(n,{});long b=0,e=0;for(int j=1;j<n;j++)for(int i=0;i<j;i++,b++)if((s[p+b/6]-63)>>(5-b%6)&1){g[i].push_back(j);g[j].push_back(i);e++;}
 bool c4=true;set<pair<int,int>> ends;for(int m=0;m<n;m++)for(size_t i=0;i<g[m].size();i++)for(size_t j=0;j<i;j++){int x=g[m][i],y=g[m][j];if(x>y)swap(x,y);if(!ends.insert({x,y}).second)c4=false;}
 best=0;nodes=0;L st;st.in.assign(n,1);st.left=n;st.deg.resize(n);for(int i=0;i<n;i++)st.deg[i]=g[i].size();go(st,0);
 printf("B N %d edges %ld c4free %d alpha %d nodes %ld\n",n,e,c4,best,nodes);fflush(stdout);}}
