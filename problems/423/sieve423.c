/* Erdős #423 — exact census of the integers omitted by Hofstadter's consecutive-sum sequence (OEIS A005243).
 *
 * C/OpenMP version of sieve423.mjs (same lemmas, WRITEUP sections 2 and 3; written separately, 64-bit integers).
 *   A = {1, 2} ∪ {sums of at least two consecutive terms of A};  a hole is a positive integer not in A.
 *   Frontier lemma: if A is known below T and P is the largest term below T, every block containing a term >= T
 *   has sum >= T + P, so [T, T + P) is decided by blocks of terms < T.
 *
 * build:  gcc -O2 -fopenmp -o sieve423 sieve423.c -lm
 * usage:  ./sieve423 <log2 limit> <threads> <output prefix> [holes file to resume from] [T of that file]
 * output: <prefix>_log.txt (one line per stage), <prefix>_holes.txt (all holes below the frontier, rewritten
 *         after every stage), <prefix>_T.txt (the frontier).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <omp.h>

typedef uint64_t u64;
typedef int64_t i64;
#define INF UINT64_MAX
#define SUBLOG 22
#define SUB ((u64)1 << SUBLOG)

static u64 *h;            /* sorted holes below T */
static i64 K;             /* number of holes */
static u64 T;             /* frontier */

static i64 lower_bound(u64 x) {            /* first index i with h[i] >= x */
    i64 a = 0, b = K;
    while (a < b) { i64 mid = (a + b) >> 1; if (h[mid] < x) a = mid + 1; else b = mid; }
    return a;
}

/* block of m consecutive terms starting at the first term >= u0: first term, last term, sum (INF if it leaves [1,T)) */
static void block(u64 u0, u64 m, u64 *pu, u64 *pw, u64 *ps) {
    u64 u = u0; i64 iu = lower_bound(u);
    while (iu < K && h[iu] == u) { u++; iu++; }           /* u is a term; iu = first hole > u */
    u64 w = u + m - 1; i64 c = 0;
    for (;;) {
        i64 iw = lower_bound(w + 1);
        i64 c2 = iw - iu;                                   /* holes in (u, w] */
        if (c2 == c) break;
        c = c2; w = u + m - 1 + (u64)c;
    }
    *pu = u; *pw = w;
    if (w >= T) { *ps = INF; return; }
    unsigned __int128 s = (unsigned __int128)(u + w) * (w - u + 1) / 2;
    for (i64 i = iu; i < iu + c; i++) s -= h[i];
    *ps = (s > ((unsigned __int128)1 << 62)) ? INF : (u64)s;
}

typedef struct { u64 *v; i64 n, cap; u64 marks; } vec;
static void push(vec *a, u64 x) {
    if (a->n == a->cap) { a->cap = a->cap ? 2 * a->cap : 256; a->v = realloc(a->v, a->cap * sizeof(u64)); if (!a->v) { perror("realloc"); exit(1); } }
    a->v[a->n++] = x;
}

