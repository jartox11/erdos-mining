// Erdős #1208 / OEIS A193838, A271490 — GPU (CUDA) exhaustive search for n points of the k x k grid
// of lattice points with all C(n,2) pairwise distances distinct.
//
//   nvcc -O3 -o gg_cuda gg_cuda.cu
//   ./gg_cuda k n [first_c=-1 (all)] [prefix=4] [log2 threads=17] [budget=4000]
//
// Same search tree as gg2.c and gg.mjs: points in increasing row-major index, first point (0,c),
// the 8 border segments of length c removed (see gg2.c for the symmetry argument), and a node of
// depth m+1 is opened only if at least n-m-1 candidates survive.  The CPU enumerates every node of
// depth `prefix` (a "task"); each GPU thread takes tasks from a shared counter and runs an iterative
// depth-first search with its own stack, in slices of `budget` candidate tests per kernel launch.
// The program reports the number of nodes per depth, which must equal the CPU programs' counts.
// Every solution found is re-verified on the CPU from its coordinates.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <chrono>

typedef unsigned long long u64;
#define MAXK 22
#define MAXN 18
#define STK 2048
#define MAXSOL 4096

struct TS {
  u64 U[MAXN + 1][3];
  uint16_t stk[STK];
  uint16_t off[MAXN + 1], len[MAXN + 1], it[MAXN + 1];
  uint16_t pts[MAXN];
  int m; int active;
};
struct Par { int k, n, K, P; long long ntasks; int budget; };

__device__ __forceinline__ int tstb(const u64 *U, int b) { return (int)((U[b >> 6] >> (b & 63)) & 1ULL); }

__global__ void kern(Par par, const uint8_t *vid, const uint16_t *tasks, TS *st, u64 *dn,
                     unsigned long long *next, unsigned long long *done, int *err,
                     uint16_t *sols, int *nsol) {
  int tid = blockIdx.x * blockDim.x + threadIdx.x;
  TS &s = st[tid];
  u64 *mydn = dn + (size_t)tid * (MAXN + 1);
  const int k = par.k, n = par.n, K = par.K, P = par.P;
  long long steps = 0;
  while (steps < par.budget) {
    if (!s.active) {
      unsigned long long t = atomicAdd(next, 1ULL);
      if (t >= (unsigned long long)par.ntasks) return;
      const uint16_t *tp = tasks + t * P;
      u64 U0 = 0, U1 = 0, U2 = 0;
      for (int a = 0; a < P; a++) {
        s.pts[a] = tp[a];
        for (int b = 0; b < a; b++) {
          int v = vid[(int)tp[a] * K + tp[b]];
          if (v < 64) U0 |= 1ULL << v; else if (v < 128) U1 |= 1ULL << (v - 64); else U2 |= 1ULL << (v - 128);
        }
      }
      s.U[P][0] = U0; s.U[P][1] = U1; s.U[P][2] = U2;
      int c0 = tp[0], l = 0;
      for (int x = tp[P - 1] + 1; x < K; x++) {
        int r = x / k, cc = x % k;
        if ((r == 0 || r == k - 1) && (cc < c0 || cc > k - 1 - c0)) continue;
        if ((cc == 0 || cc == k - 1) && (r < c0 || r > k - 1 - c0)) continue;
        int vv[8]; int ok = 1;
        for (int q = 0; q < P && ok; q++) {
          int v = vid[x * K + tp[q]]; vv[q] = v;
          if (tstb(s.U[P], v)) ok = 0;
          for (int q2 = 0; q2 < q && ok; q2++) if (vv[q2] == v) ok = 0;
        }
        if (ok) s.stk[l++] = (uint16_t)x;
      }
      s.off[P] = 0; s.len[P] = (uint16_t)l; s.it[P] = 0; s.m = P; s.active = 1;
      mydn[P]++;
      steps += 64;
    }
    int m = s.m, need = n - m;
    int L = s.len[m], i = s.it[m];
    if (i + need > L) {
      if (m == P) { s.active = 0; atomicAdd(done, 1ULL); }
      else s.m = m - 1;
      steps++;
      continue;
    }
    s.it[m] = (uint16_t)(i + 1);
    const uint16_t *C = s.stk + s.off[m];
    int p = C[i];
    const uint8_t *vp = vid + p * K;
    u64 U[3] = { s.U[m][0], s.U[m][1], s.U[m][2] };
    for (int q = 0; q < m; q++) { int v = vp[s.pts[q]]; U[v >> 6] |= 1ULL << (v & 63); }
    int base = s.off[m] + L, l = 0;
    if (base + (L - i - 1) > STK) { *err = 1; return; }
    uint16_t *N = s.stk + base;
    for (int t = i + 1; t < L; t++) {
      int c = C[t]; int v = vp[c];
      if (tstb(U, v)) continue;
      const uint8_t *vc = vid + c * K;
      int ok = 1;
      for (int q = 0; q < m; q++) { int x = vc[s.pts[q]]; if (tstb(U, x) || x == v) { ok = 0; break; } }
      if (ok) N[l++] = (uint16_t)c;
    }
    steps += (L - i);
    if (l >= need - 1) {
      mydn[m + 1]++;
      s.pts[m] = (uint16_t)p;
      if (m + 1 == n) {
        int id = atomicAdd(nsol, 1);
        if (id < MAXSOL) for (int a = 0; a < n; a++) sols[id * MAXN + a] = s.pts[a];
      } else {
        s.off[m + 1] = (uint16_t)base; s.len[m + 1] = (uint16_t)l; s.it[m + 1] = 0;
        s.U[m + 1][0] = U[0]; s.U[m + 1][1] = U[1]; s.U[m + 1][2] = U[2];
        s.m = m + 1;
      }
    }
  }
}

