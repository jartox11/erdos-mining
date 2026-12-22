// Erdos #530: every N-element set of reals with no Sidon subset of size K, up to
// translation and scaling, by an exhaustive search over polyhedral cones.
//
//   node search530.js K N [SHARD SHARDS]      full search (or one shard of it)
//   node search530.js --follow K FILE         regression test, see follow() below
//
// Exact integer arithmetic only (guarded against leaving the safe range).
// The method and its proof are in WRITEUP.md, section 3; names below match it.
'use strict';
const LIMIT = 2 ** 52;
const gcd = (a, b) => { while (b) { const t = a % b; a = b; b = t; } return a; };

// sign pattern of a linear functional given by its values on the rays:
// 0 identically zero, 1 positive on the open cone, -1 negative, 2 takes both signs
function sgn(h) {
  let p = false, m = false;
  for (const v of h) { if (v > 0) p = true; else if (v < 0) m = true; }
  return p ? (m ? 2 : 1) : (m ? -1 : 0);
}
function sameUpToScale(u, w) { // u, w not zero
  for (let i = 0; i < u.length; i++) for (let j = 0; j < i; j++)
    if (u[i] * w[j] !== u[j] * w[i]) return false;
  let k = 0; while (!u[k] && !w[k]) k++;
  return u[k] !== 0 && w[k] !== 0;
}

let K, N, onlyPath = null, collect = null;
let st = {};
function reset() { st = { nodes: 0, closed: 0, survivors: [], sizes: {}, maxAbs: 0, maxRays: 0, tasks: 0 }; }

// Intersect the open cone with h = 0 (strict = false) or h > 0 (strict = true); h takes both signs.
// X: rows x_i, ex: functionals known to be nonzero. Returns null if the result is empty.
function cut(X, ex, h, strict) {
  const r = h.length, n = X.length, P = [], Q = [], from = [];
  for (let i = 0; i < r; i++) {
    if (h[i] > 0) P.push(i); else if (h[i] < 0) Q.push(i); else from.push([i, 1, i, 0]);
    if (h[i] > 0 && strict) from.push([i, 1, i, 0]);
  }
  // extreme rays i, j are adjacent iff no third ray satisfies all the constraints tight at both
  const tight = [];
  for (let i = 0; i < r; i++) {
    let m = 0;
    for (let a = 1; a < n; a++) if (X[a][i] === X[a - 1][i]) m |= 1 << a;
    tight.push(m);
  }
  for (const i of P) for (const j of Q) {
    const m = tight[i] & tight[j];
    let adj = true;
    for (let l = 0; l < r; l++) if (l !== i && l !== j && (tight[l] & m) === m) { adj = false; break; }
    if (adj) from.push([i, -h[j], j, h[i]]);
  }
  const NX = X.map(() => []), NE = ex.map(() => []);
  for (const [i, a, j, b] of from) {
    let g = 0;
    const c = new Array(n), e = new Array(ex.length);
    for (let q = 0; q < n; q++) { c[q] = a * X[q][i] + b * X[q][j]; if (c[q] > LIMIT) throw new Error('overflow'); g = gcd(c[q], g); }
    if (!g) throw new Error('zero ray');
    for (let q = 0; q < ex.length; q++) { e[q] = a * ex[q][i] + b * ex[q][j]; if (Math.abs(e[q]) > LIMIT) throw new Error('overflow'); }
    for (let q = 0; q < n; q++) { c[q] /= g; if (c[q] > st.maxAbs) st.maxAbs = c[q]; NX[q].push(c[q]); }
    for (let q = 0; q < ex.length; q++) NE[q].push(e[q] / g);
  }
  if (!NX[0].length) return null;
  const E = [];
  for (const e of NE) { const s = sgn(e); if (s === 0) return null; if (s === 2) E.push(e); }
  if (NX[0].length > st.maxRays) st.maxRays = NX[0].length;
  return { X: NX, ex: E };
}

