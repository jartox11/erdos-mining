// Erdős #1208 / OEIS A193838, A271490 — second, independent implementation (Node.js, worker threads).
// Exhaustive search for n points of the k x k grid with all pairwise distances distinct.
//   node gg.mjs k n [threads=20] [first_c=-1] [out.json]
// Same search tree as gg2.c (row-major order, first point (0,c), corner segments of length c removed),
// so the node counts must agree exactly; the data structures are different (a table of used squared
// distances and explicit loops instead of bitmasks of distance ids).
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { writeFileSync } from 'node:fs';
import os from 'node:os';

const PRE = 3;
function setup(k) {
  const K = k * k, dist = new Uint16Array(K * K);
  for (let a = 0; a < K; a++) for (let b = 0; b < K; b++) {
    const dr = ((a / k) | 0) - ((b / k) | 0), dc = (a % k) - (b % k); dist[a * K + b] = dr * dr + dc * dc;
  }
  return { K, dist };
}
function firstCands(k, c) {
  const out = [];
  for (let x = c + 1; x < k * k; x++) {
    const r = (x / k) | 0, cc = x % k;
    if ((r === 0 || r === k - 1) && (cc < c || cc > k - 1 - c)) continue;
    if ((cc === 0 || cc === k - 1) && (r < c || r > k - 1 - c)) continue;
    out.push(x);
  }
  return out;
}
function makeSearcher(k, n) {
  const { K, dist } = setup(k);
  const used = new Uint8Array(2 * k * k + 1), pts = new Int32Array(n);
  const cand = []; for (let i = 0; i <= n; i++) cand.push(new Int32Array(K));
  const clen = new Int32Array(n + 1);
  let nodes = 0; const sols = [];
  function place(m, i) { // returns number of distances marked, or -1 if p conflicts (never for a candidate)
    const C = cand[m], L = clen[m], p = C[i], pK = p * K;
    for (let j = 0; j < m; j++) { const d = dist[pK + pts[j]]; if (used[d]) throw new Error('invariant'); used[d] = 1; }
    pts[m] = p;
    const N = cand[m + 1]; let l = 0;
    for (let t = i + 1; t < L; t++) {
      const c = C[t], cK = c * K, dn = dist[cK + p];
      if (used[dn]) continue;
      let good = true;
      for (let q = 0; q < m; q++) { const d = dist[cK + pts[q]]; if (used[d] || d === dn) { good = false; break; } }
      if (good) N[l++] = c;
    }
    clen[m + 1] = l;
  }
  function unplace(m) { const pK = pts[m] * K; for (let q = 0; q < m; q++) used[dist[pK + pts[q]]] = 0; }
  function dfs(m) {
    nodes++;
    if (m === n) { sols.push(Array.from(pts)); return; }
    const L = clen[m], need = n - m;
    for (let i = 0; i + need <= L; i++) {
      place(m, i);
      if (clen[m + 1] >= need - 1) dfs(m + 1);
      unplace(m);
    }
  }
  function init(c) { used.fill(0); pts[0] = c; const f = firstCands(k, c); cand[1].set(f); clen[1] = f.length; }
  function prefixes(c, out) {
    init(c);
    (function g(m) {
      if (m === PRE) { out.push([pts[0], pts[1], pts[2]]); return; }
      const L = clen[m], need = n - m;
      for (let i = 0; i + need <= L; i++) { place(m, i); if (clen[m + 1] >= need - 1) g(m + 1); unplace(m); }
    })(1);
  }
  function runTask(t) {
    init(t[0]);
    for (let m = 1; m < PRE; m++) { const i = cand[m].subarray(0, clen[m]).indexOf(t[m]); if (i < 0) throw new Error('prefix'); place(m, i); }
    nodes = 0; sols.length = 0; dfs(PRE);
    return { nodes, sols: sols.map(s => s.slice()) };
  }
  return { prefixes, runTask };
}
function verify(k, pts) { // independent check from coordinates
  const seen = new Set();
  for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) {
    const dr = ((pts[i] / k) | 0) - ((pts[j] / k) | 0), dc = pts[i] % k - pts[j] % k, d = dr * dr + dc * dc;
    if (d === 0 || seen.has(d)) return false; seen.add(d);
  }
  return true;
}
if (isMainThread) {
  const k = +process.argv[2], n = +process.argv[3], nt = +(process.argv[4] || 20), onlyc = +(process.argv[5] ?? -1), outf = process.argv[6];
  const S = makeSearcher(k, n), tasks = [];
  for (let c = 0; c <= (k - 1) >> 1; c++) { if (onlyc >= 0 && c !== onlyc) continue; S.prefixes(c, tasks); }
  const t0 = Date.now(); let next = 0, done = 0, nodes = 0n; const sols = []; const byC = {};
  console.error(`k=${k} n=${n} tasks=${tasks.length} threads=${nt}`);
  const CH = 16;
  await new Promise(res => {
    let alive = nt;
    for (let w = 0; w < nt; w++) {
      const wk = new Worker(new URL(import.meta.url), { workerData: { k, n } });
      const give = () => { if (next >= tasks.length) { wk.postMessage(null); return; } wk.postMessage(tasks.slice(next, next + CH)); next += CH; };
      wk.on('message', r => {
        for (const x of r) { nodes += BigInt(x.nodes); byC[x.c] = (byC[x.c] || 0n) + BigInt(x.nodes); done++; for (const s of x.sols) sols.push(s); }
        if (Math.floor(done / 5000) !== Math.floor((done - r.length) / 5000)) console.error(`tasks ${done}/${tasks.length} nodes ${nodes} sols ${sols.length} t=${((Date.now() - t0) / 1000) | 0}s`);
        give();
      });
      wk.on('exit', () => { if (--alive === 0) res(); });
      give();
    }
  });
  const res = { k, n, first_c: onlyc, prefix: PRE, tasks: tasks.length, done, nodes: nodes.toString(), solutions: sols.length,
    nodes_by_first_c: Object.fromEntries(Object.entries(byC).map(([c, v]) => [c, v.toString()])),
    sols: sols.map(s => ({ points: s.map(p => [(p / k) | 0, p % k]), verified: verify(k, s) })),
    seconds: (Date.now() - t0) / 1000, node: process.version, cpus: os.cpus().length, threads: nt };
  console.log(JSON.stringify(res));
  if (outf) writeFileSync(outf, JSON.stringify(res, null, 1));
} else {
  const { k, n } = workerData, S = makeSearcher(k, n);
  parentPort.on('message', ts => {
    if (ts === null) { process.exit(0); }
    parentPort.postMessage(ts.map(t => ({ c: t[0], ...S.runTask(t) })));
  });
}
