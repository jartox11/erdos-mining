// Erdős #657: búsqueda exhaustiva por retroceso de n puntos (u, v*sqrt(K)), u,v enteros, en la caja
// 0<=u<=W, |v|<=W (el menor punto en orden lexicográfico es el origen), sin triángulos isósceles
// (degenerados incluidos: ningún punto equidista de otros dos) y con a lo sumo D distancias distintas.
// Ambas condiciones son monótonas, así que la poda es exacta.
// uso: ./exh657 n D K W mod rem [maxprint]
#include <stdio.h>
#include <stdlib.h>
typedef long long ll;
int n,DMAX,K,W,MOD,REM,MAXP=5;
int C[8192][2],NC;int S[32][2];
ll pd[32][32];           // distancias desde cada elegido a los demás elegidos
ll G[512];int ng=0;      // distancias distintas globales
ll count=0;
static void dfs(int m,int start){
  if(m==n){count++;if(count<=MAXP){printf("FOUND n=%d D=%d K=%d ndist=%d P=[",n,DMAX,K,ng);for(int j=0;j<n;j++)printf("[%d,%d]%s",S[j][0],S[j][1],j<n-1?",":"");printf("]\n");fflush(stdout);}return;}
  for(int c=start;c<NC;c++){
    if(m==1&&(c%MOD)!=REM)continue;
    if(NC-c<n-m)break;
    int u=C[c][0],v=C[c][1];ll nd[32];int ok=1;
    for(int i=0;i<m&&ok;i++){ll a=u-S[i][0],b=v-S[i][1];nd[i]=a*a+K*b*b;
      for(int j=0;j<i;j++)if(nd[j]==nd[i]){ok=0;break;}           // nuevo punto equidistante de i y j
      if(ok)for(int j=0;j<m;j++)if(j!=i&&pd[i][j]==nd[i]){ok=0;break;} // i equidistante del nuevo y de j
    }
    if(!ok)continue;
    int ng0=ng;
    for(int i=0;i<m;i++){int f=0;for(int j=0;j<ng;j++)if(G[j]==nd[i]){f=1;break;}if(!f){if(ng>=DMAX){ok=0;break;}G[ng++]=nd[i];}}
    if(ok){for(int i=0;i<m;i++){pd[i][m]=nd[i];pd[m][i]=nd[i];}S[m][0]=u;S[m][1]=v;dfs(m+1,c+1);}
    ng=ng0;
  }
}
int main(int argc,char**argv){
  n=atoi(argv[1]);DMAX=atoi(argv[2]);K=atoi(argv[3]);W=atoi(argv[4]);MOD=atoi(argv[5]);REM=atoi(argv[6]);if(argc>7)MAXP=atoi(argv[7]);
  NC=0;for(int u=0;u<=W;u++)for(int v=-W;v<=W;v++){if(u==0&&v<=0)continue;C[NC][0]=u;C[NC][1]=v;NC++;}
  S[0][0]=0;S[0][1]=0;dfs(1,0);
  fprintf(stderr,"fin n=%d D=%d K=%d W=%d mod=%d rem=%d soluciones=%lld\n",n,DMAX,K,W,MOD,REM,count);return 0;}
