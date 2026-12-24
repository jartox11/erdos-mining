// Erdős #654: búsqueda EXHAUSTIVA por retroceso de conjuntos de n puntos (u, v*sqrt(K)), u,v enteros,
// contenidos en la caja 0<=u<=W, |v|<=W (salvo traslación: el menor punto en orden lexicográfico es el origen),
// sin cuatro concíclicos (GP=1: tampoco tres alineados) y con R(p) <= T para todo p.
// Las condiciones son monótonas (añadir puntos no las arregla), así que la poda es exacta.
// uso: ./exhaust654 n T K W EIS GP mod rem [maxprint]
#include <stdio.h>
#include <stdlib.h>
typedef long long ll;
int n,T,K,W,EIS,GP,MOD,REM,MAXP=10;
int C[4096][2],NC;            // candidatos (orden lexicográfico, todos > origen)
int S[32][2];                 // elegidos; S[0]=origen
ll D[32][32]; int nd[32];     // distancias distintas vistas por cada elegido
ll count=0;
static int addd(int i,ll d){for(int j=0;j<nd[i];j++)if(D[i][j]==d)return 0;if(nd[i]>=T)return -1;D[i][nd[i]++]=d;return 1;}
static void dfs(int m,int start){
  if(m==n){count++;if(count<=MAXP){printf("FOUND n=%d T=%d K=%d EIS=%d GP=%d P=[",n,T,K,EIS,GP);for(int j=0;j<n;j++)printf("[%d,%d]%s",S[j][0],S[j][1],j<n-1?",":"");printf("]\n");fflush(stdout);}return;}
  for(int c=start;c<NC;c++){
    if(m==1&&(c%MOD)!=REM)continue;
    if(NC-c<n-m)break;
    int u=C[c][0],v=C[c][1];
    // concíclicos / alineados con ternas ya elegidas
    int bad=0;
    for(int a=0;a<m&&!bad;a++){ll x3=u-S[a][0],y3=v-S[a][1],s3=x3*x3+K*y3*y3;
      for(int b=a+1;b<m&&!bad;b++){ll x1=S[b][0]-S[a][0],y1=S[b][1]-S[a][1],s1=x1*x1+K*y1*y1;
        if(GP&&x1*y3-x3*y1==0){bad=1;break;}
        for(int cc=b+1;cc<m;cc++){ll x2=S[cc][0]-S[a][0],y2=S[cc][1]-S[a][1],s2=x2*x2+K*y2*y2;
          ll col=x1*y2-x2*y1;
          ll det=s3*col-x3*(s1*y2-s2*y1)+y3*(s1*x2-s2*x1);
          if(det==0){ // concíclicos salvo que los cuatro estén alineados
            if(!(col==0&&x1*y3-x3*y1==0)){bad=1;break;}}
        }}}
    if(bad)continue;
    // distancias
    int save[32];for(int i=0;i<m;i++)save[i]=nd[i];
    nd[m]=0;int ok=1;
    for(int i=0;i<m&&ok;i++){ll a=u-S[i][0],b=v-S[i][1],d=a*a+K*b*b;
      if(addd(i,d)<0)ok=0; else if(addd(m,d)<0)ok=0;}
    if(ok){S[m][0]=u;S[m][1]=v;dfs(m+1,c+1);}
    for(int i=0;i<m;i++)nd[i]=save[i];
  }
}
int main(int argc,char**argv){
  n=atoi(argv[1]);T=atoi(argv[2]);K=atoi(argv[3]);W=atoi(argv[4]);EIS=atoi(argv[5]);GP=atoi(argv[6]);MOD=atoi(argv[7]);REM=atoi(argv[8]);if(argc>9)MAXP=atoi(argv[9]);
  NC=0;for(int u=0;u<=W;u++)for(int v=-W;v<=W;v++){if(u==0&&v<=0)continue;if(EIS&&((u+v)&1))continue;C[NC][0]=u;C[NC][1]=v;NC++;}
  S[0][0]=0;S[0][1]=0;nd[0]=0;dfs(1,0);
  fprintf(stderr,"fin n=%d T=%d K=%d W=%d EIS=%d GP=%d mod=%d rem=%d soluciones=%lld\n",n,T,K,W,EIS,GP,MOD,REM,count);return 0;}
