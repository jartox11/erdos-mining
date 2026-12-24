/* Second, independently structured check (no node/kernel formulas): work on the T unit cells.
   For each component build g[x] = expected mass of unit cell x and compute the mean pair count at every integer lag directly,
   removing the pairs inside one cell that involve the random atom of that cell.  At an integer lag s the density is
   sum_x g[x] g[x+s]; between s and s+1 it is affine; the end atoms add a constant on (s,s+1).
   usage: check2 cert.txt     (plain-text form written by json2txt.py)     gcc -O3 -march=native -fopenmp check2.c -lm */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int c, char **v) {
  FILE *f = fopen(v[1], "r"); int V, K; double unit;
  if (!f || fscanf(f, "%d %d %lf", &V, &K, &unit) != 3) return 1;
  int *e = malloc(4 * (V + 1)); for (int i = 0; i <= V; i++) if (fscanf(f, "%d", e + i) != 1) return 1;
  int T = e[V]; double *F = calloc(T + 1, 8), *B = calloc(T, 8), cost = 0;
  double *d = malloc(8 * V), *m = malloc(8 * V), *g = malloc(8 * T), *gd = malloc(8 * T);
  for (int k = 0; k < K; k++) {
    double p0, p1, s = 0;
    for (int i = 0; i < V; i++) { if (fscanf(f, "%lf", d + i) != 1) return 1; d[i] /= unit; s += d[i]; }
    for (int i = 0; i < V; i++) { if (fscanf(f, "%lf", m + i) != 1) return 1; m[i] /= unit; s += m[i]; }
    if (fscanf(f, "%lf %lf", &p0, &p1) != 2) return 1; p0 /= unit; p1 /= unit; s += p0 + p1; cost += s * s;
    for (int i = 0; i < V; i++) for (int x = e[i]; x < e[i + 1]; x++) { double w = e[i + 1] - e[i]; g[x] = (d[i] + m[i]) / w; gd[x] = d[i] / w; }
    #pragma omp parallel for schedule(dynamic, 64)
    for (int s2 = 0; s2 < T; s2++) { double a = 0; for (int x = 0; x + s2 < T; x++) a += g[x] * g[x + s2]; F[s2] += a; }
    for (int i = 0; i < V; i++) for (int s2 = 0; s2 < e[i + 1] - e[i]; s2++)      /* same cell: keep diffuse-diffuse only */
      for (int x = e[i]; x + s2 < e[i + 1]; x++) F[s2] -= g[x] * g[x + s2] - gd[x] * gd[x + s2];
    for (int s2 = 0; s2 < T; s2++) B[s2] += p0 * g[s2] + p1 * g[T - 1 - s2];
  }
  double low = 1e300; int at = 0; for (int s = 0; s < T; s++) { double u = fmin(F[s], F[s + 1]) + B[s]; if (u < low) low = u, at = s; }
  printf("T %d components %d cost %.12f min density*T %.12f at lag cell %d\nU = %.12f\n", T, K, cost, low * T, at, cost / (T * low));
}