// ---------------------------------------------------------------- host side
static int k, n, K, P = 4;
static uint8_t *vid;
static std::vector<uint16_t> tasks;
static u64 cpu_dn[MAXN + 1];

struct HS { int pts[MAXN]; std::vector<int> cand[MAXN + 1]; std::vector<int> useddist; };
static std::vector<uint8_t> usedv;
static void hgen(HS &h, int m) {
  cpu_dn[m]++;
  if (m == P) { for (int a = 0; a < P; a++) tasks.push_back((uint16_t)h.pts[a]); return; }
  const std::vector<int> &C = h.cand[m]; int L = (int)C.size(), need = n - m;
  for (int i = 0; i + need <= L; i++) {
    int p = C[i];
    for (int q = 0; q < m; q++) usedv[vid[p * K + h.pts[q]]] = 1;
    h.pts[m] = p;
    std::vector<int> &N = h.cand[m + 1]; N.clear();
    for (int t = i + 1; t < L; t++) {
      int c = C[t], v = vid[p * K + c]; if (usedv[v]) continue;
      int ok = 1;
      for (int q = 0; q < m; q++) { int x = vid[c * K + h.pts[q]]; if (usedv[x] || x == v) { ok = 0; break; } }
      if (ok) N.push_back(c);
    }
    if ((int)N.size() >= need - 1) hgen(h, m + 1);
    for (int q = 0; q < m; q++) usedv[vid[p * K + h.pts[q]]] = 0;
  }
}
static int verify(const uint16_t *pts) {
  std::vector<int> seen(2 * k * k + 1, 0);
  for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) {
    int dr = pts[i] / k - pts[j] / k, dc = pts[i] % k - pts[j] % k, d = dr * dr + dc * dc;
    if (pts[i] >= K || d == 0 || seen[d]) return 0; seen[d] = 1;
  }
  return 1;
}
#define CK(x) do { cudaError_t e_ = (x); if (e_ != cudaSuccess) { fprintf(stderr, "CUDA error %s at line %d\n", cudaGetErrorString(e_), __LINE__); exit(3); } } while (0)

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: gg_cuda k n [first_c] [prefix] [log2threads] [budget]\n"); return 1; }
  k = atoi(argv[1]); n = atoi(argv[2]);
  int onlyc = argc > 3 ? atoi(argv[3]) : -1; if (argc > 4) P = atoi(argv[4]);
  int lg = argc > 5 ? atoi(argv[5]) : 17; int budget = argc > 6 ? atoi(argv[6]) : 4000;
  if (k > MAXK || k < 2 || n > MAXN || n <= P || P < 2 || P > 8) { fprintf(stderr, "bad params\n"); return 1; }
  K = k * k;
  std::vector<int> idof(2 * k * k + 1, -1); int NV = 0;
  for (int a = 0; a < k; a++) for (int b = a; b < k; b++) { int d = a * a + b * b; if (d && idof[d] < 0) idof[d] = NV++; }
  if (NV > 192) { fprintf(stderr, "too many distance values\n"); return 1; }
  vid = (uint8_t *)malloc((size_t)K * K);
  for (int a = 0; a < K; a++) for (int b = 0; b < K; b++) { int dr = a / k - b / k, dc = a % k - b % k, d = dr * dr + dc * dc; vid[a * K + b] = d ? idof[d] : 0; }
  usedv.assign(NV, 0);
  auto t0 = std::chrono::steady_clock::now();
  HS h;
  for (int c = 0; c <= (k - 1) / 2; c++) {
    if (onlyc >= 0 && c != onlyc) continue;
    h.pts[0] = c; h.cand[1].clear();
    for (int x = c + 1; x < K; x++) { int r = x / k, cc = x % k;
      if ((r == 0 || r == k - 1) && (cc < c || cc > k - 1 - c)) continue;
      if ((cc == 0 || cc == k - 1) && (r < c || r > k - 1 - c)) continue;
      h.cand[1].push_back(x); }
    hgen(h, 1);
  }
  long long ntasks = (long long)tasks.size() / P;
  fprintf(stderr, "k=%d n=%d values=%d prefix=%d tasks=%lld\n", k, n, NV, P, ntasks);

  int T = 1 << lg;
  uint8_t *dvid; uint16_t *dtasks, *dsols; TS *dst; u64 *ddn; unsigned long long *dnext, *ddone; int *derr, *dnsol;
  CK(cudaMalloc(&dvid, (size_t)K * K)); CK(cudaMemcpy(dvid, vid, (size_t)K * K, cudaMemcpyHostToDevice));
  CK(cudaMalloc(&dtasks, tasks.size() * 2 + 2)); CK(cudaMemcpy(dtasks, tasks.data(), tasks.size() * 2, cudaMemcpyHostToDevice));
  CK(cudaMalloc(&dst, (size_t)T * sizeof(TS))); CK(cudaMemset(dst, 0, (size_t)T * sizeof(TS)));
  CK(cudaMalloc(&ddn, (size_t)T * (MAXN + 1) * 8)); CK(cudaMemset(ddn, 0, (size_t)T * (MAXN + 1) * 8));
  CK(cudaMalloc(&dnext, 8)); CK(cudaMemset(dnext, 0, 8)); CK(cudaMalloc(&ddone, 8)); CK(cudaMemset(ddone, 0, 8));
  CK(cudaMalloc(&derr, 4)); CK(cudaMemset(derr, 0, 4)); CK(cudaMalloc(&dnsol, 4)); CK(cudaMemset(dnsol, 0, 4));
  CK(cudaMalloc(&dsols, (size_t)MAXSOL * MAXN * 2)); CK(cudaMemset(dsols, 0, (size_t)MAXSOL * MAXN * 2));
  Par par; par.k = k; par.n = n; par.K = K; par.P = P; par.ntasks = ntasks; par.budget = budget;
  unsigned long long done = 0; int err = 0; long launches = 0;
  auto tl = std::chrono::steady_clock::now();
  while (done < (unsigned long long)ntasks) {
    kern<<<T / 256, 256>>>(par, dvid, dtasks, dst, ddn, dnext, ddone, derr, dsols, dnsol);
    CK(cudaDeviceSynchronize());
    CK(cudaMemcpy(&done, ddone, 8, cudaMemcpyDeviceToHost)); CK(cudaMemcpy(&err, derr, 4, cudaMemcpyDeviceToHost));
    if (err) { fprintf(stderr, "ERROR: per-thread stack overflow (STK too small); result invalid\n"); return 4; }
    launches++;
    auto now = std::chrono::steady_clock::now();
    if (std::chrono::duration<double>(now - tl).count() > 60) {
      tl = now; int ns; CK(cudaMemcpy(&ns, dnsol, 4, cudaMemcpyDeviceToHost));
      fprintf(stderr, "t=%.0fs launches=%ld tasks done %llu/%lld solutions so far %d\n",
              std::chrono::duration<double>(now - t0).count(), launches, done, ntasks, ns);
    }
  }
  std::vector<u64> dn((size_t)T * (MAXN + 1));
  CK(cudaMemcpy(dn.data(), ddn, dn.size() * 8, cudaMemcpyDeviceToHost));
  u64 tot[MAXN + 1]; memset(tot, 0, sizeof tot);
  for (int t = 0; t < T; t++) for (int m = 0; m <= MAXN; m++) tot[m] += dn[(size_t)t * (MAXN + 1) + m];
  int nsol; CK(cudaMemcpy(&nsol, dnsol, 4, cudaMemcpyDeviceToHost));
  std::vector<uint16_t> sols((size_t)MAXSOL * MAXN); CK(cudaMemcpy(sols.data(), dsols, sols.size() * 2, cudaMemcpyDeviceToHost));
  int bad = 0;
  for (int s = 0; s < nsol && s < MAXSOL; s++) {
    int ok = verify(&sols[(size_t)s * MAXN]); if (!ok) bad++;
    printf("SOL k=%d n=%d verified=%d:", k, n, ok); for (int a = 0; a < n; a++) printf(" (%d,%d)", sols[(size_t)s * MAXN + a] / k, sols[(size_t)s * MAXN + a] % k); printf("\n");
  }
  u64 nodes = 0; for (int m = P; m <= n; m++) nodes += tot[m];
  double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  printf("RESULT k=%d n=%d first_c=%d prefix=%d tasks=%lld done=%llu nodes=%llu solutions=%d unverified=%d seconds=%.1f launches=%ld threads=%d\n",
         k, n, onlyc, P, ntasks, done, nodes, nsol, bad, sec, launches, T);
  printf("nodes_by_depth:"); for (int m = P; m <= n; m++) printf(" %llu", tot[m]); printf("\n");
  printf("cpu_prefix_nodes_by_depth:"); for (int m = 1; m <= P; m++) printf(" %llu", cpu_dn[m]); printf("\n");
  if (tot[P] != (u64)ntasks) { printf("MISMATCH: depth-%d nodes %llu != tasks %lld\n", P, tot[P], ntasks); return 5; }
  return 0;
}
