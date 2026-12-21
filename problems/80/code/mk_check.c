/* Erdos #80 -- second, independent evaluation of a graph6 stream (no shared code with mk_geng.c
 * beyond reading a line): adjacency MATRIX, triangles counted by plain triple loops.
 * For every graph: t[u][v] = number of w adjacent to both u and v (for edges uv); admissible iff
 * every edge has t >= 1; booksize b = max t.  Prints per exact b: admissible classes, max edges,
 * classes attaining it.
 * Build: gcc -O2 -o mk_check mk_check.c      Run: geng -q 10 | ./mk_check
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 12
int main(void) {
    char line[64]; int n = 0; unsigned long long graphs = 0;
    static unsigned char a[MAXN][MAXN];
    unsigned long long cls[MAXN] = {0}, ext[MAXN] = {0}; int best[MAXN];
    for (int b = 0; b < MAXN; b++) best[b] = -1;
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        int nn = line[0] - 63; if (!n) n = nn;
        if (nn != n || n < 2 || n > MAXN) { fprintf(stderr, "bad order\n"); return 1; }
        memset(a, 0, sizeof a);
        int pos = 0, e = 0;
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
            int six = line[1 + pos / 6] - 63, bitv = (six >> (5 - pos % 6)) & 1; pos++;
            if (bitv) { a[i][j] = a[j][i] = 1; e++; }
        }
        graphs++;
        int b = 0, ok = 1;
        for (int u = 0; u < n && ok; u++) for (int v = u + 1; v < n && ok; v++) if (a[u][v]) {
            int t = 0;
            for (int w = 0; w < n; w++) if (a[u][w] && a[v][w]) t++;
            if (t == 0) ok = 0; else if (t > b) b = t;
        }
        if (!ok) continue;
        cls[b]++;
        if (e > best[b]) { best[b] = e; ext[b] = 0; }
        if (e == best[b]) ext[b]++;
    }
    printf("n=%d graphs=%llu\n", n, graphs);
    for (int b = 0; b <= n - 2; b++) printf("b=%d admissible_classes=%llu maxedges=%d classes=%llu\n", b, cls[b], best[b], ext[b]);
    return 0;
}
