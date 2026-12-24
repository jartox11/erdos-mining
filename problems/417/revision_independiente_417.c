/*
 * revision_independiente_417.c
 *
 * Independent recomputation for Erdos problem #417 (blind review: written
 * without reading the author's sieve).
 *
 *   V(x)  = number of totients v <= x (values of Euler's phi),
 *   V'(x) = number of distinct values among phi(1), ..., phi(x),
 *   M(v)  = least n with phi(n) = v,
 *   W(x)  = number of totients v <= x with no odd preimage.
 *
 * Capture lemma used (proved in the report): if phi(n) <= X then
 * n <= X*R(X), R(X) = prod_{i<=K} p_i/(p_i-1), K maximal with
 * prod_{i<=K} (p_i - 1) <= X.  So all n <= NMAX = floor(X*R(X)) are sieved.
 *
 * Design (deliberately different from a "running product" sieve):
 *
 *  - phi(n) is obtained from the formula phi(n) = n * prod_{p|n} (1 - 1/p),
 *    starting from n and performing one EXACT division by p per prime
 *    divisor (as a multiplication by p^{-1} mod 2^64, which is exact for an
 *    exact quotient).  The cofactor rem = n / (all prime powers <= sqrt)
 *    is obtained the same way; if rem > 1 it is a prime and
 *    phi = phi / rem * (rem - 1) with a hardware division.
 *    Segments are small (2^14 integers); a prime or prime power >= 2^14
 *    hits a segment at most once and waits in the linked list of the
 *    segment that contains its next multiple.
 *
 *  - One bitmap T of X+2 bits: for even v, bit v says "v is a totient" and
 *    bit v+1 says "v has an odd preimage".  (v = 1 is handled by hand.)
 *
 *  - The n are processed in batches [A,B].  Threads only READ the bitmap
 *    and emit candidates (n, phi(n)) whose bits are not yet set; then one
 *    thread confirms the candidates in increasing n (test-and-set), which
 *    yields M(v) for every totient without any race.
 *
 *  - Every grid point x is a batch end.  V'(x) (and its split by residue
 *    class) is taken there by POPCOUNT of the bitmap, not from the
 *    first-occurrence marks; the two are compared (internal cross-check).
 *
 *  - First occurrences n = M(v) <= X are written as a 1-bit-per-n file F.
 *    A second pass walks x = 1..X reading the final bitmap T (-> V(x),
 *    W(x)) and F (-> V'(x)), and tracks the exact minimum and maximum of
 *    V(x)/V'(x) over ALL integers x of each interval (128-bit cross
 *    multiplication), keeping the least x that attains them.
 *
 * Build:  gcc -O2 -march=native -fopenmp -o rev417 revision_independiente_417.c -lm
 * Run:    ./rev417 X threads prefix [log2(batch)] [query-file]
 *         ./rev417 dump lo hi          (prints "n phi(n)" for lo <= n <= hi)
 *
 * Output files: prefix_grid.txt, prefix_extrema.txt, prefix_alleven.txt,
 * prefix_big.txt, prefix_hist.txt, prefix_nk.txt, prefix_query.txt.
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/mman.h>
#include <omp.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

#ifndef SEGLOG
#define SEGLOG 14
#endif
#define SEG ((u64)1 << SEGLOG)

#define EVENM 0x5555555555555555ULL   /* even bit positions            */
#define AMASK 0x4444444444444444ULL   /* positions = 2 mod 4           */
#define BMASK 0x1010101010101010ULL   /* positions = 4 mod 8           */
#define CMASK 0x0101010101010101ULL   /* positions = 0 mod 8           */

static u64 X, NMAX;
static u64 *T2;                 /* the bitmap described above */
static int dumpmode = 0;

typedef struct { u64 q, inv, c; } item;
static item *PR; static int NPR;    /* odd primes p <= sqrt(NMAX): q = p, inv = p^-1, c = (p-1)*p^-1 */
static item *PW; static int NPW;    /* odd prime powers q = p^k (k >= 2) <= NMAX, inv = p^-1          */

typedef struct { u64 ph, rm; } cell;    /* running phi and running cofactor of one n */

typedef struct {
    u64 *nxp, *nxw;                 /* next multiple of each prime / prime power       */
    int *lkp, *lkw, *hdp, *hdw;     /* per-segment linked lists of the large items     */
    size_t hcap;
    cell *cl;
    u64 *cand; size_t nc, cap;
} tstate;

