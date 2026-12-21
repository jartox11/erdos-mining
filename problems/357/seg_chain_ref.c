/* Erdős #357 — engine B ("chain, reference"): the same search rule as seg_chain.c, written naively and
   independently: byte tables and explicit loops, no bitsets, everything recomputed from the definitions
   at each node.  Its node counts must equal those of seg_chain.c task by task.

   Rule (see seg_chain.c and WRITEUP.md).  Node = valid prefix s_1 < ... < s_j, r = n - j.
     used[v] = 1 iff v is a segment sum of the prefix (segment sums are P_b - P_a with prefix sums P).
     blocked(b) = 1 iff P_j - P_a + b is used for some a in 0..j        (b in B)
     C = free values v in (s_j, N], i.e. not used.
     L(u) for u in C = longest chain u = c_1 < c_2 < ... in C with c_i + c_{i+1} not used.
     children: r = 1: x in C not blocked;
               r >= 2: x in C not blocked such that some v in C, v > x, has (x + v) not blocked and L(v) >= r - 1.
   Usage: seg_chain_ref n N [stop_at_first=1] [lo_task hi_task]
   Build: gcc -O2 -fopenmp -o seg_chain_ref seg_chain_ref.c
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 64
#define MAXSUM 16384
static int n, N, stop_first = 1;
static volatile int g_found = 0;
typedef struct {
    unsigned char used[MAXSUM];
    int P[MAXN + 1], s[MAXN + 1];
    unsigned long long nodes; int found; int wit[MAXN + 1];
    int collect, ntask; int (*task)[2];
} Ctx;

static int blocked(const Ctx *c, int j, int b) {
    for (int a = 0; a <= j; a++) if (c->used[c->P[j] - c->P[a] + b]) return 1;
    return 0;
}
static void push(Ctx *c, int j, int x) {
    c->P[j + 1] = c->P[j] + x; c->s[j] = x;
    for (int a = 0; a <= j; a++) {
        int v = c->P[j + 1] - c->P[a];
        if (c->used[v]) { fprintf(stderr, "internal error: push of a blocked term\n"); exit(3); }
        c->used[v] = 1;
    }
}
static void pop(Ctx *c, int j) { for (int a = 0; a <= j; a++) c->used[c->P[j + 1] - c->P[a]] = 0; }

static void dfs(Ctx *c, int j) {
    c->nodes++;
    if (j == n) { c->found = 1; memcpy(c->wit, c->s, sizeof(int) * n); if (stop_first) g_found = 1; return; }
    int r = n - j, last = j ? c->s[j - 1] : 0;
    int Cv[128], m = 0, L[128], child[128], nc = 0;
    for (int v = last + 1; v <= N; v++) if (!c->used[v]) Cv[m++] = v;
    if (r == 1) {
        for (int i = 0; i < m; i++) if (!blocked(c, j, Cv[i])) child[nc++] = Cv[i];
    } else {
        for (int i = m - 1; i >= 0; i--) {
            int best = 0;
            for (int k = i + 1; k < m; k++) if (!c->used[Cv[i] + Cv[k]] && L[k] > best) best = L[k];
            L[i] = best + 1;
        }
        for (int i = 0; i < m; i++) {
            if (blocked(c, j, Cv[i])) continue;
            int ok = 0;
            for (int k = i + 1; k < m && !ok; k++) if (L[k] >= r - 1 && !blocked(c, j, Cv[i] + Cv[k])) ok = 1;
            if (ok) child[nc++] = Cv[i];
        }
    }
    for (int i = 0; i < nc; i++) {
        int x = child[i];
        if (c->collect && j == 1) { c->task[c->ntask][0] = c->s[0]; c->task[c->ntask][1] = x; c->ntask++; continue; }
        push(c, j, x);
        dfs(c, j + 1);
        pop(c, j);
        if (g_found) return;
    }
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: seg_chain_ref n N [stop_at_first] [lo_task hi_task]\n"); return 2; }
    n = atoi(argv[1]); N = atoi(argv[2]); if (argc > 3) stop_first = atoi(argv[3]);
    if (n < 3 || n > MAXN || N < n || N > 126 || (n + 2) * N >= MAXSUM) { fprintf(stderr, "parameters out of range\n"); return 2; }
    Ctx *c0 = calloc(1, sizeof(Ctx));
    c0->collect = 1; c0->task = malloc(sizeof(int[2]) * (N + 1) * (N + 1));
    dfs(c0, 0);
    unsigned long long top_nodes = c0->nodes; int nt = c0->ntask; int (*task)[2] = c0->task;
    int tlo = 0, thi = nt - 1;
    if (argc > 5) { tlo = atoi(argv[4]); thi = atoi(argv[5]); if (thi > nt - 1) thi = nt - 1; }
    printf("seg_chain_ref n=%d N=%d tasks=%d top_nodes=%llu threads=%d range=%d..%d\n", n, N, nt, top_nodes, omp_get_max_threads(), tlo, thi);
    fflush(stdout);
    unsigned long long total = top_nodes; int anyfound = 0; int wit[MAXN + 1];
    #pragma omp parallel
    {
        Ctx *c = calloc(1, sizeof(Ctx));
        #pragma omp for schedule(dynamic, 1)
        for (int t = tlo; t <= thi; t++) {
            if (g_found) continue;
            memset(c, 0, sizeof(Ctx));
            push(c, 0, task[t][0]); push(c, 1, task[t][1]);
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