// X[i]: values of x_i on the rays; T: indices of the greedy Sidon subset; ex: nonzero functionals;
// sub[j]: j-subsets of indices that are Sidon at a general point of the cone.
function rec(X, T, ex, sub) {
  st.nodes++;
  const n = X.length, r = X[0].length;
  const D = [];
  for (let i = 0; i < n; i++) {
    D.push([]);
    for (let j = 0; j < i; j++) { const v = X[i].map((y, q) => y - X[j][q]); D[i].push({ v, k: v.join() }); }
  }
  const sidon = S => {
    const seen = new Set();
    for (let a = 1; a < S.length; a++) for (let b = 0; b < a; b++) {
      const k = D[S[a]][S[b]].k; if (seen.has(k)) return false; seen.add(k);
    }
    return true;
  };
  const ns = sub.map((l, j) => (j < 3 ? l : l.filter(sidon)));

  // Step A: some K-subset is still generically Sidon; branch over the coincidences that can break it.
  if (ns[K].length) {
    let best = null; const memo = new Map();
    for (const S of ns[K]) {
      const opts = [];
      for (let a = 1; a < K; a++) for (let b = 0; b < a; b++)
        for (let c = a + 1; c < K; c++) for (let d = b + 1; d < c; d++) { // x_a - x_b = x_c - x_d
          const key = ((S[a] * 32 + S[b]) * 32 + S[c]) * 32 + S[d];
          let o = memo.get(key);
          if (o === undefined) {
            const u = D[S[a]][S[b]].v, w = D[S[c]][S[d]].v, h = u.map((y, q) => y - w[q]);
            o = null;
            if (sgn(h) === 2 && !ex.some(e => sameUpToScale(e, h))) o = { h, abcd: [S[a], S[b], S[c], S[d]] };
            memo.set(key, o);
          }
          if (o && !opts.some(p => sameUpToScale(p.h, o.h))) opts.push(o);
        }
      if (!best || opts.length < best.length) { best = opts; if (!best.length) break; }
    }
    if (!best.length) { st.closed++; return; }
    const e2 = ex.slice();
    for (const o of best) {
      const [a, b, c, d] = o.abcd;
      if (onlyPath) { // follow one concrete set
        if (onlyPath[a] - onlyPath[b] === onlyPath[c] - onlyPath[d]) {
          const s = cut(X, e2, o.h, false); if (s) rec(s.X, T, s.ex, ns); return;
        }
      } else { const s = cut(X, e2, o.h, false); if (s) rec(s.X, T, s.ex, ns); }
      e2.push(o.h);
    }
    return;
  }

  if (collect && n === collect.at) { collect.tasks.push([X, T, ex, ns]); return; }
  st.sizes[n] = (st.sizes[n] || 0) + 1;
  if (n === N) { st.survivors.push(X.map(x => x.join('/')).join(' ')); return; }

  // Step B: the next element. Either x + t_c = t_a + t_b with t's in T, or T + x is Sidon.
  const cand = new Map();
  for (let a = 0; a < T.length; a++) for (let b = a; b < T.length; b++) for (let c = 0; c < a; c++) {
    const v = X[T[a]].map((y, q) => y + X[T[b]][q] - X[T[c]][q]);
    if (sgn(v.map((y, q) => y - X[n - 1][q])) >= 1) cand.set(v.join(), v);
  }
  // Step C: discard candidates x for which some (K-1)-subset S, Sidon on the whole cone, has S + x always Sidon.
  const rigid = ns[K - 1].filter(S => {
    for (let a = 1; a < K - 1; a++) for (let b = 0; b < a; b++)
      for (let c = a + 1; c < K - 1; c++) for (let d = b + 1; d < c; d++) {
        const u = D[S[a]][S[b]].v, w = D[S[c]][S[d]].v;
        if (sgn(u.map((y, q) => y - w[q])) === 2) return false;
      }
    return true;
  });
  for (const [k, v] of cand) {
    const dv = X.map(x => x.map((y, q) => v[q] - y));
    const canBreak = S => {
      for (let c = 0; c < K - 2; c++) for (let a = c + 1; a < K - 1; a++) for (let b = c + 1; b <= a; b++) {
        const u = dv[S[a]], w = D[S[b]][S[c]].v; // x - s_a = s_b - s_c
        const s = sgn(u.map((y, q) => y - w[q])); if (s === 0 || s === 2) return true;
      }
      return false;
    };
    if (!rigid.every(canBreak)) cand.delete(k);
  }
  if (T.length === K - 1 && cand.size < N - n) { st.closed++; return; }

  const extended = () => {
    const o = ns.map(l => l.slice()); o[1].push([n]);
    for (let j = 1; j < K; j++) for (const S of ns[j]) o[j + 1].push(S.concat([n]));
    return o;
  };
  if (onlyPath) { // is the next element of the followed set of the form t_a + t_b - t_c ?
    const A = onlyPath;
    for (let a = 0; a < T.length; a++) for (let b = a; b < T.length; b++) for (let c = 0; c < a; c++)
      if (A[T[a]] + A[T[b]] - A[T[c]] === A[n]) {
        const v = X[T[a]].map((y, q) => y + X[T[b]][q] - X[T[c]][q]);
        if (cand.has(v.join())) addForm(v);
        return;
      }
    addFree(); return;
  }
  for (const v of cand.values()) addForm(v);
  if (T.length < K - 1) addFree();

  function addForm(v) {
    const h = v.map((y, q) => y - X[n - 1][q]);
    let s = { X: X.concat([v]), ex };
    if (sgn(h) === 2) s = cut(s.X, ex, h, true);
    if (s) rec(s.X, T, s.ex, extended());
  }
  function addFree() { // x = x_{n-1} + (new positive parameter)
    if (T.length >= K - 1) return;
    const X2 = X.map(x => x.concat([0])); X2.push(X[n - 1].concat([1]));
    const e2 = ex.map(e => e.concat([0]));
    for (let a = 0; a < T.length; a++) for (let b = a; b < T.length; b++) for (let c = 0; c < a; c++) {
      const h = X2[n].map((y, q) => y + X2[T[c]][q] - X2[T[a]][q] - X2[T[b]][q]);
      if (sgn(h) === 2) e2.push(h);
    }
    rec(X2, T.concat([n]), e2, extended());
  }
}

