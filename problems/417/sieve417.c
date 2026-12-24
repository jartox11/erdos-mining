/* sieve417.c -- exact counts for Erdos problem #417.
 *
 *   V(x)  = #{ v <= x : v = phi(n) for some n }            (totients up to x)
 *   V'(x) = #{ phi(n) : 1 <= n <= x }                      (distinct values of phi on [1,x])
 *   W(x)  = #{ totients v <= x with no odd preimage }
 *
 * Capture lemma: if phi(n) <= X then n <= X * R(X), where R(X) is the product of
 * p/(p-1) over the first K primes and K is the largest k with prod_{i<=k}(p_i - 1) <= X.
 * So sieving phi(n) for all n <= N = floor(X R(X)) sees every preimage of every totient <= X.
 *
 * Bitmaps (X+1 bits each):  B[v]   = v is a totient,
 *                           ODD[v] = v = phi(n) for some odd n,
 * and a file NEW with bit n set iff n <= X and phi(n) differs from phi(m) for all m < n
 * (n is the least preimage of its value).  Then V(x) = #B[1..x], V'(x) = #NEW[1..x].
 * A second file CLS stores two bits per n <= X: 0 if n is not a least preimage (or n = 1),
 * and otherwise the class of the value v = phi(n): 1 if v = 2 mod 4, 2 if v = 4 mod 8,
 * 3 if v = 0 mod 8.  This splits V and V' by the class of the totient.
 *
 * For every totient v <= X the least preimage M(v) is seen when it is committed; the
 * program also writes the list of all v <= X with M(v) > 2v and a histogram of M(v)/v.
 *
 * Determinism: each batch of segments is sieved in parallel against the bitmaps as they
 * were before the batch (read only); the candidates are then committed in increasing n,
 * each thread owning a disjoint range of values.  The output does not depend on the
 * number of threads.
 *
 * Build:  gcc -O3 -march=native -fopenmp -o sieve417 sieve417.c -lm
 * Run:    ./sieve417 X threads prefix
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <omp.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

#define LOGS 18
#define S ((u64)1 << LOGS)

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

typedef struct { u64 v, n; } cand_t;
typedef struct { cand_t *c; size_t nc; u64 *o; size_t no; } seglist_t;

typedef struct { cand_t *a; size_t n, cap; } vlog_t;
#define NBIN 256
#define NDEC 20
static u64 *B, *ODD;
static u64 X, N;
static uint32_t *primes; static size_t nprimes;

static inline int getbit(const u64 *A, u64 i) { return (A[i >> 6] >> (i & 63)) & 1; }
static inline void setbit(u64 *A, u64 i) { A[i >> 6] |= (u64)1 << (i & 63); }

static void sieve_segment(u64 a, u64 len, u64 *ph, u64 *pr, seglist_t *L) {
    u64 end = a + len;                       /* n in [a, end) */
    for (u64 i = 0; i < len; i++) { ph[i] = 1; pr[i] = 1; }
    for (size_t j = 0; j < nprimes; j++) {
        u64 p = primes[j];
        if (p * p >= end) break;             /* a prime factor p with p*p > n is handled as the cofactor */
        u64 f = (a + p - 1) / p * p;
        for (u64 m = f; m < end; m += p) { ph[m - a] *= (p - 1); pr[m - a] *= p; }
        for (u64 pp = p * p; pp < end; pp *= p) {
            u64 g = (a + pp - 1) / pp * pp;
            for (u64 m = g; m < end; m += pp) { ph[m - a] *= p; pr[m - a] *= p; }
            if (pp > end / p) break;
        }
    }
    L->nc = 0; L->no = 0;
    u64 i0 = (a == 0) ? 1 : 0;
    for (u64 i = i0; i < len; i++) {
        u64 n = a + i;
        if (pr[i] != n) { u64 q = n / pr[i]; ph[i] *= (q - 1); }   /* one prime cofactor q > sqrt(n), exponent 1 */
    }
    const u64 PF = 24;
    for (u64 i = i0; i < len; i++) {
        if (i + PF < len) {
            u64 w = ph[i + PF];
            if (w <= X) { __builtin_prefetch(&B[w >> 6]); if (((a + i + PF) & 1)) __builtin_prefetch(&ODD[w >> 6]); }
        }
        u64 v = ph[i];
        if (v > X) continue;
        u64 n = a + i;
        if (!getbit(B, v)) { L->c[L->nc].v = v; L->c[L->nc].n = n; L->nc++; }
        if ((n & 1) && !getbit(ODD, v)) { L->o[L->no++] = v; }
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s X threads prefix\n", argv[0]); return 2; }
    X = strtoull(argv[1], 0, 10);
    int T = atoi(argv[2]);
    const char *prefix = argv[3];
    omp_set_num_threads(T);

    /* capture bound */
    static const u64 sp[] = {2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61};
    u128 A = 1, num = 1, den = 1; int K = 0;
    for (int i = 0; i < 18; i++) {
        if (A * (sp[i] - 1) <= (u128)X) { A *= (sp[i] - 1); num *= sp[i]; den *= (sp[i] - 1); K++; } else break;
    }
    N = (u64)(((u128)X * num) / den);
    fprintf(stderr, "X = %llu  K = %d  N = floor(X*R) = %llu\n", (unsigned long long)X, K, (unsigned long long)N);

    /* base primes up to sqrt(N) */
    u64 lim = (u64)sqrtl((long double)N) + 2;
    char *comp = calloc(lim + 1, 1);
    primes = malloc(sizeof(uint32_t) * (lim / 2 + 16));
    for (u64 i = 2; i <= lim; i++) {
        if (!comp[i]) { primes[nprimes++] = (uint32_t)i; for (u64 j = i * i; j <= lim; j += i) comp[j] = 1; }
    }
    free(comp);

    u64 words = (X >> 6) + 1;
    B = calloc(words, 8); ODD = calloc(words, 8);
    if (!B || !ODD) { fprintf(stderr, "out of memory\n"); return 1; }

    char fn[512];
    snprintf(fn, sizeof fn, "%s_new.bin", prefix);
    FILE *fnew = fopen(fn, "wb");
    if (!fnew) { perror(fn); return 1; }

    u64 **ph = malloc(T * sizeof *ph), **pr = malloc(T * sizeof *pr);
    seglist_t *L = malloc(T * sizeof *L);
    for (int t = 0; t < T; t++) {
        ph[t] = malloc(S * 8); pr[t] = malloc(S * 8);
        L[t].c = malloc(S * sizeof(cand_t)); L[t].o = malloc(S * 8);
    }
    u64 bwords = (u64)T * S / 64;
    u64 *newbits = calloc(bwords, 8);
    u64 *clsbits = calloc(2 * bwords, 8);
    snprintf(fn, sizeof fn, "%s_cls.bin", prefix);
    FILE *fcls = fopen(fn, "wb");
    if (!fcls) { perror(fn); return 1; }
    vlog_t *lg = calloc(T, sizeof *lg);
    u64 *hist = calloc((size_t)T * NDEC * NBIN, 8);       /* hist[thread][digits of v - 1][bin], bin = floor(64 (M(v) - v) / v), capped */
    u64 p10[NDEC + 1]; p10[0] = 1; for (int i = 1; i <= NDEC; i++) p10[i] = (i < 20) ? p10[i - 1] * 10 : UINT64_MAX;

    double t0 = now(), tlast = t0;
    u64 nseg = N / S + 1;                    /* segments [j*S, (j+1)*S), n up to N inclusive */
    u64 newcount = 0, totcount = 0, oddcount = 0;
    for (u64 s0 = 0; s0 < nseg; s0 += T) {
        int nb = (int)((nseg - s0 < (u64)T) ? (nseg - s0) : (u64)T);
        u64 bstart = s0 * S;
        #pragma omp parallel for schedule(static, 1)
        for (int t = 0; t < nb; t++) {
            u64 a = (s0 + t) * S, len = S;
            if (a + len > N + 1) len = N + 1 - a;
            sieve_segment(a, len, ph[t], pr[t], &L[t]);
        }
        /* commit: value ranges of width 2^sh, one thread per range, segments in increasing order */
        u64 bend = bstart + (u64)nb * S - 1;
        u64 hi = bend < X ? bend : X;
        int sh = 12; while ((hi >> sh) >= (u64)T) sh++;
        int nr = (int)(hi >> sh) + 1;
        u64 cn = 0, ct = 0, co = 0;
        #pragma omp parallel for schedule(static, 1) reduction(+:cn,ct,co)
        for (int r = 0; r < nr; r++) {
            int me = omp_get_thread_num();
            vlog_t *mylog = &lg[me]; u64 *myhist = hist + (size_t)me * NDEC * NBIN;
            for (int t = 0; t < nb; t++) {
                const cand_t *c = L[t].c; size_t nc = L[t].nc;
                for (size_t i = 0; i < nc; i++) {
                    u64 v = c[i].v;
                    if ((int)(v >> sh) != r) continue;
                    if (getbit(B, v)) continue;
                    setbit(B, v); ct++;
                    u64 n = c[i].n;
                    if (n <= X) {
                        u64 off = n - bstart; __atomic_fetch_or(&newbits[off >> 6], (u64)1 << (off & 63), __ATOMIC_RELAXED); cn++;
                        if (v > 1) {
                            u64 code = ((v & 3) == 2) ? 1 : (((v & 7) == 4) ? 2 : 3);
                            u64 o2 = 2 * off; __atomic_fetch_or(&clsbits[o2 >> 6], code << (o2 & 63), __ATOMIC_RELAXED);
                        }
                    }
                    /* n is the least preimage of v: n = M(v) */
                    if (n > 2 * v) {
                        if (mylog->n == mylog->cap) { mylog->cap = mylog->cap ? 2 * mylog->cap : 1024; mylog->a = realloc(mylog->a, mylog->cap * sizeof(cand_t)); }
                        mylog->a[mylog->n].v = v; mylog->a[mylog->n].n = n; mylog->n++;
                    }
                    int dg = 0; while (v >= p10[dg + 1]) dg++;
                    u64 bin = (64 * (n - v)) / v; if (bin >= NBIN) bin = NBIN - 1;
                    myhist[(size_t)dg * NBIN + bin]++;
                }
                const u64 *o = L[t].o; size_t no = L[t].no;
                for (size_t i = 0; i < no; i++) {
                    u64 v = o[i];
                    if ((int)(v >> sh) != r) continue;
                    if (getbit(ODD, v)) continue;
                    setbit(ODD, v); co++;
                }
            }
        }
        newcount += cn; totcount += ct; oddcount += co;
        if (bstart <= X) {
            u64 lastn = bend < X ? bend : X;
            u64 nw = (lastn - bstart) / 64 + 1;
            if (fwrite(newbits, 8, nw, fnew) != nw) { perror("fwrite"); return 1; }
            if (fwrite(clsbits, 8, 2 * nw, fcls) != 2 * nw) { perror("fwrite"); return 1; }
            memset(newbits, 0, bwords * 8); memset(clsbits, 0, 2 * bwords * 8);
        }
        double t1 = now();
        if (t1 - tlast > 60 || s0 + T >= nseg) {
            fprintf(stderr, "n < %llu (%.2f%%)  totients %llu  new(n<=X) %llu  odd-values %llu  %.0f s\n",
                    (unsigned long long)(bend + 1), 100.0 * (bend + 1) / (N + 1),
                    (unsigned long long)totcount, (unsigned long long)newcount, (unsigned long long)oddcount, t1 - t0);
            tlast = t1;
        }
    }
    fclose(fnew); fclose(fcls);
    fprintf(stderr, "sieve done in %.0f s\n", now() - t0);

    /* ---------- list of totients with M(v) > 2v, and histogram of M(v)/v ---------- */
    {
        size_t tot = 0; for (int t = 0; t < T; t++) tot += lg[t].n;
        cand_t *all = malloc((tot + 1) * sizeof(cand_t)); size_t k = 0;
        for (int t = 0; t < T; t++) { memcpy(all + k, lg[t].a, lg[t].n * sizeof(cand_t)); k += lg[t].n; }
        int cmpc(const void *x, const void *y) { u64 a = ((const cand_t *)x)->v, b = ((const cand_t *)y)->v; return a < b ? -1 : a > b; }
        qsort(all, tot, sizeof(cand_t), cmpc);
        snprintf(fn, sizeof fn, "%s_big.txt", prefix); FILE *fb = fopen(fn, "w");
        fprintf(fb, "# all totients v <= %llu whose least preimage M(v) exceeds 2v: v M(v)   (%llu of them)\n", (unsigned long long)X, (unsigned long long)tot);
        for (size_t i = 0; i < tot; i++) fprintf(fb, "%llu %llu\n", (unsigned long long)all[i].v, (unsigned long long)all[i].n);
        fclose(fb); free(all);
        snprintf(fn, sizeof fn, "%s_hist.txt", prefix); FILE *fh = fopen(fn, "w");
        fprintf(fh, "# digits_of_v bin count : number of totients v <= %llu with that many digits and floor(64 (M(v)-v)/v) = bin (bin %d collects everything above)\n", (unsigned long long)X, NBIN - 1);
        for (int dg = 0; dg < NDEC; dg++) for (int b = 0; b < NBIN; b++) {
            u64 c = 0; for (int t = 0; t < T; t++) c += hist[((size_t)t * NDEC + dg) * NBIN + b];
            if (c) fprintf(fh, "%d %d %llu\n", dg + 1, b, (unsigned long long)c);
        }
        fclose(fh);
    }

    /* ---------- final scan over x = 1..X ---------- */
    snprintf(fn, sizeof fn, "%s_new.bin", prefix);
    fnew = fopen(fn, "rb");
    snprintf(fn, sizeof fn, "%s_cls.bin", prefix);    fcls = fopen(fn, "rb");
    snprintf(fn, sizeof fn, "%s_grid.txt", prefix);   FILE *fg = fopen(fn, "w");
    snprintf(fn, sizeof fn, "%s_extrema.txt", prefix); FILE *fe = fopen(fn, "w");
    snprintf(fn, sizeof fn, "%s_alleven.txt", prefix); FILE *fa = fopen(fn, "w");
    fprintf(fg, "# x V(x) V'(x) E(x)=V-V' W(x)  V_a V_b V_c  V'_a V'_b V'_c   (classes of the totient: a = 2 mod 4, b = 4 mod 8, c = 0 mod 8; the totient 1 is in none)   (X = %llu, sieved n <= %llu)\n", (unsigned long long)X, (unsigned long long)N);
    fprintf(fe, "# interval [lo,hi]: min of V/V' (num den x) ; max of V/V' (num den x); x is the least integer attaining it\n");
    fprintf(fa, "# totients <= %llu with no odd preimage, in increasing order (first %d)\n", (unsigned long long)X, 100000);

    const size_t CH = 1 << 16;
    u64 *nb = malloc(CH * 8), *cb = malloc(2 * CH * 8);
    u64 V = 0, Vp = 0, W = 0, listed = 0;
    u64 Vc[3] = {0, 0, 0}, Vpc[3] = {0, 0, 0};
    /* grid: x = m * 10^k with 10 <= m <= 99 (and all x < 100), plus X */
    u64 gstep = 1, gnext = 1;                 /* next grid point */
    /* extrema intervals: [m*10^k, (m+1)*10^k] for m = 1..9, and decades */
    u64 ilo = 1, istep = 1, ihi = 2;          /* current unit-mantissa interval [ilo, ihi] */
    u64 mnN = 0, mnD = 0, mnX = 0, mxN = 0, mxD = 0, mxX = 0;       /* interval extrema */
    u64 dlo = 1, dhi = 10;                    /* current decade [dlo, dhi] */
    u64 dmnN = 0, dmnD = 0, dmnX = 0, dmxN = 0, dmxD = 0, dmxX = 0;
    for (u64 w0 = 0; w0 < words; w0 += CH) {
        size_t nwv = (words - w0 < CH) ? (size_t)(words - w0) : CH;
        size_t got = fread(nb, 8, nwv, fnew);
        for (size_t k = got; k < nwv; k++) nb[k] = 0;
        size_t got2 = fread(cb, 8, 2 * nwv, fcls);
        for (size_t k = got2; k < 2 * nwv; k++) cb[k] = 0;
        for (size_t k = 0; k < nwv; k++) {
            u64 base = (w0 + k) << 6;
            u64 bw = B[w0 + k], nw = nb[k], ow = ODD[w0 + k];
            for (int b = 0; b < 64; b++) {
                u64 x = base + b;
                if (x == 0) continue;
                if (x > X) break;
                if (!(((bw | nw) >> b) & 1) && x != ihi && x != dhi && x != gnext && x != X) continue;   /* nothing changes at x */
                if ((bw >> b) & 1) { V++; if (x > 1) Vc[((x & 3) == 2) ? 0 : (((x & 7) == 4) ? 1 : 2)]++; if (!((ow >> b) & 1)) { W++; if (listed < 100000) { fprintf(fa, "%llu\n", (unsigned long long)x); listed++; } } }
                if ((nw >> b) & 1) { Vp++; u64 code = (cb[2 * k + (b >> 5)] >> (2 * (b & 31))) & 3; if (code) Vpc[code - 1]++; }
                /* extrema: every x belongs to its interval; boundaries belong to both neighbours */
                #define UPD(mnN_, mnD_, mnX_, mxN_, mxD_, mxX_) do { \
                    if (mnD_ == 0 || (u128)V * mnD_ < (u128)mnN_ * Vp) { mnN_ = V; mnD_ = Vp; mnX_ = x; } \
                    if (mxD_ == 0 || (u128)V * mxD_ > (u128)mxN_ * Vp) { mxN_ = V; mxD_ = Vp; mxX_ = x; } } while (0)
                UPD(mnN, mnD, mnX, mxN, mxD, mxX);
                UPD(dmnN, dmnD, dmnX, dmxN, dmxD, dmxX);
                if (x == ihi) {
                    fprintf(fe, "[%llu,%llu] min %llu %llu %llu max %llu %llu %llu\n", (unsigned long long)ilo, (unsigned long long)ihi,
                            (unsigned long long)mnN, (unsigned long long)mnD, (unsigned long long)mnX,
                            (unsigned long long)mxN, (unsigned long long)mxD, (unsigned long long)mxX);
                    if (ihi == 10 * istep) istep *= 10;
                    ilo = ihi; ihi = ilo + istep;
                    mnN = V; mnD = Vp; mnX = x; mxN = V; mxD = Vp; mxX = x;
                }
                if (x == dhi) {
                    fprintf(fe, "DECADE [%llu,%llu] min %llu %llu %llu max %llu %llu %llu\n", (unsigned long long)dlo, (unsigned long long)dhi,
                            (unsigned long long)dmnN, (unsigned long long)dmnD, (unsigned long long)dmnX,
                            (unsigned long long)dmxN, (unsigned long long)dmxD, (unsigned long long)dmxX);
                    dlo = dhi; dhi = dlo * 10;
                    dmnN = V; dmnD = Vp; dmnX = x; dmxN = V; dmxD = Vp; dmxX = x;
                }
                if (x == gnext || x == X) {
                    fprintf(fg, "%llu %llu %llu %llu %llu  %llu %llu %llu  %llu %llu %llu\n", (unsigned long long)x, (unsigned long long)V, (unsigned long long)Vp,
                            (unsigned long long)(V - Vp), (unsigned long long)W,
                            (unsigned long long)Vc[0], (unsigned long long)Vc[1], (unsigned long long)Vc[2],
                            (unsigned long long)Vpc[0], (unsigned long long)Vpc[1], (unsigned long long)Vpc[2]);
                    if (x == gnext) { if (gnext == 100 * gstep) gstep *= 10; gnext += gstep; }
                }
            }
        }
    }
    fprintf(fe, "PARTIAL-AT-END interval [%llu,%llu] min %llu %llu %llu max %llu %llu %llu\n", (unsigned long long)ilo, (unsigned long long)X,
            (unsigned long long)mnN, (unsigned long long)mnD, (unsigned long long)mnX, (unsigned long long)mxN, (unsigned long long)mxD, (unsigned long long)mxX);
    fprintf(fe, "PARTIAL-AT-END decade [%llu,%llu] min %llu %llu %llu max %llu %llu %llu\n", (unsigned long long)dlo, (unsigned long long)X,
            (unsigned long long)dmnN, (unsigned long long)dmnD, (unsigned long long)dmnX, (unsigned long long)dmxN, (unsigned long long)dmxD, (unsigned long long)dmxX);
    fclose(fg); fclose(fe); fclose(fa); fclose(fnew); fclose(fcls);
    fprintf(stderr, "FINAL X=%llu V=%llu V'=%llu E=%llu W=%llu  total %.0f s\n", (unsigned long long)X, (unsigned long long)V,
            (unsigned long long)Vp, (unsigned long long)(V - Vp), (unsigned long long)W, now() - t0);
    printf("X=%llu V=%llu Vprime=%llu E=%llu W=%llu\n", (unsigned long long)X, (unsigned long long)V,
           (unsigned long long)Vp, (unsigned long long)(V - Vp), (unsigned long long)W);
    return 0;
}
