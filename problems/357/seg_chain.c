/* Erdős #357 — engine A ("chain"): left-to-right search with the chain bound.
   Question: is there an increasing sequence s_1 < ... < s_n in {1..N} (N <= 126) all of whose segment
   sums s_i + ... + s_k (i <= k) are pairwise distinct?

   NODE.  A node is a valid prefix s_1 < ... < s_j (all its segment sums distinct), j < n, r = n - j.
     D = set of segment sums of the prefix;   tv[a] = s_{a+1} + ... + s_j  (a = 0..j; tv[j] = 0);
     B = { b >= 1 : tv[a] + b in D for some a in 0..j }   (so x is an admissible next term iff x not in B;
         note D is a subset of B, and B' = (B >> x) | D' when x is appended);
     C = { v : s_j < v <= N, v not in D }   ("free" values);
     L(u), u in C: the largest l such that there are u = c_1 < c_2 < ... < c_l in C with
         c_i + c_{i+1} not in D for all i   (L(u) = 1 + max(0, max L(v) over v in C, v > u, u + v not in D)).
   CHILDREN of the node (the rule, which every engine must implement exactly):
     r = 1:   all x in C with x not in B;
     r >= 2:  all x in C with x not in B for which some v in C, v > x, has x + v not in B and L(v) >= r - 1.
   Children are visited in increasing x.  A prefix of length n is a solution.

   SOUNDNESS.  Let s_1 < ... < s_n be a solution extending the prefix, t_i = s_{j+i}.  Each t_i is a
   segment sum of the solution not among the prefix's, so t_i is in C; t_i + t_{i+1} likewise is not in
   D; hence t_2 < ... < t_r is a chain and L(t_2) >= r - 1.  The segments ending at t_1 give
   tv[a] + t_1 not in D (t_1 not in B); those ending at t_2 give tv[a] + t_1 + t_2 not in D, i.e.
   t_1 + t_2 not in B.  So t_1 is a child, and by induction the search reaches every solution.

   The tree is cut at depth 2 (tasks = children of children of the root, i.e. pairs (s_1, s_2)); each
   task prints one line.  Node count = number of calls of dfs (root and depth-1 nodes included).

   Usage: seg_chain n N [stop_at_first=1] [lo_task hi_task]
   Build: gcc -O3 -march=native -fopenmp -o seg_chain seg_chain.c
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#define MAXN 64
#define W 64
typedef uint64_t u64;
typedef unsigned __int128 u128;
static int n, N, stop_first = 1;
static volatile int g_found = 0;
typedef struct { u64 D[W + 4]; u64 B[W + 4]; int tv[MAXN + 1]; int nw; int last; } St;
typedef struct { St st[MAXN + 1]; int s[MAXN + 1]; u64 nodes; int found; int wit[MAXN + 1];
                 int ntask; int (*task)[2]; } Ctx;      /* task collection (depth 2) when task != NULL */

static inline u128 window(const u64 *D, int t) {          /* bits [t, t+128) */
    int w = t >> 6, sh = t & 63;
    u128 r = (((u128)D[w + 1] << 64) | D[w]) >> sh;
    r |= (((u128)D[w + 2] << 64) << 1) << (63 - sh);
    return r;
}
static inline u64 win64(const u64 *D, int t) {            /* bits [t, t+64) */
    int w = t >> 6, sh = t & 63;
    return (D[w] >> sh) | ((D[w + 1] << 1) << (63 - sh));
}
static inline u128 range_mask(int lo, int hi) {
    if (lo > hi) return 0;
    u128 a = ~(u128)0 << lo;
    u128 b = (hi >= 127) ? ~(u128)0 : (((u128)1 << (hi + 1)) - 1);
    return a & b;
}
static inline int pop128(u128 v) { return __builtin_popcountll((u64)v) + __builtin_popcountll((u64)(v >> 64)); }
static inline int hibit(u128 v) { return ((u64)(v >> 64)) ? 127 - __builtin_clzll((u64)(v >> 64)) : 63 - __builtin_clzll((u64)v); }
static inline int lobit(u128 v) { return ((u64)v) ? __builtin_ctzll((u64)v) : 64 + __builtin_ctzll((u64)(v >> 64)); }