function start() { const sub = Array.from({ length: K + 1 }, () => []); sub[1] = [[0], [1]]; sub[2] = [[0, 1]]; rec([[0], [1]], [0, 1], [], sub); }

// Regression test: FILE holds integer sets known (by brute force) to have no Sidon K-subset.
// Follow the single branch that contains each set and check that it is not lost.
function follow(sets) {
  let lost = 0;
  for (const A of sets) { reset(); N = A.length; onlyPath = A; start(); if (st.survivors.length !== 1) { lost++; console.log('LOST', A.join(' ')); } }
  onlyPath = null;
  console.log(`K=${K}: followed ${sets.length} sets, lost ${lost}`);
  return lost;
}

const arg = process.argv.slice(2);
if (arg[0] === '--follow') {
  K = +arg[1];
  const sets = require('fs').readFileSync(arg[2], 'utf8').split('\n').filter(s => s.trim()).map(s => s.trim().split(/\s+/).map(Number));
  process.exit(follow(sets) ? 1 : 0);
}
K = +arg[0]; N = +arg[1];
const shard = +(arg[2] || 0), shards = +(arg[3] || 1), t0 = Date.now();
reset();
if (shards === 1) start();
else {
  collect = { at: 7, tasks: [] }; start();
  const tasks = collect.tasks; collect = null; st.tasks = tasks.length;
  if (shard) { st.nodes = 0; st.closed = 0; st.sizes = {}; }
  tasks.forEach((t, i) => { if (i % shards === shard) rec(...t); });
}
console.log(JSON.stringify({ K, N, shard, shards, tasks: st.tasks, nodes: st.nodes, closed: st.closed, sizes: st.sizes,
  survivors: st.survivors, maxAbs: st.maxAbs, maxRays: st.maxRays, seconds: (Date.now() - t0) / 1000 }));