static void run_chunk(u64 lo, u64 hi, vec *out) {
    u64 mcap = (u64)ceil(sqrt(2.0 * (double)hi)) + 8;
    u64 *U = malloc(mcap * sizeof(u64)), *W = malloc(mcap * sizeof(u64)), *SS = malloc(mcap * sizeof(u64));
    i64 *PU = malloc(mcap * sizeof(i64)), *PW = malloc(mcap * sizeof(i64));
    uint32_t *bits = malloc((SUB / 32) * sizeof(uint32_t));
    if (!U || !W || !SS || !PU || !PW || !bits) { perror("malloc"); exit(1); }
    u64 marks = 0, mmax = 1;
    for (u64 sublo = lo; sublo < hi; sublo += SUB) {
        u64 subhi = sublo + SUB < hi ? sublo + SUB : hi;
        memset(bits, 0, (SUB / 32) * sizeof(uint32_t));
        for (;;) {                                           /* lengths that become relevant in this sub-window */
            u64 m = mmax + 1, u, w, s;
            block(1, m, &u, &w, &s);
            if (s >= subhi) break;
            if (m >= mcap) { fprintf(stderr, "mcap too small\n"); exit(1); }
            u64 a = 1, b = 1;
            { u64 tri = m * (m - 1) / 2; if (sublo > tri) { b = (sublo - tri + m - 1) / m; if (b < 1) b = 1; } }
            block(b, m, &u, &w, &s);
            if (s < sublo) { fprintf(stderr, "bisection upper end too small\n"); exit(1); }
            while (a < b) {
                u64 mid = (a + b) / 2;
                block(mid, m, &u, &w, &s);
                if (s >= sublo) b = mid; else a = mid + 1;
            }
            block(a, m, &u, &w, &s);
            U[m] = u; W[m] = w; SS[m] = s; PU[m] = lower_bound(u + 1); PW[m] = lower_bound(w + 1);
            mmax = m;
        }
        for (u64 m = 2; m <= mmax; m++) {
            u64 S = SS[m];
            if (S >= subhi) continue;
            u64 u = U[m], w = W[m]; i64 pu = PU[m], pw = PW[m];
            while (S < subhi) {
                /* r = advances that skip no hole; during them the sum grows by the constant step w - u + 1 */
                u64 hu = pu < K ? h[pu] : INF, hw = pw < K ? h[pw] : T;
                u64 r = hu - u - 1, r2 = hw - w - 1, r3 = T - 1 - w;
                if (r2 < r) r = r2; if (r3 < r) r = r3;
                u64 step = w - u + 1;
                u64 need = (subhi - S + step - 1) / step;
                u64 n = r < need ? r : need;
                if (n > 0) {
                    u64 d = S - sublo;
                    for (u64 k = 0; k < n; k++) { bits[d >> 5] |= (uint32_t)1 << (d & 31); d += step; }
                    marks += n; S += n * step; u += n; w += n;
                    if (S >= subhi) break;
                }
                u64 d = S - sublo;
                bits[d >> 5] |= (uint32_t)1 << (d & 31);
                marks++;
                u64 u2 = u + 1; while (pu < K && h[pu] == u2) { u2++; pu++; }
                u64 w2 = w + 1; while (pw < K && h[pw] == w2) { w2++; pw++; }
                if (w2 >= T) { S = INF; break; }
                S += w2 - u; u = u2; w = w2;
            }
            U[m] = u; W[m] = w; SS[m] = S; PU[m] = pu; PW[m] = pw;
        }
        u64 n = subhi - sublo;
        for (u64 v = 0; v < n; v++) {
            if ((v & 31) == 0 && v + 32 <= n && bits[v >> 5] == 0xFFFFFFFFu) { v += 31; continue; }
            if (!((bits[v >> 5] >> (v & 31)) & 1)) push(out, sublo + v);
        }
    }
    out->marks = marks;
    free(U); free(W); free(SS); free(PU); free(PW); free(bits);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s <log2 limit> <threads> <prefix> [holes file] [T]\n", argv[0]); return 1; }
    int LOG = atoi(argv[1]), NW = atoi(argv[2]);
    const char *prefix = argv[3];
    u64 LIMIT = (u64)1 << LOG;
    omp_set_num_threads(NW);
    char name[512];
    i64 cap = 1 << 20;
    h = malloc(cap * sizeof(u64)); K = 0;
    if (argc >= 6) {
        FILE *f = fopen(argv[4], "r"); if (!f) { perror("holes file"); return 1; }
        unsigned long long x;
        while (fscanf(f, "%llu", &x) == 1) { if (K == cap) { cap *= 2; h = realloc(h, cap * sizeof(u64)); } h[K++] = x; }
        fclose(f);
        T = strtoull(argv[5], NULL, 10);
        printf("resumed at T = %llu with %lld holes\n", (unsigned long long)T, (long long)K);
    } else {
        /* literal start: mark every block sum ending at each accepted term */
        const u64 T0 = 4096;
        unsigned char *is = calloc(T0 + 1, 1); u64 *terms = malloc(T0 * sizeof(u64)); i64 nt = 0;
        is[1] = is[2] = 1;
        for (u64 v = 1; v <= T0; v++) {
            if (!is[v]) continue;
            u64 s = v;
            for (i64 i = nt - 1; i >= 0; i--) { s += terms[i]; if (s > T0) break; is[s] = 1; }
            terms[nt++] = v;
        }
        for (u64 v = 1; v < T0; v++) if (!is[v]) h[K++] = v;
        T = T0; free(is); free(terms);
    }
    snprintf(name, sizeof name, "%s_log.txt", prefix);
    FILE *lg = fopen(name, "a");
    while (T < LIMIT) {
        u64 P = T - 1; { i64 i = K - 1; while (i >= 0 && h[i] == P) { P--; i--; } }
        u64 next = T + P < LIMIT ? T + P : LIMIT;
        u64 span = next - T;
        u64 per = (span + 8 * (u64)NW - 1) / (8 * (u64)NW);
        u64 DELTA = SUB * ((per + SUB - 1) / SUB); if (DELTA < SUB) DELTA = SUB;
        i64 nch = (i64)((span + DELTA - 1) / DELTA);
        vec *res = calloc(nch, sizeof(vec));
        double t0 = omp_get_wtime();
        #pragma omp parallel for schedule(dynamic, 1)
        for (i64 c = 0; c < nch; c++) {
            u64 lo = T + (u64)c * DELTA, hi = lo + DELTA < next ? lo + DELTA : next;
            run_chunk(lo, hi, &res[c]);
        }
        u64 marks = 0; i64 found = 0;
        for (i64 c = 0; c < nch; c++) { marks += res[c].marks; found += res[c].n; }
        while (K + found > cap) { cap *= 2; h = realloc(h, cap * sizeof(u64)); }
        for (i64 c = 0; c < nch; c++) { for (i64 i = 0; i < res[c].n; i++) h[K++] = res[c].v[i]; free(res[c].v); }
        free(res);
        char line[512];
        snprintf(line, sizeof line, "stage [%llu, %llu): P=%llu windows=%lld marks=%llu new_holes=%lld total_holes=%lld sec=%.1f",
                 (unsigned long long)T, (unsigned long long)next, (unsigned long long)P, (long long)nch,
                 (unsigned long long)marks, (long long)found, (long long)K, omp_get_wtime() - t0);
        puts(line); fflush(stdout); fprintf(lg, "%s\n", line); fflush(lg);
        T = next;
        snprintf(name, sizeof name, "%s_holes.tmp", prefix);
        FILE *f = fopen(name, "w");
        for (i64 i = 0; i < K; i++) fprintf(f, "%llu\n", (unsigned long long)h[i]);
        fclose(f);
        char name2[512]; snprintf(name2, sizeof name2, "%s_holes.txt", prefix);
        rename(name, name2);
        snprintf(name, sizeof name, "%s_T.txt", prefix);
        f = fopen(name, "w"); fprintf(f, "%llu\n", (unsigned long long)T); fclose(f);
    }
    fclose(lg);
    return 0;
}
