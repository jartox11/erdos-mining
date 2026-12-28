// factor-based brute: h°(n) for n<N by factoring every m in (n^2,(n+1)^2) with spf sieve
#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){long N=atol(v[1]);long M=(N+1)*(N+1);int*s=calloc(M+1,4);for(long i=2;i<=M;i++)if(!s[i])for(long j=i;j<=M;j+=i)if(!s[j])s[j]=i;
 long h[32]={0};for(long n=1;n<N;n++){int k=0;for(long m=n*n+1;m<(n+1)*(n+1);m++){long x=m;int ok=1;while(x>1){int p=s[x],e=0;while(x%p==0){x/=p;e++;}if(e<2){ok=0;break;}}k+=ok;}h[k]++;}
 printf("hist");for(int k=0;k<16;k++)printf(" %ld",h[k]);printf("\n");}
