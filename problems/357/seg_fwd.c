/* Erdős #357 — engine 1 ("forward").
   Increasing sequences 1 <= s_1 < ... < s_n <= N all of whose segment sums s_i + ... + s_j (i <= j) are
   distinct.  A364132(n) = least N for which one exists;  f(N) = max{ n : A364132(n) <= N }.

   Depth-first search, left to right.  State after j terms:
     T = { s_i + ... + s_j : 1 <= i <= j } U {0}   (sums of the segments ending at the last term)
     D = all segment sums so far.
   x > s_j is admissible iff (T + x) is disjoint from D; then T' = (T + x) U {0}, D' = D U (T + x).
   (T + x has no internal repetition because T has none; so "all segment sums distinct" is exactly this.)
   Pruning (sound):
     room: each of the n - j terms still to come is itself a segment sum, hence a distinct value of
           (s_j, N] outside D; the node is abandoned if fewer than n - j such values exist;
     cap:  the next term is at most N - (n - j - 1), because n - j - 1 larger terms must follow.
   The search tree (and hence the node count) is the same as that of the reference engine segsum.c of
   techno-optimist/erdos-frontier-atlas, which allows a node-for-node comparison on published searches.

   The tree is cut at depth 2: every admissible pair (s_1, s_2) is one task; tasks run in parallel
   (OpenMP) and each prints one line "task s1 s2 nodes found".  Coverage is exact: the task list is
   produced by the same code path as the search and is printed in full.

   Usage: seg_fwd n N [stop_at_first=1]
   Build: gcc -O3 -march=native -fopenmp -o seg_fwd seg_fwd.c
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#ifndef W
#define W 48                       /* 3072 bits; requires max total sum + 128 < 64*W */
#endif
#define MAXN 64
typedef uint64_t u64;
typedef struct { u64 T[W + 2]; u64 D[W]; } St;   /* T[0]=T[1]=0 padding; T word w lives at T[w+2] */
static int n, N, stop_first = 1;
static volatile int g_found = 0;

typedef struct { St st[MAXN + 1]; int s[MAXN + 1]; u64 nodes; int found; int wit[MAXN + 1]; } Ctx;

static inline int child(const St *p, St *c, int x) {       /* returns 1 if x clashes */
    int ws = x >> 6, sh = x & 63;
    u64 clash = 0;
    const u64 *T = p->T + 2;
    for (int w = 0; w < W; w++) {
        u64 v = (T[w - ws] << sh) | ((T[w - ws - 1] >> 1) >> (63 - sh));
        clash |= v & p->D[w];
        c->T[w + 2] = v;
        c->D[w] = p->D[w] | v;
    }
    c->T[0] = c->T[1] = 0;
    c->T[2] |= 1;
    return clash != 0;
}
static inline int avail_count(const u64 *D, int lo, int hi) {      /* #x in [lo,hi] with x not in D */
    int c = 0;
    for (int w = lo >> 6; w <= hi >> 6; w++) {
        u64 m = ~D[w];
        if (w == lo >> 6) m &= ~0ULL << (lo & 63);
        if (w == hi >> 6) m &= ((hi & 63) == 63) ? ~0ULL : ((1ULL << ((hi & 63) + 1)) - 1);
        c += __builtin_popcountll(m);
    }
    return c;
}
static void dfs(Ctx *c, int j, int last) {
    c->nodes++;
    if (j == n) { c->found = 1; memcpy(c->wit, c->s, sizeof(int) * n); if (stop_first) g_found = 1; return; }
    const St *p = &c->st[j];
    int lo = last + 1, hi = N - (n - j - 1);
    if (lo > N) return;
    if (avail_count(p->D, lo, N) < n - j) return;
    for (int x = lo; x <= hi; x++) {
        if ((p->D[x >> 6] >> (x & 63)) & 1) continue;
        if (child(p, &c->st[j + 1], x)) continue;
        c->s[j] = x;
        dfs(c, j + 1, x);
        if (g_found) return;
    }
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: seg_fwd n N [stop_at_first]\n"); return 2; }
    n = atoi(argv[1]); N = atoi(argv[2]); if (argc > 3) stop_first = atoi(argv[3]);
    long long maxtot = 0; for (int i = 0; i < n; i++) maxtot += N - i;
    if (n < 3 || n > MAXN || N < n || N > 127 || maxtot + 128 >= 64LL * W) { fprintf(stderr, "parameters out of range\n"); return 2; }
    /* depths 0 and 1, same logic as dfs, collecting depth-2 tasks */
    static St root; memset(&root, 0, sizeof root); root.T[2] = 1;
    u64 top_nodes = 1;                      /* the root */
    int cap = (N + 1) * (N + 1); int (*task)[2] = malloc(sizeof(int[2]) * cap); int nt = 0;
    St *tst = malloc(sizeof(St) * cap);
    if (avail_count(root.D, 1, N) >= n) {
        for (int x1 = 1; x1 <= N - (n - 1); x1++) {
            St s1; if (child(&root, &s1, x1)) continue;
            top_nodes++;                    /* depth-1 node */
            if (x1 + 1 > N) continue;
            if (avail_count(s1.D, x1 + 1, N) < n - 1) continue;
            for (int x2 = x1 + 1; x2 <= N - (n - 2); x2++) {
                if ((s1.D[x2 >> 6] >> (x2 & 63)) & 1) continue;
                St s2; if (child(&s1, &s2, x2)) continue;
                task[nt][0] = x1; task[nt][1] = x2; tst[nt] = s2; nt++;
            }
        }
    }
    printf("seg_fwd n=%d N=%d W=%d tasks=%d top_nodes=%llu threads=%d\n", n, N, W, nt, (unsigned long long)top_nodes, omp_get_max_threads());
    fflush(stdout);
    u64 total = top_nodes; int anyfound = 0; int wit[MAXN + 1];
    #pragma omp parallel
    {
        Ctx *c = aligned_alloc(64, (sizeof(Ctx) + 63) / 64 * 64);
        #pragma omp for schedule(dynamic, 1)
        for (int t = 0; t < nt; t++) {
            if (g_found) continue;
            c->nodes = 0; c->found = 0;
            c->st[2] = tst[t]; c->s[0] = task[t][0]; c->s[1] = task[t][1];
            dfs(c, 2, task[t][1]);
            #pragma omp critical
            {
                int complete = !(g_found && !c->found);   /* interrupted tasks are flagged */
                printf("task %d %d %llu %s\n", task[t][0], task[t][1], (unsigned long long)c->nodes,
                       c->found ? "FOUND" : (complete ? "none" : "interrupted"));
                if (c->found && !anyfound) { anyfound = 1; memcpy(wit, c->wit, sizeof(int) * n); }
                total += c->nodes;
                fflush(stdout);
            }
        }
        free(c);
    }
    if (anyfound) { printf("RESULT found m %d %d nodes>=%llu :", n, N, (unsigned long long)total); for (int i = 0; i < n; i++) printf(" %d", wit[i]); printf("\n"); }
    else printf("RESULT none m %d %d %llu\n", n, N, (unsigned long long)total);
    return 0;
}
