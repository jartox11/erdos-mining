/* Erdős #357 — engine 1b ("fast"): the search tree of seg_fwd.c / seg_tab.c, with a faster node.
   Increasing sequences s_1 < ... < s_n in {1..N} (N <= 126) with all segment sums distinct, left to right.

   State after j terms: tv[0..j] = the sums of the segments ending at the last term, with tv[j] = 0
   (tv[a] = s_{a+1} + ... + s_j), and the bitset D of all segment sums so far.
   A next term x is admissible iff no tv[a] + x lies in D, i.e. iff x is not in  U_a (D - tv[a]).
   The 128-bit window [0,128) of each translate D - tv[a] is extracted with two shifts, so the whole set
   of admissible next terms is obtained at once (bit x of ~bad).  This is the same admissibility test as
   in seg_fwd.c ((T + x) disjoint from D, T containing 0), evaluated for all x simultaneously.
   Pruning rules, order of children and node counting are identical to seg_fwd.c:
     room: at least n - j values of (s_j, N] outside D;   cap: next term <= N - (n - j - 1).
   Hence node counts must agree with seg_fwd.c / seg_tab.c task by task.

   Usage: seg_fast n N [stop_at_first=1] [lo_task hi_task]
   Build: gcc -O3 -march=native -fopenmp -o seg_fast seg_fast.c
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#define MAXN 64
#define W 64                        /* D has 64*W = 4096 bits, plus 3 padding words */
typedef uint64_t u64;
typedef unsigned __int128 u128;
static int n, N, stop_first = 1;
static volatile int g_found = 0;
typedef struct { u64 D[W + 3]; int tv[MAXN + 1]; int nw; } St;       /* nw = words of D in use */
typedef struct { St st[MAXN + 1]; int s[MAXN + 1]; u64 nodes; int found; int wit[MAXN + 1]; } Ctx;

static inline u128 window(const u64 *D, int t) {          /* bits [t, t+128) of D as a 128-bit integer */
    int w = t >> 6, sh = t & 63;
    u128 lo = ((u128)D[w + 1] << 64) | D[w];
    u128 r = lo >> sh;
    r |= ((u128)D[w + 2] << 64 << 1) << (63 - sh) >> 0;   /* (D[w+2] << (128 - sh)), safe for sh = 0 */
    return r;
}
static inline u128 range_mask(int lo, int hi) {           /* bits lo..hi, 1 <= lo, hi <= 127 */
    if (lo > hi) return 0;
    u128 a = ~(u128)0 << lo;
    u128 b = (hi >= 127) ? ~(u128)0 : (((u128)1 << (hi + 1)) - 1);
    return a & b;
}
static inline int pop128(u128 v) { return __builtin_popcountll((u64)v) + __builtin_popcountll((u64)(v >> 64)); }

