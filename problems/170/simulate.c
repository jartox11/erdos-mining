/* Sanity test of the transfer (Section 4) with genuine random integer sets A in {0..N}; not part of the proof.
   Components are chosen uniformly, masses scaled by sqrt(K N).  Prints E|A|^2/N and the mean of r_A(d) over blocks of lags.
   usage: simulate cert.txt N samples */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static unsigned long long z = 88172645463325252ULL; static double U(void) { z ^= z << 13; z ^= z >> 7; z ^= z << 17; return (z >> 11) * 0x1p-53; }
int main(int c, char **v) {
  FILE *f = fopen(v[1], "r"); int V, K; double unit; if (!f || fscanf(f, "%d %d %lf", &V, &K, &unit) != 3) return 1;
  int *e = malloc(4 * (V + 1)); for (int i = 0; i <= V; i++) if (fscanf(f, "%d", e + i) != 1) return 1;
  int n = 2 * V + 2; double *M = malloc(8 * n * K); for (int i = 0; i < n * K; i++) if (fscanf(f, "%lf", M + i) != 1) return 1;
  long N = atol(v[2]), S = atol(v[3]); double T = e[V], sq = sqrt((double)K * N) / unit, sum2 = 0; char *in = malloc(N + 1); int *A = malloc(4 * (N + 1));
  double *R = calloc(N + 1, 8);
  for (long t = 0; t < S; t++) {
    double *x = M + (size_t)n * (t % K); memset(in, 0, N + 1);        /* stratified over components */
    for (int i = 0; i < V; i++) { double a = e[i] / T * N, b = e[i + 1] / T * N, w = b - a, p = x[i] * sq / w;
      if (p > 0) for (double y = a - log(U()) / p; y < b; y -= log(U()) / p) in[(long)y] = 1;
      long L = lround(x[V + i] * sq); if (L > 0) { double y = a + U() * fmax(w - L, 0); for (long q = 0; q < L && (long)y + q <= N; q++) in[(long)y + q] = 1; } }
    long L = lround(x[2 * V] * sq); for (long q = 0; q < L; q++) in[q] = 1; L = lround(x[2 * V + 1] * sq); for (long q = 0; q < L; q++) in[N - q] = 1;
    int k = 0; for (long y = 0; y <= N; y++) if (in[y]) A[k++] = y; sum2 += (double)k * k;
    for (int i = 0; i < k; i++) for (int j = 0; j < i; j++) R[A[i] - A[j]]++;
  }
  printf("N %ld samples %ld  E|A|^2/N = %.5f\nmean of r_A(d) in 20 equal blocks of lags:\n", N, S, sum2 / S / N);
  for (int b = 0; b < 20; b++) { double s = 0; long lo = b * N / 20 + 1, hi = (b + 1) * N / 20; for (long d = lo; d <= hi; d++) s += R[d]; printf("%.4f%c", s / S / (hi - lo + 1), b % 10 == 9 ? '\n' : ' '); }
}
