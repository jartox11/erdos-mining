/* Test harness for radlb() of rad3.c.  Reads "n rad" pairs on stdin (rad = true radical, produced
 * independently by gen_radlb_tests.py) and checks: lower bound <= rad always; equality when flagged exact. */
#define main rad3_main
#include "rad3.c"
#undef main
int main(void){
    Y=1000000000000000000ULL; K=1; B=2;
    char *sv=calloc(PMAX+1,1);
    for(u64 i=2;i<=PMAX;i++){ if(!sv[i]){ if(i>2){ tp[ntp]=(unsigned)i; u64 inv=i; for(int k=0;k<6;k++) inv*=2-i*inv; tinv[ntp]=inv; tlim[ntp]=~0ULL/i; ntp++; }
        for(u64 j=i*i;j<=PMAX;j+=i) sv[j]=1; } }
    u64 n, rad; long tot=0, bad=0, ex=0;
    while(scanf("%llu %llu",&n,&rad)==2){
        int e; u64 lb=radlb(n,&e); tot++; ex+=e;
        if(lb>rad || (e && lb!=rad)){ bad++; if(bad<10) printf("BAD n=%llu rad=%llu lb=%llu exact=%d\n",n,rad,lb,e); }
    }
    printf("radlb test: %ld numbers, %ld flagged exact, %ld bad\n",tot,ex,bad);
    return bad!=0;
}