static void make_child(const St *p, St *q, int j, int x) {
    int nw = ((p->tv[0] + x) >> 6) + 1;
    for (int w = 0; w < p->nw; w++) q->D[w] = p->D[w];
    for (int w = p->nw; w < nw + 4; w++) q->D[w] = 0;
    for (int a = 0; a <= j; a++) { int v = p->tv[a] + x; q->tv[a] = v; q->D[v >> 6] |= 1ULL << (v & 63); }
    q->tv[j + 1] = 0; q->nw = nw; q->last = x;
    int ws = x >> 6, bs = x & 63;
    for (int w = 0; w < nw; w++) {                         /* B' = (B >> x) | D' ; words of p->B beyond p->nw are 0 */
        u64 lo = (w + ws < p->nw + 2) ? p->B[w + ws] : 0, hi = (w + ws + 1 < p->nw + 2) ? p->B[w + ws + 1] : 0;
        q->B[w] = (lo >> bs) | ((hi << 1) << (63 - bs)) | q->D[w];
    }
    for (int w = nw; w < nw + 4; w++) q->B[w] = 0;
}
static void dfs(Ctx *c, int j) {
    c->nodes++;
    if (j == n) { c->found = 1; memcpy(c->wit, c->s, sizeof(int) * n); if (stop_first) g_found = 1; return; }
    St *p = &c->st[j];
    int r = n - j;
    if (N - p->last <= 64) {                               /* fast path: all of C fits in one 64-bit word */
        int base = p->last + 1;                            /* bit i <-> value base + i */
        int span = N - p->last;                            /* number of values in (last, N] */
        u64 full = span == 64 ? ~0ULL : ((1ULL << span) - 1);
        u64 C = ~win64(p->D, base) & full;
        u64 xs = C & ~win64(p->B, base), cand = 0;
        if (r == 1) cand = xs;
        else {
            if (__builtin_popcountll(C) < r) return;
            u64 E[MAXN + 2]; int top = 0; u64 rest = C;
            while (rest) {
                int ui = 63 - __builtin_clzll(rest); u64 ub = 1ULL << ui; rest ^= ub;
                u64 succ = C & ~win64(p->D, 2 * base + ui) & ~((ub << 1) - 1);
                int l = top;
                while (l >= 1 && !(succ & E[l])) l--;
                l++;
                if (l > r - 1) l = r - 1;
                if (l > top) { top = l; E[l] = 0; }
                E[l] |= ub;
            }
            if (top >= r - 1) {
                u64 good = E[r - 1];
                while (xs) {
                    int xi = __builtin_ctzll(xs); u64 xb = 1ULL << xi; xs ^= xb;
                    if (good & ~win64(p->B, 2 * base + xi) & ~((xb << 1) - 1)) cand |= xb;
                }
            }
        }
        St *q = &c->st[j + 1];
        while (cand) {
            int x = base + __builtin_ctzll(cand); cand &= cand - 1;
            if (c->task && j == 1) { c->task[c->ntask][0] = c->s[0]; c->task[c->ntask][1] = x; c->ntask++; continue; }
            make_child(p, q, j, x);
            c->s[j] = x;
            dfs(c, j + 1);
            if (g_found) return;
        }
        return;
    }
    u128 d0 = ((u128)p->D[1] << 64) | p->D[0], b0 = ((u128)p->B[1] << 64) | p->B[0];
    u128 C = ~d0 & range_mask(p->last + 1, N);
    u128 cand;
    if (r == 1) cand = C & ~b0;
    else {
        if (pop128(C) < r) return;                         /* shortcut: then no chain of length r-1 above any x */
        u128 E[MAXN + 2];                                  /* E[l] = { u in C : min(L(u), r-1) = l }, l = 1..top */
        int top = 0;
        u128 rest = C;
        while (rest) {                                     /* u descending */
            int u = hibit(rest); u128 ub = (u128)1 << u; rest ^= ub;
            u128 succ = C & ~window(p->D, u) & ~((ub << 1) - 1);
            int l = top;
            while (l >= 1 && !(succ & E[l])) l--;
            l++;                                           /* 1 + max L' over successors */
            if (l > r - 1) l = r - 1;                      /* only min(L, r-1) is needed */
            if (l > top) { top = l; E[l] = 0; }
            E[l] |= ub;
        }
        cand = 0;
        if (top >= r - 1) {
            u128 good = E[r - 1];                          /* v with L(v) >= r-1 */
            u128 xs = C & ~b0;
            while (xs) {
                int x = lobit(xs); u128 xb = (u128)1 << x; xs ^= xb;
                if (good & ~window(p->B, x) & ~((xb << 1) - 1)) cand |= xb;
            }
        }
    }
    St *q = &c->st[j + 1];
    while (cand) {
        int x = lobit(cand); cand &= cand - 1;
        if (c->task && j == 1) { c->task[c->ntask][0] = c->s[0]; c->task[c->ntask][1] = x; c->ntask++; continue; }
        make_child(p, q, j, x);
        c->s[j] = x;
        dfs(c, j + 1);
        if (g_found) return;
    }
}
static void init_root(St *q) { memset(q, 0, sizeof(St)); q->nw = 1; q->last = 0; q->tv[0] = 0; }
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: seg_chain n N [stop_at_first] [lo_task hi_task]\n"); return 2; }
    n = atoi(argv[1]); N = atoi(argv[2]); if (argc > 3) stop_first = atoi(argv[3]);
    long long maxtot = 0; for (int i = 0; i < n; i++) maxtot += N - i;
    if (n < 3 || n > MAXN || N < n || N > 126 || maxtot + 512 >= 64LL * W) { fprintf(stderr, "parameters out of range\n"); return 2; }
    /* depths 0 and 1 by the same dfs, collecting the depth-2 tasks instead of descending */
    Ctx *c0 = aligned_alloc(64, (sizeof(Ctx) + 63) / 64 * 64);
    c0->nodes = 0; c0->found = 0; c0->ntask = 0; c0->task = malloc(sizeof(int[2]) * (N + 1) * (N + 1));
    init_root(&c0->st[0]);
    dfs(c0, 0);
    u64 top_nodes = c0->nodes; int nt = c0->ntask; int (*task)[2] = c0->task;
    int tlo = 0, thi = nt - 1;
    if (argc > 5) { tlo = atoi(argv[4]); thi = atoi(argv[5]); if (thi > nt - 1) thi = nt - 1; }
    printf("seg_chain n=%d N=%d tasks=%d top_nodes=%llu threads=%d range=%d..%d\n", n, N, nt, (unsigned long long)top_nodes, omp_get_max_threads(), tlo, thi);
    fflush(stdout);
    u64 total = top_nodes; int anyfound = 0; int wit[MAXN + 1];
    #pragma omp parallel
    {
        Ctx *c = aligned_alloc(64, (sizeof(Ctx) + 63) / 64 * 64);
        c->task = NULL;
        #pragma omp for schedule(dynamic, 1)
        for (int t = tlo; t <= thi; t++) {
            if (g_found) continue;
            c->nodes = 0; c->found = 0;
            init_root(&c->st[0]);
            make_child(&c->st[0], &c->st[1], 0, task[t][0]); c->s[0] = task[t][0];
            make_child(&c->st[1], &c->st[2], 1, task[t][1]); c->s[1] = task[t][1];
            dfs(c, 2);
            #pragma omp critical
            {
                int complete = !(g_found && !c->found);
                printf("task %d %d %llu %s\n", task[t][0], task[t][1], (unsigned long long)c->nodes, c->found ? "FOUND" : (complete ? "none" : "interrupted"));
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
