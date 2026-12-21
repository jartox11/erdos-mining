/* Erdős #357 — engine 2 ("backward"), written to share no code or data structure with seg_fwd.c.
   Same question: is there an increasing sequence s_1 < ... < s_n in {1..N} with all segment sums distinct?

   Differences from engine 1:
     - the sequence is built from its LARGEST term down (v_1 > v_2 > ... > v_n, v_i = s_{n+1-i});
     - no shifted bitsets: with Q_i = v_1 + ... + v_i (Q_0 = 0) the segment sums are the differences
       Q_b - Q_a (a < b); a byte table used[] records which sums occur, and a new term x is admissible
       iff none of Q_j + x - Q_a (a = 0..j) is already used (these j+1 values are pairwise distinct);
     - pruning: the r = n - j terms still to come are distinct values of [1, v_j - 1] that are not yet
       segment sums, so at least r such values are needed; and the next term is at least r.
   Tasks = admissible pairs (v_1, v_2); one output line per task; OpenMP over tasks.
   The verdict (none / found) must agree with engine 1; node counts are not comparable (different tree).

   Usage: seg_bwd n N [stop_at_first=1]
   Build: gcc -O3 -march=native -fopenmp -o seg_bwd seg_bwd.c
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 64
#define MAXSUM 8192
static int n, N, stop_first = 1;
static volatile int g_found = 0;
typedef struct {
    unsigned char used[MAXSUM];
    int v[MAXN + 1], Q[MAXN + 1];
    unsigned long long nodes; int found; int wit[MAXN + 1];
} Ctx;

static int try_add(Ctx *c, int j, int x) {          /* j terms present; try to add x as term j+1 */
    int base = c->Q[j] + x;
    for (int a = 0; a <= j; a++) if (c->used[base - c->Q[a]]) return 0;
    for (int a = 0; a <= j; a++) c->used[base - c->Q[a]] = 1;
    c->v[j + 1] = x; c->Q[j + 1] = base;
    return 1;
}
static void undo(Ctx *c, int j) {                   /* remove term j+1 */
    int base = c->Q[j + 1];
    for (int a = 0; a <= j; a++) c->used[base - c->Q[a]] = 0;
}
static int room(const Ctx *c, int below) {          /* #values in [1, below] that are not segment sums */
    int k = 0; for (int y = 1; y <= below; y++) k += !c->used[y]; return k;
}
static void dfs(Ctx *c, int j) {                    /* j terms present */
    c->nodes++;
    if (j == n) { c->found = 1; for (int i = 0; i < n; i++) c->wit[i] = c->v[n - i]; if (stop_first) g_found = 1; return; }
    int r = n - j;
    int below = (j == 0) ? N : c->v[j] - 1;
    if (below < r) return;
    if (room(c, below) < r) return;
    for (int x = below; x >= r; x--) {
        if (c->used[x]) continue;
        if (!try_add(c, j, x)) continue;
        dfs(c, j + 1);
        undo(c, j);
        if (g_found) return;
    }
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: seg_bwd n N [stop_at_first]\n"); return 2; }
    n = atoi(argv[1]); N = atoi(argv[2]); if (argc > 3) stop_first = atoi(argv[3]);
    if (n < 3 || n > MAXN || N < n || n * N >= MAXSUM) { fprintf(stderr, "parameters out of range\n"); return 2; }
    /* enumerate tasks with the same rules as dfs at depths 0 and 1 */
    int cap = (N + 1) * (N + 1), nt = 0; int (*task)[2] = malloc(sizeof(int[2]) * cap);
    unsigned long long top_nodes = 1;
    Ctx *c0 = calloc(1, sizeof(Ctx));
    if (N >= n && room(c0, N) >= n) {
        for (int x1 = N; x1 >= n; x1--) {
            if (!try_add(c0, 0, x1)) continue;
            top_nodes++;
            int r = n - 1, below = x1 - 1;
            if (below >= r && room(c0, below) >= r)
                for (int x2 = below; x2 >= r; x2--) {
                    if (c0->used[x2]) continue;
                    if (!try_add(c0, 1, x2)) continue;
                    undo(c0, 1);
                    task[nt][0] = x1; task[nt][1] = x2; nt++;
                }
            undo(c0, 0);
        }
    }
    printf("seg_bwd n=%d N=%d tasks=%d top_nodes=%llu threads=%d\n", n, N, nt, top_nodes, omp_get_max_threads());
    fflush(stdout);
    unsigned long long total = top_nodes; int anyfound = 0; int wit[MAXN + 1];
    #pragma omp parallel
    {
        Ctx *c = calloc(1, sizeof(Ctx));
        #pragma omp for schedule(dynamic, 1)
        for (int t = 0; t < nt; t++) {
            if (g_found) continue;
            memset(c, 0, sizeof(Ctx));
            if (!try_add(c, 0, task[t][0]) || !try_add(c, 1, task[t][1])) { fprintf(stderr, "internal error\n"); exit(3); }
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
    else printf("RESULT none m %d %d %llu\n", n, N, total);
    return 0;
}
