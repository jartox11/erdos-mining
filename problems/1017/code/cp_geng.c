/* Erdos #1017 -- clique partition number of every graph in a graph6 stream
 * (output of nauty geng), n <= 10.  Independent of dp_labelled.c:
 *   - works on isomorphism classes, weights each by n!/|Aut(G)|
 *     (|Aut| counted by plain backtracking, not by nauty);
 *   - exact memoised search anchored at the HIGHEST remaining edge, cliques
 *     enumerated as subsets of the common neighbourhood.
 * Output: for every e, F(n,e), number of classes, labelled histogram by cp,
 * one extremal graph6 with an optimal partition, and the number of extremal classes.
 * Build: gcc -O2 -o cp_geng cp_geng.c    Run: geng 8 | ./cp_geng [emin]
 * With emin, graphs with fewer than emin edges are counted but not solved.
 * With a second argument FILE, one line "graph6 cp partition" is written to FILE
 * for every solved graph (certificates for check_certs.py).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define MAXN 10
#define MAXE 45
static int n, N, eid[MAXN][MAXN], eu[MAXE], ev[MAXE];
static uint64_t cmask[1 << MAXN];      /* edge mask of the clique on a vertex set */
static uint16_t adj[MAXN];

/* ---- memo table (open addressing, generation stamps) ---- */
#ifndef HB
#define HB 22
#endif
static uint64_t hkey[1 << HB]; static uint8_t hval[1 << HB]; static uint32_t hgen[1 << HB];
static uint32_t gen = 0; static uint64_t hused = 0, maxused = 0;
static inline uint32_t hh(uint64_t k) { k ^= k >> 31; k *= 0x9E3779B97F4A7C15ull; k ^= k >> 29; return (uint32_t)(k >> (64 - HB)); }

static int cp(uint64_t E) {
    if (!E) return 0;
    uint32_t h = hh(E);
    while (hgen[h] == gen) { if (hkey[h] == E) return hval[h]; h = (h + 1) & ((1u << HB) - 1); }
    int a = 63 - __builtin_clzll(E);
    int u = eu[a], v = ev[a];
    /* common neighbours of u,v in the remaining graph */
    int cn[MAXN], k = 0;
    for (int w = 0; w < n; w++) if (w != u && w != v && (E >> eid[u][w] & 1) && (E >> eid[v][w] & 1)) cn[k++] = w;
    int best = 1 + cp(E ^ (1ull << a));
    for (int S = 1; S < (1 << k); S++) {
        int vs = (1 << u) | (1 << v);
        for (int t = 0; t < k; t++) if (S >> t & 1) vs |= 1 << cn[t];
        uint64_t q = cmask[vs];
        if ((E & q) == q) { int c = 1 + cp(E ^ q); if (c < best) best = c; }
    }
    h = hh(E);
    while (hgen[h] == gen) h = (h + 1) & ((1u << HB) - 1);
    hgen[h] = gen; hkey[h] = E; hval[h] = (uint8_t)best;
    if (++hused > (1u << HB) * 3 / 4) { fprintf(stderr, "memo table full\n"); exit(2); }
    return best;
}

/* recover one optimal partition (as vertex sets) */
static void recover(uint64_t E, int *out, int *cnt) {
    while (E) {
        int target = cp(E);
        int a = 63 - __builtin_clzll(E), u = eu[a], v = ev[a];
        int cn[MAXN], k = 0, done = 0;
        for (int w = 0; w < n; w++) if (w != u && w != v && (E >> eid[u][w] & 1) && (E >> eid[v][w] & 1)) cn[k++] = w;
        for (int S = 0; S < (1 << k) && !done; S++) {
            int vs = (1 << u) | (1 << v);
            for (int t = 0; t < k; t++) if (S >> t & 1) vs |= 1 << cn[t];
            uint64_t q = cmask[vs];
            if ((E & q) == q && 1 + cp(E ^ q) == target) { out[(*cnt)++] = vs; E ^= q; done = 1; }
        }
        if (!done) { fprintf(stderr, "recover failed\n"); exit(3); }
    }
}

/* ---- automorphism count by backtracking ---- */
static int img[MAXN]; static uint16_t usedm;
static uint64_t autc(int i) {
    if (i == n) return 1;
    uint64_t c = 0;
    for (int x = 0; x < n; x++) {
        if (usedm >> x & 1) continue;
        int ok = 1;
        for (int j = 0; j < i && ok; j++) if (((adj[i] >> j) & 1) != ((adj[x] >> img[j]) & 1)) ok = 0;
        if (!ok) continue;
        img[i] = x; usedm |= 1 << x; c += autc(i + 1); usedm &= ~(1 << x);
    }
    return c;
}