static void dfs(Ctx *c, int j, int last) {
    c->nodes++;
    if (j == n) { c->found = 1; memcpy(c->wit, c->s, sizeof(int) * n); if (stop_first) g_found = 1; return; }
    St *p = &c->st[j];
    int lo = last + 1, hi = N - (n - j - 1);
    u128 d0 = ((u128)p->D[1] << 64) | p->D[0];
    if (pop128(~d0 & range_mask(lo, N)) < n - j) return;                 /* room */
    u128 bad = d0;
    for (int a = 0; a < j; a++) bad |= window(p->D, p->tv[a]);          /* tv[j] = 0 gives d0 */
    u128 cand = ~bad & range_mask(lo, hi);
    St *q = &c->st[j + 1];
    while (cand) {
        int x = ((u64)cand) ? __builtin_ctzll((u64)cand) : 64 + __builtin_ctzll((u64)(cand >> 64));
        cand &= cand - 1;
        int nw = ((p->tv[0] + x) >> 6) + 1;                /* largest new sum is tv[0] + x = total */
        for (int w = 0; w < p->nw; w++) q->D[w] = p->D[w];
        for (int w = p->nw; w < nw + 3; w++) q->D[w] = 0;
        for (int a = 0; a <= j; a++) { int v = p->tv[a] + x; q->tv[a] = v; q->D[v >> 6] |= 1ULL << (v & 63); }
        q->tv[j + 1] = 0; q->nw = nw;
        c->s[j] = x;
        dfs(c, j + 1, x);
        if (g_found) return;
    }
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: seg_fast n N [stop_at_first] [lo_task hi_task]\n"); return 2; }
    n = atoi(argv[1]); N = atoi(argv[2]); if (argc > 3) stop_first = atoi(argv[3]);
    long long maxtot = 0; for (int i = 0; i < n; i++) maxtot += N - i;
    if (n < 3 || n > MAXN || N < n || N > 126 || maxtot + 256 >= 64LL * W) { fprintf(stderr, "parameters out of range\n"); return 2; }
    /* depths 0 and 1 with the same rules, collecting depth-2 tasks */
    int cap = (N + 1) * (N + 1), nt = 0; int (*task)[2] = malloc(sizeof(int[2]) * cap);
    u64 top_nodes = 1;
    if (N >= n)                                               /* root room: all N values are free */
        for (int x1 = 1; x1 <= N - (n - 1); x1++) {
            top_nodes++;                                      /* depth-1 node {x1}: D = {x1} */
            if (N - x1 < n - 1) continue;                     /* room: values of (x1, N], none in D */
            for (int x2 = x1 + 1; x2 <= N - (n - 2); x2++) {  /* x2 != x1 and x1 + x2 != x1: admissible */
                task[nt][0] = x1; task[nt][1] = x2; nt++;
            }
        }
    int tlo = 0, thi = nt - 1;
    if (argc > 5) { tlo = atoi(argv[4]); thi = atoi(argv[5]); if (thi > nt - 1) thi = nt - 1; }
    printf("seg_fast n=%d N=%d tasks=%d top_nodes=%llu threads=%d range=%d..%d\n", n, N, nt, (unsigned long long)top_nodes, omp_get_max_threads(), tlo, thi);
    fflush(stdout);
    u64 total = top_nodes; int anyfound = 0; int wit[MAXN + 1];
    #pragma omp parallel
    {
        Ctx *c = aligned_alloc(64, (sizeof(Ctx) + 63) / 64 * 64);
        #pragma omp for schedule(dynamic, 1)
        for (int t = tlo; t <= thi; t++) {
            if (g_found) continue;
            c->nodes = 0; c->found = 0;
            int x1 = task[t][0], x2 = task[t][1];
            St *q = &c->st[2]; memset(q, 0, sizeof(St));
            q->tv[0] = x1 + x2; q->tv[1] = x2; q->tv[2] = 0; q->nw = ((x1 + x2) >> 6) + 1;
            int v3[3] = { x1, x2, x1 + x2 };
            for (int i = 0; i < 3; i++) q->D[v3[i] >> 6] |= 1ULL << (v3[i] & 63);
            c->s[0] = x1; c->s[1] = x2;
            dfs(c, 2, x2);
            #pragma omp critical
            {
                int complete = !(g_found && !c->found);
                printf("task %d %d %llu %s\n", x1, x2, (unsigned long long)c->nodes, c->found ? "FOUND" : (complete ? "none" : "interrupted"));
                if (c->found && !anyfound) { anyfound = 1; memcpy(wit, c->wit, sizeof(int) * n); }
                total += c->nodes; fflush(stdout);
            }
        }
        free(c);
    }
    if (anyfound) { printf("RESULT found m %d %d nodes>=%llu :", n, N, (unsigned long long)total); for (int i = 0; i < n; i++) printf(" %d", wit[i]); printf("\n"); }
    else printf("RESULT none m %d %d %llu%s\n", n, N, (unsigned long long)total, (tlo == 0 && thi == nt - 1) ? "" : " (PARTIAL RANGE)");
    return 0;
}
