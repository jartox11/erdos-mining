/* Erdős #357 — engine 3 ("table"): same search tree as seg_fwd.c, different data structure.
   Increasing sequences s_1 < ... < s_n in {1..N} with all segment sums distinct, built left to right.
   No bitsets: with prefix sums P_i = s_1 + ... + s_i (P_0 = 0) the segment sums are P_b - P_a (a < b).
   used[v] = 1 iff v is a segment sum of the current prefix.  A next term x is admissible iff none of
   P_j + x - P_a (a = 0..j) is used (those j+1 numbers are pairwise distinct since the P_a are).
   Pruning rules are those of seg_fwd.c (room in (s_j, N], cap N - (n-j-1)), so the tree is the same and
   the node counts must agree task by task; the two programs share no code.

   Usage: seg_tab n N [stop_at_first=1] [lo_task hi_task]     (task indices, for partial runs)
   Build: gcc -O3 -march=native -fopenmp -o seg_tab seg_tab.c
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 64
#define MAXSUM 8192
static int n, N, stop_first = 1;
static volatile int g_found = 0;
typedef struct { unsigned char used[MAXSUM]; int P[MAXN + 1]; int s[MAXN + 1]; unsigned long long nodes; int found; int wit[MAXN + 1]; } Ctx;

static int push(Ctx *c, int j, int x) {
    int np = c->P[j] + x, bad = 0;
    for (int a = 0; a <= j; a++) bad |= c->used[np - c->P[a]];
    if (bad) return 0;
    for (int a = 0; a <= j; a++) c->used[np - c->P[a]] = 1;
    c->P[j + 1] = np; c->s[j] = x; return 1;
}
static void pop(Ctx *c, int j) { int np = c->P[j + 1]; for (int a = 0; a <= j; a++) c->used[np - c->P[a]] = 0; }
static int freecount(const Ctx *c, int lo, int hi) { int k = 0; for (int y = lo; y <= hi; y++) k += 1 - c->used[y]; return k; }

static void dfs(Ctx *c, int j) {
    c->nodes++;
    if (j == n) { c->found = 1; memcpy(c->wit, c->s, sizeof(int) * n); if (stop_first) g_found = 1; return; }
    int lo = j ? c->s[j - 1] + 1 : 1, hi = N - (n - j - 1);
    if (freecount(c, lo, N) < n - j) return;
    for (int x = lo; x <= hi; x++) {
        if (c->used[x]) continue;
        if (!push(c, j, x)) continue;
        dfs(c, j + 1);
        pop(c, j);
        if (g_found) return;
    }
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: seg_tab n N [stop_at_first] [lo_task hi_task]\n"); return 2; }
    n = atoi(argv[1]); N = atoi(argv[2]); if (argc > 3) stop_first = atoi(argv[3]);
    if (n < 3 || n > MAXN || N < n || n * N >= MAXSUM) { fprintf(stderr, "parameters out of range\n"); return 2; }
    int cap = (N + 1) * (N + 1), nt = 0; int (*task)[2] = malloc(sizeof(int[2]) * cap);
    unsigned long long top_nodes = 1;
    Ctx *c0 = calloc(1, sizeof(Ctx));
    if (freecount(c0, 1, N) >= n)
        for (int x1 = 1; x1 <= N - (n - 1); x1++) {
            if (!push(c0, 0, x1)) continue;
            top_nodes++;
            if (freecount(c0, x1 + 1, N) >= n - 1)
                for (int x2 = x1 + 1; x2 <= N - (n - 2); x2++) {
                    if (c0->used[x2]) continue;
                    if (!push(c0, 1, x2)) continue;
                    pop(c0, 1);
                    task[nt][0] = x1; task[nt][1] = x2; nt++;
                }
            pop(c0, 0);
        }
    int tlo = 0, thi = nt - 1;
    if (argc > 5) { tlo = atoi(argv[4]); thi = atoi(argv[5]); if (thi > nt - 1) thi = nt - 1; }
    printf("seg_tab n=%d N=%d tasks=%d top_nodes=%llu threads=%d range=%d..%d\n", n, N, nt, top_nodes, omp_get_max_threads(), tlo, thi);
    fflush(stdout);
    unsigned long long total = top_nodes; int anyfound = 0; int wit[MAXN + 1];
    #pragma omp parallel
    {
        Ctx *c = calloc(1, sizeof(Ctx));
        #pragma omp for schedule(dynamic, 1)
        for (int t = tlo; t <= thi; t++) {
            if (g_found) continue;
            memset(c, 0, sizeof(Ctx));
            if (!push(c, 0, task[t][0]) || !push(c, 1, task[t][1])) { fprintf(stderr, "internal error\n"); exit(3); }
            dfs(c, 2);
            #pragma omp critical
            {
                int complete = !(g_found && !c->found);
                printf("task %d %d %llu %s\n", task[t][0], task[t][1], c->nodes, c->found ? "FOUND" : (complete ? "none" : "interrupted"));
                if (c->found && !anyfound) { anyfound = 1; memcpy(wit, c->wit, sizeof(int) * n); }
                total += c->nodes; fflush(stdout);
            }
        }
        free(c);
    }
    if (anyfound) { printf("RESULT found m %d %d nodes>=%llu :", n, N, total); for (int i = 0; i < n; i++) printf(" %d", wit[i]); printf("\n"); }
    else printf("RESULT none m %d %d %llu%s\n", n, N, total, (tlo == 0 && thi == nt - 1) ? "" : " (PARTIAL RANGE)");
    return 0;
}