int main(int argc, char **argv) {
    int emin = argc > 1 ? atoi(argv[1]) : 0;
    FILE *cf = argc > 2 ? fopen(argv[2], "w") : NULL;
    char line[64]; uint64_t ngraphs = 0;
    static uint64_t lab[MAXE + 1][MAXE + 1], cls[MAXE + 1], labtot[MAXE + 1], next[MAXE + 1];
    static int F[MAXE + 1]; static char wit[MAXE + 1][32];
    uint64_t fact = 1; int init = 0;
    for (int e = 0; e <= MAXE; e++) F[e] = -1;
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>' ) continue;
        int nn = line[0] - 63;
        if (!init) {
            n = nn; if (n < 1 || n > MAXN) { fprintf(stderr, "bad n\n"); return 1; }
            N = 0; for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) { eu[N] = i; ev[N] = j; eid[i][j] = eid[j][i] = N; N++; }
            for (int S = 0; S < (1 << n); S++) { uint64_t q = 0; for (int i = 0; i < n; i++) if (S >> i & 1) for (int j = i + 1; j < n; j++) if (S >> j & 1) q |= 1ull << eid[i][j]; cmask[S] = q; }
            for (int i = 2; i <= n; i++) fact *= i;
            init = 1;
        }
        if (nn != n) { fprintf(stderr, "mixed orders\n"); return 1; }
        /* graph6: column-major upper triangle (0,1),(0,2),(1,2),(0,3),... */
        uint64_t E = 0; int bit = 0; memset(adj, 0, sizeof adj);
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++, bit++) {
            int ch = line[1 + bit / 6] - 63;
            if (ch < 0 || ch > 63) { fprintf(stderr, "bad graph6\n"); return 1; }
            if (ch >> (5 - bit % 6) & 1) { E |= 1ull << eid[i][j]; adj[i] |= 1 << j; adj[j] |= 1 << i; }
        }
        int e = __builtin_popcountll(E);
        usedm = 0; uint64_t aut = autc(0);
        if (fact % aut) { fprintf(stderr, "aut does not divide n!\n"); return 1; }
        ngraphs++; cls[e]++; labtot[e] += fact / aut;
        if (e < emin) continue;
        gen++; hused = 0;
        int c = cp(E);
        if (hused > maxused) maxused = hused;
        lab[e][c] += fact / aut;
        if (cf) {
            int out[MAXE], cnt = 0; recover(E, out, &cnt);
            char *p = line; while (*p && *p != '\n' && *p != '\r') fputc(*p++, cf);
            fprintf(cf, " %d ", c);
            for (int t = 0; t < cnt; t++) { if (t) fputc('|', cf); for (int i = 0; i < n; i++) if (out[t] >> i & 1) fputc('0' + i, cf); }
            fputc('\n', cf);
        }
        if (c > F[e]) { F[e] = c; next[e] = 0; char *p = line; int L = 0; while (*p && *p != '\n' && *p != '\r') wit[e][L++] = *p++; wit[e][L] = 0; }
        if (c == F[e]) next[e]++;
    }
    printf("n=%d classes=%llu emin=%d max_memo_states=%llu\n", n, (unsigned long long)ngraphs, emin, (unsigned long long)maxused);
    for (int e = 0; e <= N; e++) {
        printf("e=%d classes=%llu labelled=%llu", e, (unsigned long long)cls[e], (unsigned long long)labtot[e]);
        if (e >= emin && cls[e]) {
            printf(" F=%d extremal_classes=%llu hist:", F[e], (unsigned long long)next[e]);
            for (int c = 0; c <= N; c++) if (lab[e][c]) printf(" %d:%llu", c, (unsigned long long)lab[e][c]);
            printf(" witness=%s partition=", wit[e]);
            /* re-solve witness and print partition */
            uint64_t E = 0; int bit = 0;
            for (int j = 1; j < n; j++) for (int i = 0; i < j; i++, bit++) if ((wit[e][1 + bit / 6] - 63) >> (5 - bit % 6) & 1) E |= 1ull << eid[i][j];
            gen++; hused = 0;
            int out[MAXE], cnt = 0; recover(E, out, &cnt);
            for (int t = 0; t < cnt; t++) { printf("%s", t ? "|" : ""); for (int i = 0; i < n; i++) if (out[t] >> i & 1) printf("%d", i); }
        }
        printf("\n");
    }
    return 0;
}