static int NPS, NWS;                /* number of primes / prime powers below SEG ("small" items) */

static double now(void) {
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

static u64 isqrt64(u64 n) {
    u64 r = (u64)sqrtl((long double)n);
    while (r * r > n) r--;
    while ((r + 1) * (r + 1) <= n) r++;
    return r;
}

static u64 inv64(u64 p) {           /* inverse of odd p modulo 2^64 (Newton) */
    u64 x = p;                      /* correct to 3 bits */
    for (int i = 0; i < 6; i++) x *= 2 - p * x;
    return x;
}

static int cmp_item(const void *a, const void *b) {
    u64 x = ((const item *)a)->q, y = ((const item *)b)->q;
    return x < y ? -1 : x > y;
}

static void setup_primes(u64 nmax) {
    u64 L = isqrt64(nmax) + 1;
    char *s = calloc(L + 1, 1);
    for (u64 i = 2; i * i <= L; i++)
        if (!s[i]) for (u64 j = i * i; j <= L; j += i) s[j] = 1;
    int cnt = 0;
    for (u64 i = 3; i <= L; i += 2) if (!s[i]) cnt++;
    PR = malloc(sizeof(item) * (cnt + 1));
    NPR = 0;
    size_t capw = 1024; PW = malloc(sizeof(item) * capw); NPW = 0;
    for (u64 p = 3; p <= L; p += 2) {
        if (s[p]) continue;
        u64 iv = inv64(p);
        PR[NPR].q = p; PR[NPR].inv = iv; PR[NPR].c = (p - 1) * iv; NPR++;
        if (p > nmax / p) continue;
        u64 q = p * p;
        for (;;) {
            if ((size_t)NPW == capw) { capw *= 2; PW = realloc(PW, sizeof(item) * capw); }
            PW[NPW].q = q; PW[NPW].inv = iv; PW[NPW].c = 0; NPW++;
            if (q > nmax / p) break;
            q *= p;
        }
    }
    qsort(PW, NPW, sizeof(item), cmp_item);
    NPS = 0; while (NPS < NPR && PR[NPS].q < SEG) NPS++;
    NWS = 0; while (NWS < NPW && PW[NWS].q < SEG) NWS++;
    free(s);
}

static void alloc_tstate(tstate *ts) {
    memset(ts, 0, sizeof *ts);
    ts->nxp = malloc(8 * (NPR + 1)); ts->nxw = malloc(8 * (NPW + 1));
    ts->lkp = malloc(sizeof(int) * (NPR + 1)); ts->lkw = malloc(sizeof(int) * (NPW + 1));
    ts->cl = malloc(sizeof(cell) * SEG);
}

static inline void push(tstate *ts, u64 n, u64 v) {
    if (ts->nc + 2 > ts->cap) {
        ts->cap = ts->cap ? ts->cap * 2 : 1 << 16;
        ts->cand = realloc(ts->cand, ts->cap * sizeof(u64));
        if (!ts->cand) { fprintf(stderr, "out of memory (candidates)\n"); exit(1); }
    }
    ts->cand[ts->nc++] = n; ts->cand[ts->nc++] = v;
}

/* phi(n) for a <= n <= b (inclusive); emits candidates (or prints in dump mode).
   Items q < SEG are stepped through every segment; an item q >= SEG hits a
   segment at most once and sits in the linked list of the segment of its
   next multiple. */
static void do_chunk(tstate *ts, u64 a, u64 b) {
    u64 sq = isqrt64(b);
    int np = 0, nw = 0;
    { int lo = 0, hi = NPR; while (lo < hi) { int m = (lo + hi) / 2; if (PR[m].q <= sq) lo = m + 1; else hi = m; } np = lo; }
    { int lo = 0, hi = NPW; while (lo < hi) { int m = (lo + hi) / 2; if (PW[m].q <= b) lo = m + 1; else hi = m; } nw = lo; }
    int nps = np < NPS ? np : NPS, nws = nw < NWS ? nw : NWS;
    size_t nseg = (size_t)((b - a) >> SEGLOG) + 1;
    if (nseg > ts->hcap) {
        ts->hcap = nseg + 16;
        ts->hdp = realloc(ts->hdp, sizeof(int) * ts->hcap); ts->hdw = realloc(ts->hdw, sizeof(int) * ts->hcap);
    }
    u64 *nxp = ts->nxp, *nxw = ts->nxw; int *lkp = ts->lkp, *lkw = ts->lkw, *hdp = ts->hdp, *hdw = ts->hdw;
    cell *cl = ts->cl;
    for (size_t s = 0; s < nseg; s++) hdp[s] = hdw[s] = -1;
    for (int j = 0; j < np; j++) {
        u64 q = PR[j].q, m = (a + q - 1) / q * q; nxp[j] = m;
        if (j >= nps && m <= b) { size_t s = (size_t)((m - a) >> SEGLOG); lkp[j] = hdp[s]; hdp[s] = j; }
    }
    for (int j = 0; j < nw; j++) {
        u64 q = PW[j].q, m = (a + q - 1) / q * q; nxw[j] = m;
        if (j >= nws && m <= b) { size_t s = (size_t)((m - a) >> SEGLOG); lkw[j] = hdw[s]; hdw[s] = j; }
    }
    /* If rem > 1 it is a prime > sq, so the final value is >= ph - ph/sq.
       When ph > TH that is > X and the division can be skipped. */
    u64 TH = ~0ULL;
    if (!dumpmode && b > X && sq >= 3) TH = X + X / (sq - 1) + 2;

    size_t sg = 0;
    for (u64 lo = a; lo <= b; lo += SEG, sg++) {
        u64 hi = lo + SEG - 1; if (hi > b) hi = b;
        u64 len = hi - lo + 1;
        for (u64 i = 0; i < len; i++) {
            u64 n = lo + i;
            int tz = __builtin_ctzll(n);
            cl[i].rm = n >> tz;
            cl[i].ph = tz ? n >> 1 : n;
        }
        for (int j = 0; j < nps; j++) {
            u64 m = nxp[j];
            if (m > hi) continue;
            u64 q = PR[j].q, iv = PR[j].inv, c = PR[j].c, i = m - lo;
            for (; i < len; i += q) { cl[i].ph *= c; cl[i].rm *= iv; }
            nxp[j] = lo + i;
        }
        for (int j = 0; j < nws; j++) {
            u64 m = nxw[j];
            if (m > hi) continue;
            u64 q = PW[j].q, iv = PW[j].inv, i = m - lo;
            for (; i < len; i += q) cl[i].rm *= iv;
            nxw[j] = lo + i;
        }
        for (int j = hdp[sg], nx; j >= 0; j = nx) {
            nx = lkp[j];
            u64 m = nxp[j], i = m - lo;
            cl[i].ph *= PR[j].c; cl[i].rm *= PR[j].inv;
            m += PR[j].q; nxp[j] = m;
            if (m <= b) { size_t s = (size_t)((m - a) >> SEGLOG); lkp[j] = hdp[s]; hdp[s] = j; }
        }
        for (int j = hdw[sg], nx; j >= 0; j = nx) {
            nx = lkw[j];
            u64 m = nxw[j], i = m - lo;
            cl[i].rm *= PW[j].inv;
            m += PW[j].q; nxw[j] = m;
            if (m <= b) { size_t s = (size_t)((m - a) >> SEGLOG); lkw[j] = hdw[s]; hdw[s] = j; }
        }
        if (dumpmode) {
            for (u64 i = 0; i < len; i++) {
                u64 r = cl[i].rm, v = cl[i].ph;
                if (r > 1) v = v / r * (r - 1);
                printf("%llu %llu\n", (unsigned long long)(lo + i), (unsigned long long)v);
            }
            continue;
        }
        for (u64 i0 = 0; i0 < len; i0 += 256) {
            u64 i1 = i0 + 256; if (i1 > len) i1 = len;
            for (u64 i = i0; i < i1; i++) {
                u64 r = cl[i].rm, v = cl[i].ph;
                if (r > 1) {
                    if (v > TH) { cl[i].ph = ~0ULL; continue; }
                    v = v / r * (r - 1);
                    cl[i].ph = v;
                }
                if (v <= X) __builtin_prefetch(&T2[v >> 6]);
            }
            for (u64 i = i0; i < i1; i++) {
                u64 v = cl[i].ph;
                if (v <= X) {
                    u64 w = T2[v >> 6] >> (v & 63);
                    u64 n = lo + i;
                    if (!(w & 1) || ((n & 1) && !(w & 2))) push(ts, n, v);
                }
            }
        }
    }
}

/* ---- statistics filled by the sequential confirmation ---- */
#define MAXDIG 20
#define MAXBIN 512
static u64 hist[MAXDIG + 1][MAXBIN];
static u64 nk[16];
static u64 vpc[3];                 /* confirmed new values by class a, b, c */
static u64 nnew = 1;               /* number of totients found so far (the value 1 included) */
static u64 *big; static size_t nbig, capbig;
static u64 P10[20];
static u64 *Fbuf; static u64 fw0;  /* window of the first-occurrence bitmap */

static u64 *Q, *QM; static size_t nq; static u64 QB[1 << 12];   /* queries: 2^18-bit filter */
static inline unsigned qh(u64 v) { return (unsigned)((v * 0x9E3779B97F4A7C15ULL) >> 46); }

static inline int ndig(u64 v) {
    int bits = 64 - __builtin_clzll(v);
    int t = (bits * 1233) >> 12;
    return t + 1 - (v < P10[t]);
}

static inline void newvalue(u64 n, u64 v) {
    nnew++;
    vpc[(v & 3) == 2 ? 0 : (v & 7) == 4 ? 1 : 2]++;
    if (n <= X) { Fbuf[(n >> 6) - fw0] |= 1ULL << (n & 63); nk[0]++; }
    else nk[(n - 1) / X]++;
    u64 d = n - v, bin = 0;
    if (d >= v / 64) bin = 64 * d / v;
    if (bin >= MAXBIN) bin = MAXBIN - 1;
    hist[ndig(v)][bin]++;
    if (n > 2 * v) {
        if (nbig + 2 > capbig) { capbig = capbig ? 2 * capbig : 4096; big = realloc(big, capbig * sizeof(u64)); }
        big[nbig++] = v; big[nbig++] = n;
    }
    if (nq) {
        unsigned h = qh(v);
        if ((QB[h >> 6] >> (h & 63)) & 1) {
            size_t lo = 0, hi = nq;
            while (lo < hi) { size_t m = (lo + hi) / 2; if (Q[m] < v) lo = m + 1; else hi = m; }
            if (lo < nq && Q[lo] == v) QM[lo] = n;
        }
    }
}

static void confirm(tstate *ts) {
    u64 *c = ts->cand; size_t nc = ts->nc;
    for (size_t k = 0; k < nc; k += 2) {
        if (k + 49 < nc) __builtin_prefetch(&T2[c[k + 49] >> 6], 1);
        u64 n = c[k], v = c[k + 1];
        u64 *w = &T2[v >> 6]; unsigned b = v & 63;
        u64 ww = *w;
        if (!((ww >> b) & 1)) { ww |= 1ULL << b; newvalue(n, v); }
        if (n & 1) ww |= 2ULL << b;
        *w = ww;
    }
}

/* counts of totient bits at positions <= x, by class */
static void popcount_upto(u64 x, u64 out[3]) {
    u64 wl = x >> 6, a = 0, b = 0, c = 0;
    #pragma omp parallel for reduction(+:a,b,c) schedule(static) if (wl > 100000)
    for (u64 w = 0; w < wl; w++) {
        u64 t = T2[w];
        a += __builtin_popcountll(t & AMASK);
        b += __builtin_popcountll(t & BMASK);
        c += __builtin_popcountll(t & CMASK);
    }
    unsigned s = x & 63;
    u64 m = (s == 63) ? ~0ULL : ((1ULL << (s + 1)) - 1);
    u64 t = T2[wl] & m;
    a += __builtin_popcountll(t & AMASK);
    b += __builtin_popcountll(t & BMASK);
    c += __builtin_popcountll(t & CMASK);
    out[0] = a; out[1] = b; out[2] = c;
}

typedef struct { u64 minV, minVp, minx, maxV, maxVp, maxx; } ext;

static void merge(ext *d, const ext *s) {
    if ((u128)s->minV * d->minVp < (u128)d->minV * s->minVp) { d->minV = s->minV; d->minVp = s->minVp; d->minx = s->minx; }
    if ((u128)s->maxV * d->maxVp > (u128)d->maxV * s->maxVp) { d->maxV = s->maxV; d->maxVp = s->maxVp; d->maxx = s->maxx; }
}

static int cmp_pair(const void *a, const void *b) {
    u64 x = *(const u64 *)a, y = *(const u64 *)b;
    return x < y ? -1 : x > y;
}

int main(int argc, char **argv) {
    P10[0] = 1; for (int i = 1; i < 20; i++) P10[i] = P10[i - 1] * 10;

    if (argc >= 4 && !strcmp(argv[1], "dump")) {
        u64 lo = strtoull(argv[2], 0, 10), hi = strtoull(argv[3], 0, 10);
        dumpmode = 1; X = ~0ULL;
        setup_primes(hi);
        tstate ts; alloc_tstate(&ts);
        do_chunk(&ts, lo, hi);
        return 0;
    }
    if (argc < 4) { fprintf(stderr, "usage: %s X threads prefix [log2(batch)] [query-file]\n", argv[0]); return 1; }
    X = strtoull(argv[1], 0, 10);
    int nthr = atoi(argv[2]);
    const char *prefix = argv[3];
    int bslog = argc > 4 ? atoi(argv[4]) : 27;
    const char *qfile = argc > 5 ? argv[5] : NULL;
    u64 BS = 1ULL << bslog;
    omp_set_num_threads(nthr);
    char fn[1024];
    double t0 = now();
    if (X < 10) { fprintf(stderr, "X must be at least 10\n"); return 1; }

    /* K, R(X) = P/P1 and NMAX = floor(X*P/P1), exactly */
    u64 P = 1, P1 = 1; int K = 0;
    for (u64 p = 2;; p++) {
        int pr = 1; for (u64 d = 2; d * d <= p; d++) if (p % d == 0) { pr = 0; break; }
        if (!pr) continue;
        if ((u128)P1 * (p - 1) > X) break;
        P1 *= p - 1; P *= p; K++;
    }
    NMAX = (u64)((u128)X * P / P1);
    printf("X = %llu  K = %d  R = %llu/%llu  NMAX = floor(X*R) = %llu  threads = %d  batch = 2^%d  segment = 2^%d\n",
           (unsigned long long)X, K, (unsigned long long)P, (unsigned long long)P1, (unsigned long long)NMAX, nthr, bslog, SEGLOG);
    fflush(stdout);

    setup_primes(NMAX);
    printf("odd sieving primes: %d (largest %llu), odd prime powers: %d\n", NPR, (unsigned long long)PR[NPR - 1].q, NPW);

    if (qfile) {
        FILE *f = fopen(qfile, "r"); if (!f) { perror(qfile); return 1; }
        size_t cap = 1024; Q = malloc(8 * cap); unsigned long long v;
        while (fscanf(f, "%llu", &v) == 1) { if (nq == cap) { cap *= 2; Q = realloc(Q, 8 * cap); } Q[nq++] = v; }
        fclose(f);
        qsort(Q, nq, 8, cmp_pair);
        size_t m = 0; for (size_t i = 0; i < nq; i++) if (i == 0 || Q[i] != Q[i - 1]) Q[m++] = Q[i];
        nq = m; QM = calloc(nq + 1, 8);
        for (size_t i = 0; i < nq; i++) { unsigned h = qh(Q[i]); QB[h >> 6] |= 1ULL << (h & 63); }
        printf("queries: %zu\n", nq);
    }

    /* grid: every x < 100 and x = m*10^j with 10 <= m <= 100, x <= X */
    size_t ng = 0, capg = 4096; u64 *g = malloc(8 * capg);
    for (u64 x = 1; x < 100 && x <= X; x++) g[ng++] = x;
    for (u64 pw = 10; pw <= X / 10; pw *= 10)
        for (u64 m = (pw == 10 ? 10 : 11); m <= 100; m++) { u64 x = m * pw; if (x <= X && x > g[ng - 1]) g[ng++] = x; }
    if (g[ng - 1] != X) g[ng++] = X;            /* X itself is always a grid point */
    u64 (*ckp)[4] = calloc(ng, sizeof *ckp);    /* V'(x) total and by class, from popcounts */

    size_t nwords = (X + 1) / 64 + 2;
    T2 = mmap(NULL, nwords * 8, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (T2 == MAP_FAILED) { perror("mmap"); return 1; }
    madvise(T2, nwords * 8, MADV_HUGEPAGE);

    snprintf(fn, sizeof fn, "%s_F.bin", prefix);
    int ffd = open(fn, O_RDWR | O_CREAT | O_TRUNC, 0644);
    if (ffd < 0) { perror(fn); return 1; }
    Fbuf = calloc(BS / 64 + 4, 8);
    u64 fcarry = 1ULL << 1, flastw = 0;         /* n = 1 is the first occurrence of the value 1 */

    tstate *TS = calloc(nthr, sizeof(tstate));
    for (int t = 0; t < nthr; t++) alloc_tstate(&TS[t]);
    hist[1][0] = 1;                             /* v = 1, M = 1 */
    nk[0] = 1;

    /* ------------------------------ pass 1 ------------------------------ */
    size_t gi = 0;
    while (gi < ng && g[gi] < 3) { ckp[gi][0] = 1; gi++; }   /* x = 1, 2: only the value 1 */
    u64 A = 3; size_t nbatch = 0; double tlast = t0, tconf = 0, tpop = 0; u64 ncand = 0;
    while (A <= NMAX) {
        u64 B = A + BS - 1; if (B > NMAX) B = NMAX;
        if (gi < ng && g[gi] <= B) B = g[gi];
        u64 S = B - A + 1;
        int nt = nthr; if (S < (u64)nt * 65536) { nt = (int)(S / 65536); if (nt < 1) nt = 1; }
        #pragma omp parallel num_threads(nt)
        {
            int t = omp_get_thread_num();
            u64 a = A + (u64)((u128)S * t / nt), b = A + (u64)((u128)S * (t + 1) / nt) - 1;
            TS[t].nc = 0;
            if (a <= b) do_chunk(&TS[t], a, b);
        }
        double tc = now();
        int fact = A <= X;
        u64 fB = B < X ? B : X;
        if (fact) {
            fw0 = A >> 6;
            size_t nwF = (size_t)((fB >> 6) - fw0 + 1);
            memset(Fbuf, 0, nwF * 8);
            if (fw0 == flastw) Fbuf[0] = fcarry;
        }
        for (int t = 0; t < nt; t++) { confirm(&TS[t]); ncand += TS[t].nc / 2; }
        if (fact) {
            size_t nwF = (size_t)((fB >> 6) - fw0 + 1);
            if (pwrite(ffd, Fbuf, nwF * 8, (off_t)fw0 * 8) != (ssize_t)(nwF * 8)) { perror("pwrite"); return 1; }
            flastw = fB >> 6; fcarry = Fbuf[nwF - 1];
        }
        tconf += now() - tc;
        if (gi < ng && B == g[gi]) {
            double tp = now();
            u64 pc[3]; popcount_upto(B, pc);
            ckp[gi][0] = 1 + pc[0] + pc[1] + pc[2]; ckp[gi][1] = pc[0]; ckp[gi][2] = pc[1]; ckp[gi][3] = pc[2];
            if (ckp[gi][0] != nnew || pc[0] != vpc[0] || pc[1] != vpc[1] || pc[2] != vpc[2]) {
                printf("INTERNAL MISMATCH at x = %llu: popcount %llu vs confirmed %llu\n",
                       (unsigned long long)B, (unsigned long long)ckp[gi][0], (unsigned long long)nnew);
                return 2;
            }
            gi++;
            tpop += now() - tp;
        }
        nbatch++;
        double tn = now();
        if (tn - tlast > 60 || B == NMAX) {
            printf("n <= %llu (%.2f%%)  totients %llu  candidates %llu  %.0f s (confirm %.0f s, popcount %.0f s)\n",
                   (unsigned long long)B, 100.0 * B / NMAX, (unsigned long long)nnew, (unsigned long long)ncand,
                   tn - t0, tconf, tpop);
            fflush(stdout); tlast = tn;
        }
        A = B + 1;
    }
    if (gi != ng) { printf("INTERNAL ERROR: grid not exhausted\n"); return 2; }
    double t1 = now();
    printf("pass 1 done: %.0f s, %zu batches, V(X) = %llu, V'(X) = %llu\n", t1 - t0, nbatch,
           (unsigned long long)nnew, (unsigned long long)ckp[ng - 1][0]);
    fflush(stdout);

    /* ------------------------------ pass 2 ------------------------------ */
    u64 V = 1, Vp = 1, W = 0, Vc3[3] = {0, 0, 0};
    u64 (*gr)[6] = calloc(ng, sizeof *gr);       /* V, V', W, Va, Vb, Vc at grid points */
    ext *el = calloc(ng, sizeof(ext));           /* el[i]: closed interval [g[i], g[i+1]] */
    u64 *alle = malloc(8 * 100000); size_t nalle = 0;
    size_t FBW = 1 << 20; u64 *fb = malloc(8 * FBW); u64 fb0 = 0, fbn = 0;
    gr[0][0] = 1; gr[0][1] = 1;
    for (size_t i = 1; i < ng; i++) {
        u64 lo = g[i - 1], hi = g[i];
        ext e = { V, Vp, lo, V, Vp, lo };
        u64 wlo = (lo + 1) >> 6, whi = hi >> 6;
        for (u64 w = wlo; w <= whi; w++) {
            if (w >= fb0 + fbn) {
                fb0 = w;
                ssize_t r = pread(ffd, fb, FBW * 8, (off_t)w * 8);
                if (r <= 0) { printf("INTERNAL ERROR: F file short\n"); return 2; }
                fbn = (u64)r / 8;
            }
            u64 m = ~0ULL;
            if (w == wlo) m &= ~0ULL << ((lo + 1) & 63);
            if (w == whi) { unsigned s = hi & 63; if (s != 63) m &= (1ULL << (s + 1)) - 1; }
            u64 tw = T2[w], tot = tw & EVENM & m, f = fb[w - fb0] & m;
            if (tot) {
                Vc3[0] += __builtin_popcountll(tot & AMASK);
                Vc3[1] += __builtin_popcountll(tot & BMASK);
                Vc3[2] += __builtin_popcountll(tot & CMASK);
                u64 no = tot & ~((tw >> 1) & EVENM);
                while (no) {
                    unsigned b = __builtin_ctzll(no); no &= no - 1; W++;
                    if (nalle < 100000) alle[nalle++] = (w << 6) | b;
                }
            }
            u64 ev = tot | f;
            while (ev) {
                unsigned b = __builtin_ctzll(ev); u64 bit = 1ULL << b; ev &= ev - 1;
                int dv = (tot & bit) != 0, df = (f & bit) != 0;
                V += dv; Vp += df;
                u64 x = (w << 6) | b;
                if (dv && (u128)V * e.maxVp > (u128)e.maxV * Vp) { e.maxV = V; e.maxVp = Vp; e.maxx = x; }
                if (df && (u128)V * e.minVp < (u128)e.minV * Vp) { e.minV = V; e.minVp = Vp; e.minx = x; }
            }
        }
        el[i - 1] = e;
        gr[i][0] = V; gr[i][1] = Vp; gr[i][2] = W; gr[i][3] = Vc3[0]; gr[i][4] = Vc3[1]; gr[i][5] = Vc3[2];
        if (Vp != ckp[i][0]) {
            printf("INTERNAL MISMATCH (pass 2) at x = %llu: V' from marks %llu vs popcount %llu\n",
                   (unsigned long long)hi, (unsigned long long)Vp, (unsigned long long)ckp[i][0]);
            return 2;
        }
    }
    if (V != nnew) { printf("INTERNAL MISMATCH: V(X) pass 2 = %llu vs pass 1 = %llu\n", (unsigned long long)V, (unsigned long long)nnew); return 2; }
    u64 E = 0; for (int k = 1; k < 16; k++) E += nk[k];
    if (E != V - Vp) { printf("INTERNAL MISMATCH: sum N_k != V - V'\n"); return 2; }
    double t2 = now();
    printf("pass 2 done: %.0f s\n", t2 - t1);

    /* ------------------------------ output ------------------------------ */
    FILE *f;
    snprintf(fn, sizeof fn, "%s_grid.txt", prefix); f = fopen(fn, "w");
    fprintf(f, "# x V V' E W Va Vb Vc V'a V'b V'c   (X = %llu, NMAX = %llu)\n", (unsigned long long)X, (unsigned long long)NMAX);
    for (size_t i = 0; i < ng; i++)
        fprintf(f, "%llu %llu %llu %llu %llu %llu %llu %llu %llu %llu %llu\n", (unsigned long long)g[i],
                (unsigned long long)gr[i][0], (unsigned long long)gr[i][1], (unsigned long long)(gr[i][0] - gr[i][1]),
                (unsigned long long)gr[i][2], (unsigned long long)gr[i][3], (unsigned long long)gr[i][4], (unsigned long long)gr[i][5],
                (unsigned long long)ckp[i][1], (unsigned long long)ckp[i][2], (unsigned long long)ckp[i][3]);
    fclose(f);

    snprintf(fn, sizeof fn, "%s_extrema.txt", prefix); f = fopen(fn, "w");
    fprintf(f, "# kind lo hi  minV minV' minx  maxV maxV' maxx   (E: consecutive grid points; I: [m*10^j,(m+1)*10^j], m = 1..9; D: decade)\n");
    for (size_t i = 0; i + 1 < ng; i++)
        fprintf(f, "E %llu %llu  %llu %llu %llu  %llu %llu %llu\n", (unsigned long long)g[i], (unsigned long long)g[i + 1],
                (unsigned long long)el[i].minV, (unsigned long long)el[i].minVp, (unsigned long long)el[i].minx,
                (unsigned long long)el[i].maxV, (unsigned long long)el[i].maxVp, (unsigned long long)el[i].maxx);
    for (int kind = 0; kind < 2; kind++)
        for (u64 pw = 1; pw <= X / (kind ? 10 : 2); pw *= 10)
            for (u64 m = 1; m <= (kind ? 1 : 9); m++) {
                u64 lo = m * pw, hi = kind ? 10 * pw : (m + 1) * pw;
                if (hi > X) continue;
                size_t i0 = 0; while (g[i0] != lo) i0++;
                ext e = el[i0]; size_t i = i0 + 1;
                while (g[i] != hi) { merge(&e, &el[i]); i++; }
                fprintf(f, "%c %llu %llu  %llu %llu %llu  %llu %llu %llu\n", kind ? 'D' : 'I', (unsigned long long)lo, (unsigned long long)hi,
                        (unsigned long long)e.minV, (unsigned long long)e.minVp, (unsigned long long)e.minx,
                        (unsigned long long)e.maxV, (unsigned long long)e.maxVp, (unsigned long long)e.maxx);
            }
    fclose(f);

    snprintf(fn, sizeof fn, "%s_alleven.txt", prefix); f = fopen(fn, "w");
    fprintf(f, "# totients <= %llu with no odd preimage (%llu of them)\n", (unsigned long long)X, (unsigned long long)W);
    for (size_t i = 0; i < nalle; i++) fprintf(f, "%llu\n", (unsigned long long)alle[i]);
    fclose(f);

    qsort(big, nbig / 2, 16, cmp_pair);
    snprintf(fn, sizeof fn, "%s_big.txt", prefix); f = fopen(fn, "w");
    fprintf(f, "# totients v <= %llu with M(v) > 2v: v M(v)   (%zu of them)\n", (unsigned long long)X, nbig / 2);
    for (size_t i = 0; i < nbig; i += 2) fprintf(f, "%llu %llu\n", (unsigned long long)big[i], (unsigned long long)big[i + 1]);
    fclose(f);

    snprintf(fn, sizeof fn, "%s_hist.txt", prefix); f = fopen(fn, "w");
    fprintf(f, "# digits_of_v bin count : totients v <= %llu with floor(64 (M(v)-v)/v) = bin\n", (unsigned long long)X);
    for (int d = 1; d <= MAXDIG; d++) for (int b = 0; b < MAXBIN; b++)
        if (hist[d][b]) fprintf(f, "%d %d %llu\n", d, b, (unsigned long long)hist[d][b]);
    fclose(f);

    snprintf(fn, sizeof fn, "%s_nk.txt", prefix); f = fopen(fn, "w");
    fprintf(f, "# k N_k = #{v <= X : kX < M(v) <= (k+1)X}   (X = %llu; N_0 = V'(X))\n", (unsigned long long)X);
    for (int k = 0; k < 16; k++) if (nk[k]) fprintf(f, "%d %llu\n", k, (unsigned long long)nk[k]);
    fclose(f);

    if (nq) {
        snprintf(fn, sizeof fn, "%s_query.txt", prefix); f = fopen(fn, "w");
        fprintf(f, "# v is_totient M(v) has_odd_preimage\n");
        for (size_t i = 0; i < nq; i++) {
            u64 v = Q[i]; int it = 0, od = 0; u64 M = 0;
            if (v == 1) { it = 1; od = 1; M = 1; }
            else if (!(v & 1) && v <= X) { u64 w = T2[v >> 6] >> (v & 63); it = w & 1; od = (w >> 1) & 1; M = QM[i]; }
            fprintf(f, "%llu %d %llu %d\n", (unsigned long long)v, it, (unsigned long long)M, od);
        }
        fclose(f);
    }
    close(ffd);
    snprintf(fn, sizeof fn, "%s_F.bin", prefix); unlink(fn);
    printf("FINAL X=%llu V=%llu V'=%llu E=%llu W=%llu  big=%zu  total %.0f s\n", (unsigned long long)X,
           (unsigned long long)V, (unsigned long long)Vp, (unsigned long long)(V - Vp), (unsigned long long)W, nbig / 2, now() - t0);
    return 0;
}

