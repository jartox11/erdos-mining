#!/usr/bin/env node
/*
 * verify790.js -- independent exact verifier for Q(n,k):
 *
 *     "every set of n distinct real numbers contains a sum-free subset of size k"
 *
 * where B is sum-free iff no t in B equals the sum of >= 2 pairwise distinct
 * OTHER elements of B.
 *
 * Usage:   node verify790.js n k [--threads T] [--depth D] [--nosym] [--cap LOG2]
 *          (defaults: T = 1, D = 2 (frontier depth used to split work), symmetry on,
 *           LOG2 = 20: the shared memo table has 2^LOG2 slots; use 25 for (11,5))
 * With T > 1 the master expands the tree to depth D, and worker threads close the
 * distinct depth-D nodes; all workers share one exact memo table (SharedArrayBuffer,
 * full keys, compare-and-swap insertion), so each subspace is expanded once.
 * A node found in the memo is either closed or being closed by some thread; the
 * verdict TRUE is only printed after every thread has finished all its work.
 *
 * METHOD (all arithmetic that the verdict depends on is exact integer arithmetic)
 * ------------------------------------------------------------------------------
 * A counterexample is a strictly increasing real vector x_0 < ... < x_{n-1} such
 * that every k-subset Q of indices is "bad": some ATOM  x_t = sum_{i in S} x_i
 * (t notin S, S u {t} subset of Q, 2 <= |S| <= k-1) holds.
 *
 * Search node = linear subspace V of R^n (kernel of a set of atoms) containing a
 * strictly increasing vector w (the WITNESS, a small integer vector, checked
 * exactly). At a node:
 *   - atoms vanishing identically on V are "implied" (exact test: the atom
 *     vanishes on an integer basis N of V);
 *   - pick a k-subset Q with no implied atom. If none exists, w is a
 *     counterexample (re-verified by brute force straight from the definition).
 *   - any counterexample x in V satisfies some atom a of Q, hence lies in
 *     V n ker(a), which then contains a strictly increasing vector. So we branch
 *     on exactly those atoms a of Q that are FEASIBLE (V n ker a contains a
 *     strictly increasing vector). No feasible atom => node closed.
 *   - nodes are memoised by the canonical reduced row echelon form of the
 *     annihilator of V (primitive integer rows), optionally modulo the
 *     reflection x_i -> -x_{n-1-i}.
 * Q(n,k) is TRUE iff the root (V = R^n) closes.
 *
 * FEASIBILITY TEST (no double description / no extreme rays)
 * ----------------------------------------------------------
 * Let C = {x in V : x strictly increasing} (nonempty, convex, open in V),
 * g_j(x) = x_j - x_{j-1} the gap functionals, a the atom, s = sign a(w) != 0.
 * Exactly one of the following holds, and each is certified exactly:
 *   (FEAS)   there is z in C with a(z) = 0. Certificate: the integer vector z;
 *            we check  z strictly increasing, R z = 0, a(z) = 0.
 *   (INFEAS) L*s*a = sum_j C_j g_j  (mod annihilator of V) with integers L > 0,
 *            C_j >= 0. Then for x in C: L*s*a(x) = sum C_j g_j(x) >= 0, and it
 *            is > 0 because not all C_j vanish (a(w) != 0), so a has no zero on
 *            C. Certificate: (L, C); we check C_j >= 0, some C_j > 0, and that
 *            v = L*s*a - sum C_j g_j satisfies v . N_i = 0 for every basis
 *            vector N_i of V (N is validated against the RREF at creation).
 * Certificates are found by (1) cheap tricks: a(u) = 0 or opposite signs of a at
 * two known points of C (then an exact convex combination is a zero of a in C);
 * (2) otherwise an exact phase-1 simplex (Bland's rule, integer row-scaled
 * tableau, no floating point) for  "s*a|V in cone{g_j|V}":  P c = b, c >= 0
 * with P = (N^T g_j)_j, b = N^T (s a). Optimum 0 gives (INFEAS); a positive
 * optimum gives a dual vector y, x = -N y lies in the closed cone with
 * s*a(x) < 0, and z = |a(w)| x + |a(x)| w gives (FEAS). The simplex runs on JS
 * doubles holding integers with an overflow guard (entries <= 2^26 so that all
 * products/differences are exact); on guard failure the identical code is rerun
 * on BigInt. Whatever the simplex returns, ONLY the exactly checked
 * certificates above are trusted (certificate checks for the LP are in BigInt).
 * Floating point is used only in shrink(): to guess a small integer witness
 * from a huge exact one; the guess is then checked exactly.
 * Infeasibility of an atom is inherited by all descendants (smaller V); that is
 * the only information passed down besides implied atoms.
 *
 * Any failed internal check aborts with "FATAL" (verdict INCONCLUSIVE), never
 * with a guessed answer.
 */
'use strict';
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');

const SMALL = 2 ** 25;   // bound for RREF / kernel-basis entries
const LIMW = 2 ** 24;    // bound for witness entries
const LPLIM = 2 ** 26;   // bound for simplex tableau entries (Number mode)
const POOLMAX = 12;

function fatal(msg) { throw new Error('FATAL: ' + msg); }
function gcd(a, b) { a = Math.abs(a); b = Math.abs(b); while (b) { const t = a % b; a = b; b = t; } return a; }
function normRow(v) {
  let g = 0;
  for (let i = 0; i < v.length; i++) { const x = v[i]; if (x !== 0) { g = gcd(g, x); if (g === 1) break; } }
  if (g > 1) for (let i = 0; i < v.length; i++) v[i] /= g;
  return v;
}
function chkRow(v, lim) { for (let i = 0; i < v.length; i++) { const x = v[i]; if (!(x <= lim && x >= -lim)) fatal('overflow guard (row)'); } }
function popcount(x) { let c = 0; while (x) { x &= x - 1; c++; } return c; }
function bgcd(a, b) { if (a < 0n) a = -a; if (b < 0n) b = -b; while (b !== 0n) { const t = a % b; a = b; b = t; } return a; }

/* ---- exact phase-1 simplex, generic over Number / BigInt (compiled twice) ---- */
function lpFactory(ZERO, ONE, LIM, CHK) {
  function gcdg(a, b) { if (a < ZERO) a = -a; if (b < ZERO) b = -b; while (b !== ZERO) { const t = a % b; a = b; b = t; } return a; }
  // T: m constraint rows + objective row T[m]; width W = nc + m + 2.
  // columns: 0..nc-1 structural, nc..nc+m-1 artificial, nc+m = RHS, nc+m+1 = sigma.
  return function lp(T, m, nc, basis) {
    const W = nc + m + 2, RHS = nc + m, O = T[m];
    let iter = 0;
    for (;;) {
      if (++iter > 100000) throw new Error('FATAL: simplex iteration cap');
      let q = -1;
      for (let j = 0; j < nc; j++) if (O[j] < ZERO) { q = j; break; }       // Bland: smallest index
      if (q < 0) return iter;
      let p = -1;
      for (let i = 0; i < m; i++) {
        const e = T[i][q];
        if (e > ZERO) {
          if (p < 0) p = i;
          else {
            const l = T[i][RHS] * T[p][q], r = T[p][RHS] * e;
            if (l < r || (l === r && basis[i] < basis[p])) p = i;
          }
        }
      }
      if (p < 0) throw new Error('FATAL: phase-1 LP unbounded (impossible)');
      const Rp = T[p], d = Rp[q];
      for (let k2 = 0; k2 <= m; k2++) {
        if (k2 === p) continue;
        const Rk = T[k2], c = Rk[q];
        if (c === ZERO) continue;
        let g = ZERO;
        for (let j = 0; j < W; j++) {
          const v = d * Rk[j] - c * Rp[j];
          Rk[j] = v;
          if (v !== ZERO && g !== ONE) g = gcdg(g, v);
        }
        if (g !== ONE && g !== ZERO) for (let j = 0; j < W; j++) Rk[j] = Rk[j] / g;
        if (CHK) for (let j = 0; j < W; j++) { const v = Rk[j]; if (v > LIM || v < -LIM) throw 'OVF'; }
      }
      basis[p] = q;
    }
  };
}
const lpSrc = 'return (' + lpFactory.toString() + ')';
const lpNum = (new Function(lpSrc))()(0, 1, LPLIM, true);
const lpBig = (new Function(lpSrc))()(0n, 1n, 0n, false);

/* ------------------------------- core ------------------------------- */
function makeCore(n, k, useSym, shared) {
  if (!(k >= 3 && n >= k && n <= 15)) fatal('need 3 <= k <= n <= 15');
  const nc = n - 1;
  // atoms
  const aT = [], aS = [], aMask = [];
  for (let t = 0; t < n; t++) {
    for (let mask = 0; mask < (1 << n); mask++) {
      if ((mask >> t) & 1) continue;
      const pc = popcount(mask);
      if (pc < 2 || pc > k - 1) continue;
      const S = []; for (let i = 0; i < n; i++) if ((mask >> i) & 1) S.push(i);
      aT.push(t); aS.push(S); aMask.push(mask | (1 << t));
    }
  }
  const nA = aT.length;
  const STR = k + 1;
  const AI = new Int8Array(nA * STR);
  for (let a = 0; a < nA; a++) { AI[a * STR] = aT[a]; AI[a * STR + 1] = aS[a].length; for (let i = 0; i < aS[a].length; i++) AI[a * STR + 2 + i] = aS[a][i]; }
  const qMask = [];
  for (let mask = 0; mask < (1 << n); mask++) if (popcount(mask) === k) qMask.push(mask);
  const nQ = qMask.length;
  const qAtoms = [], atomQs = [];
  for (let a = 0; a < nA; a++) atomQs.push([]);
  for (let q = 0; q < nQ; q++) {
    const l = [];
    for (let a = 0; a < nA; a++) if ((aMask[a] & ~qMask[q]) === 0) { l.push(a); atomQs[a].push(q); }
    qAtoms.push(l);
  }

  const stats = { nodes: 0, memoHits: 0, lp: 0, lpInfeas: 0, lpFeas: 0, lpBig: 0, quickFeas: 0, shrinks: 0, maxDepth: 0, closedNoBranch: 0, lpIters: 0 };
  const memo = new Set();
  let counterexample = null;
  let onProgress = null;
  // memo lookup-or-insert. Local Set, or (multi-thread) an exact shared open-addressing table
  // storing the FULL key (no hashing shortcuts: equality is decided on the whole key).
  // header word: 0 = empty, 1 = being written, otherwise a tag derived from the hash.
  function memoSeen(key) {
    if (!shared || key.length >= shared.KW || key.charCodeAt(0) === 0xffff) {
      if (memo.has(key)) return true; memo.add(key); return false;
    }
    const { hdr, keys, cnt, KW, mask, cap } = shared, L = key.length;
    let h = 2166136261;
    for (let i = 0; i < L; i++) { h ^= key.charCodeAt(i); h = Math.imul(h, 16777619); }
    const tag = (h & 0x7ffffffc) | 2;
    let idx = (h ^ (h >>> 15)) & mask;
    for (;;) {
      const v = Atomics.load(hdr, idx);
      if (v === 0) {
        if (Atomics.compareExchange(hdr, idx, 0, 1) === 0) {
          const o = idx * KW; keys[o] = L;
          for (let i = 0; i < L; i++) keys[o + 1 + i] = key.charCodeAt(i);
          Atomics.store(hdr, idx, tag);
          if (Atomics.add(cnt, 0, 1) > cap * 0.85) fatal('shared memo table full (raise --cap)');
          return false;
        }
        continue;
      }
      if (v === 1) continue;                       // another thread is writing this slot: wait
      if (v === tag) {
        const o = idx * KW;
        if (keys[o] === L) { let eq = true; for (let i = 0; i < L; i++) if (keys[o + 1 + i] !== key.charCodeAt(i)) { eq = false; break; } if (eq) return true; }
      }
      idx = (idx + 1) & mask;
    }
  }

  function evalAtom(a, x) {
    const o = a * STR; let v = x[AI[o]]; const c = AI[o + 1];
    for (let i = 0; i < c; i++) v -= x[AI[o + 2 + i]];
    return v;
  }
  function atomVec(a) { const v = new Array(n).fill(0); v[aT[a]] = 1; for (const s of aS[a]) v[s] = -1; return v; }
  function atomStr(a) { return 'x' + aT[a] + '=' + aS[a].map(s => 'x' + s).join('+'); }

  /* ---- exact RREF (primitive integer rows, positive pivots, sorted) ---- */
  function extendRREF(R, piv, a) {
    let v = a.slice();
    for (let i = 0; i < R.length; i++) {
      const p = piv[i], c = v[p];
      if (c !== 0) {
        const row = R[i], d = row[p];
        for (let j = 0; j < n; j++) v[j] = d * v[j] - c * row[j];
        normRow(v); chkRow(v, SMALL);
      }
    }
    let p0 = -1;
    for (let j = 0; j < n; j++) if (v[j] !== 0) { p0 = j; break; }
    if (p0 < 0) return null;
    if (v[p0] < 0) for (let j = 0; j < n; j++) v[j] = -v[j];
    normRow(v);
    const nR = [], nP = [];
    let inserted = false;
    for (let i = 0; i < R.length; i++) {
      if (!inserted && piv[i] > p0) { nR.push(v); nP.push(p0); inserted = true; }
      let row = R[i]; const c = row[p0];
      if (c !== 0) {
        const d = v[p0]; const nr = new Array(n);
        for (let j = 0; j < n; j++) nr[j] = d * row[j] - c * v[j];
        normRow(nr); chkRow(nr, SMALL);
        if (!(nr[piv[i]] > 0)) fatal('rref pivot sign');
        row = nr;
      }
      nR.push(row); nP.push(piv[i]);
    }
    if (!inserted) { nR.push(v); nP.push(p0); }
    return { R: nR, piv: nP };
  }
  // sub = { R, piv, N (integer basis of V = ker R), free, P (P[i][j] = g_{j+1}(N_i)) }
  function buildSub(R, piv) {
    const r = R.length;
    const isPiv = new Uint8Array(n); for (const p of piv) isPiv[p] = 1;
    // RREF sanity: pivot columns form an identity pattern
    for (let i = 0; i < r; i++) for (let i2 = 0; i2 < r; i2++) {
      const e = R[i][piv[i2]];
      if (i === i2 ? !(e > 0) : e !== 0) fatal('rref structure');
    }
    const N = [], free = [];
    for (let f = 0; f < n; f++) {
      if (isPiv[f]) continue;
      let L = 1;
      for (let i = 0; i < r; i++) {
        const c = R[i][f];
        if (c !== 0) { const pv = R[i][piv[i]]; const d = pv / gcd(pv, c); L = L / gcd(L, d) * d; if (!(L <= SMALL)) fatal('overflow guard (kernel lcm)'); }
      }
      const v = new Array(n).fill(0); v[f] = L;
      for (let i = 0; i < r; i++) {
        const c = R[i][f];
        if (c !== 0) { const qv = (-c * L) / R[i][piv[i]]; if (!Number.isInteger(qv)) fatal('kernel divisibility'); v[piv[i]] = qv; }
      }
      chkRow(v, SMALL);
      for (let i = 0; i < r; i++) { let s = 0; for (let j = 0; j < n; j++) s += R[i][j] * v[j]; if (s !== 0) fatal('kernel check'); }
      N.push(v); free.push(f);
    }
    if (N.length + r !== n) fatal('rank');
    const P = N.map(v => { const p = new Array(nc); for (let j = 1; j < n; j++) p[j - 1] = v[j] - v[j - 1]; return p; });
    return { R, piv, N, free, P };
  }
  function keyOf(R, piv) {
    let pm = 0; for (const p of piv) pm |= 1 << p;
    const codes = [pm]; let ok = true;
    for (let i = 0; i < R.length; i++) {
      const row = R[i];
      for (let j = 0; j < n; j++) {
        if (j !== piv[i] && ((pm >> j) & 1)) continue;
        const v = row[j] + 32768;
        if (v < 0 || v > 65534) ok = false;
        codes.push(v);
      }
    }
    if (!ok) return '\uffff' + pm + '|' + R.map(r => r.join(',')).join(';');
    return String.fromCharCode.apply(null, codes);
  }
  function canonKey(sub) {
    const k1 = keyOf(sub.R, sub.piv);
    if (!useSym) return k1;
    let R2 = [], p2 = [];
    for (const row of sub.R) {
      const res = extendRREF(R2, p2, row.slice().reverse());
      if (!res) fatal('symmetry rref');
      R2 = res.R; p2 = res.piv;
    }
    const k2 = keyOf(R2, p2);
    return k1 < k2 ? k1 : k2;
  }

  /* ---- witnesses ---- */
  function verifyWitness(sub, a, z) {
    if (z.length !== n) fatal('witness length');
    for (let j = 0; j < n; j++) if (!Number.isInteger(z[j]) || !(Math.abs(z[j]) <= LIMW)) fatal('witness size');
    for (let j = 1; j < n; j++) if (!(z[j] > z[j - 1])) fatal('witness not strictly increasing');
    for (const row of sub.R) { let s = 0; for (let j = 0; j < n; j++) s += row[j] * z[j]; if (s !== 0) fatal('witness not in V'); }
    if (a >= 0 && evalAtom(a, z) !== 0) fatal('witness does not satisfy atom');
  }
  // heuristic (floating point): small integer point of ker(csub) near direction zf; result verified by caller
  function shrink(zf, csub) {
    const N = csub.N, m = N.length;
    if (m === 0) return null;
    const c = new Array(m); let mx = 0;
    for (let i = 0; i < m; i++) { c[i] = zf[csub.free[i]] / N[i][csub.free[i]]; mx = Math.max(mx, Math.abs(c[i])); }
    if (!(mx > 0)) return null;
    for (let scale = 1; scale <= 2 ** 40; scale *= 2) {
      const x = new Array(n).fill(0); let big = false;
      for (let i = 0; i < m; i++) {
        const ci = Math.round(c[i] / mx * scale);
        if (ci !== 0) for (let j = 0; j < n; j++) x[j] += ci * N[i][j];
      }
      let inc = true;
      for (let j = 0; j < n; j++) { if (!(Math.abs(x[j]) <= LIMW)) big = true; if (j > 0 && !(x[j] > x[j - 1])) inc = false; }
      if (big) return null;
      if (inc) return normRow(x);
    }
    return null;
  }
  function getChildSub(node, a) {
    let cs = node.csub.get(a);
    if (!cs) {
      const res = extendRREF(node.sub.R, node.sub.piv, atomVec(a));
      if (!res) fatal('child of implied atom');
      cs = buildSub(res.R, res.piv);
      node.csub.set(a, cs);
    }
    return cs;
  }

  /* ---- nodes ---- */
  function initNode(sub, w, pstate, pcnt, pbad, path) {
    verifyWitness(sub, -1, w);
    const state = new Uint8Array(nA);
    if (pstate) for (let a = 0; a < nA; a++) { const s = pstate[a]; state[a] = s === 3 ? 0 : s; }
    let cnt, bad;
    if (pcnt) { cnt = Int16Array.from(pcnt); bad = Uint8Array.from(pbad); }
    else {
      cnt = new Int16Array(nQ); bad = new Uint8Array(nQ);
      for (let q = 0; q < nQ; q++) { let c = 0; for (const a of qAtoms[q]) { if (state[a] !== 2) c++; if (state[a] === 1) bad[q] = 1; } cnt[q] = c; }
    }
    const fc = new Int16Array(nQ);
    const node = { sub, w, state, cnt, bad, fc, wit: new Map(), pool: [w], csub: new Map(), path };
    const N = sub.N;
    for (let a = 0; a < nA; a++) {
      if (state[a] !== 0) continue;
      if (evalAtom(a, w) !== 0) continue;
      let imp = true;
      for (let i = 0; i < N.length; i++) if (evalAtom(a, N[i]) !== 0) { imp = false; break; }
      if (imp) { state[a] = 1; const qs = atomQs[a]; for (let i = 0; i < qs.length; i++) bad[qs[i]] = 1; }
      else { state[a] = 3; node.wit.set(a, w); const qs = atomQs[a]; for (let i = 0; i < qs.length; i++) fc[qs[i]]++; }
    }
    return node;
  }
  function setInfeasible(node, a) { node.state[a] = 2; const qs = atomQs[a]; for (let i = 0; i < qs.length; i++) node.cnt[qs[i]]--; }
  function setFeasible(node, a, z) {
    node.state[a] = 3; node.wit.set(a, z);
    { const qs = atomQs[a], fc = node.fc; for (let i = 0; i < qs.length; i++) fc[qs[i]]++; }
    if (node.pool.length < POOLMAX && node.pool.indexOf(z) < 0) node.pool.push(z);
  }

  function testAtom(node, a) {
    const w = node.w, va = evalAtom(a, w);
    if (va === 0) fatal('testAtom: atom vanishes at witness');
    const pool = node.pool;
    for (let pi = 1; pi < pool.length; pi++) {
      const u = pool[pi], vu = evalAtom(a, u);
      if (vu === 0) { stats.quickFeas++; verifyWitness(node.sub, a, u); setFeasible(node, a, u); return; }
      if ((vu > 0) !== (va > 0)) {
        const cu = Math.abs(vu), cw = Math.abs(va);
        let z = new Array(n); let mx = 0;
        for (let j = 0; j < n; j++) { z[j] = cu * w[j] + cw * u[j]; if (!Number.isSafeInteger(z[j])) fatal('overflow guard (pool combination)'); }
        normRow(z);
        for (let j = 0; j < n; j++) mx = Math.max(mx, Math.abs(z[j]));
        if (mx > LIMW) {
          const zf = z.map(x => x / mx);
          z = shrink(zf, getChildSub(node, a)); stats.shrinks++;
          if (!z) fatal('could not shrink witness (pool)');
        }
        stats.quickFeas++;
        verifyWitness(node.sub, a, z); setFeasible(node, a, z); return;
      }
    }
    lpTest(node, a, va > 0 ? 1 : -1);
  }

  function lpTest(node, a, s) {
    const sub = node.sub, N = sub.N, P = sub.P, m = N.length, W = nc + m + 2, RHS = nc + m, SIG = nc + m + 1;
    stats.lp++;
    const sg = new Array(m);
    function build() {
      const T = []; const O = new Array(W).fill(0); let big = false;
      for (let i = 0; i < m; i++) {
        const bi = s * evalAtom(a, N[i]); const sgi = bi < 0 ? -1 : 1; sg[i] = sgi;
        const row = new Array(W).fill(0); const Pi = P[i];
        for (let j = 0; j < nc; j++) { const v = sgi * Pi[j]; row[j] = v; O[j] -= v; }
        row[nc + i] = 1; row[RHS] = sgi * bi; O[RHS] -= sgi * bi;
        for (let j = 0; j < W; j++) if (Math.abs(row[j]) > LPLIM) big = true;
        T.push(row);
      }
      O[SIG] = 1;
      for (let j = 0; j < W; j++) if (Math.abs(O[j]) > LPLIM) big = true;
      T.push(O);
      return { T, big };
    }
    const basis = new Array(m);
    let TB = null;
    let b0 = build();
    if (!b0.big) {
      for (let i = 0; i < m; i++) basis[i] = nc + i;
      try { stats.lpIters += lpNum(b0.T, m, nc, basis); TB = b0.T.map(r => r.map(BigInt)); }
      catch (e) { if (e !== 'OVF') throw e; b0 = build(); }
    }
    if (!TB) {
      stats.lpBig++;
      for (let i = 0; i < m; i++) basis[i] = nc + i;
      TB = b0.T.map(r => r.map(BigInt));
      stats.lpIters += lpBig(TB, m, nc, basis);
    }
    const O = TB[m];
    const sB = BigInt(s);
    if (O[RHS] === 0n) {
      // s*a|V in cone{g_j|V}: build and verify the infeasibility certificate
      let L = 1n;
      for (let i = 0; i < m; i++) if (basis[i] < nc && TB[i][RHS] !== 0n) L *= TB[i][basis[i]];
      const C = new Array(nc).fill(0n);
      for (let i = 0; i < m; i++) if (basis[i] < nc && TB[i][RHS] !== 0n) C[basis[i]] = TB[i][RHS] * L / TB[i][basis[i]];
      if (!(L > 0n)) fatal('certificate L');
      let pos = false;
      for (let j = 0; j < nc; j++) { if (C[j] < 0n) fatal('certificate sign'); if (C[j] > 0n) pos = true; }
      if (!pos) fatal('certificate trivial');
      const v = new Array(n).fill(0n);
      v[aT[a]] += L * sB; for (const i of aS[a]) v[i] -= L * sB;
      for (let j = 1; j < n; j++) { v[j] -= C[j - 1]; v[j - 1] += C[j - 1]; }
      for (let i = 0; i < m; i++) { let d = 0n; for (let j = 0; j < n; j++) d += v[j] * BigInt(N[i][j]); if (d !== 0n) fatal('infeasibility certificate rejected'); }
      stats.lpInfeas++;
      setInfeasible(node, a);
      return;
    }
    if (!(O[RHS] < 0n) || !(O[SIG] > 0n)) fatal('phase-1 objective sign');
    // separating direction
    const x = new Array(n).fill(0n);
    for (let i = 0; i < m; i++) {
      const y = BigInt(sg[i]) * (O[SIG] - O[nc + i]);
      if (y !== 0n) for (let j = 0; j < n; j++) x[j] -= BigInt(N[i][j]) * y;
    }
    for (let j = 1; j < n; j++) if (x[j] < x[j - 1]) fatal('separation: x not in closed cone');
    let ax = x[aT[a]]; for (const i of aS[a]) ax -= x[i]; ax *= sB;
    if (!(ax < 0n)) fatal('separation: wrong sign');
    const aw = BigInt(Math.abs(evalAtom(a, node.w)));
    const zB = new Array(n); let g = 0n, mx = 0n;
    for (let j = 0; j < n; j++) { zB[j] = aw * x[j] - ax * BigInt(node.w[j]); g = bgcd(g, zB[j]); }
    if (g === 0n) fatal('zero witness');
    for (let j = 0; j < n; j++) { zB[j] /= g; const ab = zB[j] < 0n ? -zB[j] : zB[j]; if (ab > mx) mx = ab; }
    let z;
    if (mx <= BigInt(LIMW)) z = zB.map(Number);
    else {
      const zf = zB.map(v => Number((v << 62n) / mx) / 2 ** 62);
      z = shrink(zf, getChildSub(node, a)); stats.shrinks++;
      if (!z) fatal('could not shrink witness (lp)');
    }
    verifyWitness(sub, a, z);
    stats.lpFeas++;
    setFeasible(node, a, z);
  }

  // Returns -1 if every k-subset has an implied atom (then w is a counterexample); otherwise a
  // k-subset Q without implied atoms, all of whose atoms are classified feasible / infeasible,
  // and whose number of feasible atoms is minimal among all such k-subsets (best-first on the
  // lower bound fc[q] = number of atoms of q already known feasible). The choice of Q only
  // affects the size of the search, never its soundness.
  function chooseQ(node) {
    const { state, cnt, bad, fc } = node;
    for (;;) {
      let best = -1, bl = 1e9, bc = 1e9;
      for (let q = 0; q < nQ; q++) {
        if (bad[q]) continue;
        const l = fc[q];
        if (l < bl || (l === bl && cnt[q] < bc)) { best = q; bl = l; bc = cnt[q]; }
      }
      if (best < 0) return -1;
      let tested = 0;
      const l = qAtoms[best];
      for (let i = 0; i < l.length && fc[best] === bl; i++) if (state[l[i]] === 0) { testAtom(node, l[i]); tested++; }
      if (!tested) return best;
    }
  }

  // brute force straight from the definition: is every k-subset of x NOT sum-free?
  function bruteIsCounterexample(x) {
    if (x.length !== n) return false;
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) if (x[i] === x[j]) return false;
    for (let mask = 0; mask < (1 << n); mask++) {
      if (popcount(mask) !== k) continue;
      const el = []; for (let i = 0; i < n; i++) if ((mask >> i) & 1) el.push(x[i]);
      let sumfree = true;
      outer: for (let ti = 0; ti < k; ti++) {
        const others = el.filter((_, i) => i !== ti);
        for (let sm = 0; sm < (1 << (k - 1)); sm++) {
          if (popcount(sm) < 2) continue;
          let s = 0; for (let i = 0; i < k - 1; i++) if ((sm >> i) & 1) s += others[i];
          if (s === el[ti]) { sumfree = false; break outer; }
        }
      }
      if (sumfree) return false;
    }
    return true;
  }

  function childrenOf(node, q) { const out = []; for (const a of qAtoms[q]) { if (node.state[a] === 3) out.push(a); else if (node.state[a] !== 2) fatal('unclassified atom in chosen Q'); } return out; }

  // DFS. Returns true iff the node is closed (contains no counterexample).
  // frontier: if non-null and depth === frontierDepth, the node is pushed there instead of being solved.
  function solve(node, depth, frontier, frontierDepth) {
    if (frontier && depth === frontierDepth) {
      frontier.push({ path: node.path, w: node.w, state: node.state });
      return true;
    }
    stats.nodes++;
    if (onProgress && stats.nodes % 5000 === 0) onProgress();
    if (depth > stats.maxDepth) stats.maxDepth = depth;
    const q = chooseQ(node);
    if (q < 0) {
      if (!bruteIsCounterexample(node.w)) fatal('claimed counterexample fails brute-force check');
      counterexample = { x: node.w.slice(), atoms: node.path.map(atomStr) };
      return false;
    }
    const ch = childrenOf(node, q);
    if (ch.length === 0) { stats.closedNoBranch++; return true; }
    for (const a of ch) {
      const cs = getChildSub(node, a);
      const key = canonKey(cs);
      if (memoSeen(key)) { stats.memoHits++; continue; }
      const child = initNode(cs, node.wit.get(a), node.state, node.cnt, node.bad, node.path.concat([a]));
      node.csub.delete(a);
      if (!solve(child, depth + 1, frontier, frontierDepth)) return false;
    }
    return true;
  }

  function rootNode() {
    const w = []; for (let i = 0; i < n; i++) w.push(i);
    return initNode(buildSub([], []), w, null, null, null, []);
  }
  function nodeFromTask(task) {
    let R = [], piv = [];
    for (const a of task.path) { const res = extendRREF(R, piv, atomVec(a)); if (!res) fatal('task path dependent'); R = res.R; piv = res.piv; }
    return initNode(buildSub(R, piv), task.w, task.state, null, null, task.path.slice());
  }
  return { nA, nQ, stats, memo, setProgress: (f) => { onProgress = f; }, solve, rootNode, nodeFromTask, bruteIsCounterexample, getCounterexample: () => counterexample };
}

/* ------------------------------- driver ------------------------------- */
function addStats(tot, s) { for (const key in s) { if (key === 'maxDepth') tot[key] = Math.max(tot[key] || 0, s[key]); else tot[key] = (tot[key] || 0) + s[key]; } }

if (!isMainThread) {
  const { n, k, useSym, sharedBufs } = workerData;
  const shared = { hdr: new Int32Array(sharedBufs.hdr), keys: new Uint16Array(sharedBufs.keys), cnt: new Int32Array(sharedBufs.cnt), KW: sharedBufs.KW, cap: sharedBufs.cap, mask: sharedBufs.cap - 1 };
  const core = makeCore(n, k, useSym, shared);
  core.setProgress(() => parentPort.postMessage({ type: 'prog', stats: core.stats }));
  parentPort.on('message', (msg) => {
    if (msg.type !== 'task') return;
    try {
      const node = core.nodeFromTask(msg.task);
      const closed = core.solve(node, msg.task.path.length, null, 0);
      parentPort.postMessage({ type: 'done', id: msg.id, closed, ce: core.getCounterexample(), stats: core.stats, memo: core.memo.size });
    } catch (e) {
      parentPort.postMessage({ type: 'error', id: msg.id, error: String(e && e.stack || e) });
    }
  });
} else {
  const args = process.argv.slice(2);
  const pos = args.filter(a => !a.startsWith('--'));
  const opt = (name, def) => { const i = args.indexOf('--' + name); return i >= 0 ? Number(args[i + 1]) : def; };
  if (pos.length < 2) { console.log('usage: node verify790.js n k [--threads T] [--depth D] [--nosym]'); process.exit(2); }
  const n = Number(pos[0]), k = Number(pos[1]);
  const threads = opt('threads', 1), depth = opt('depth', 2), useSym = !args.includes('--nosym'), capLog = opt('cap', 20);
  const t0 = Date.now();
  const el = () => ((Date.now() - t0) / 1000).toFixed(1) + 's';
  console.log(`verify790: Q(${n},${k})  threads=${threads} frontierDepth=${threads > 1 ? depth : '-'} symmetry=${useSym}  node ${process.version}  start ${new Date().toISOString()}`);
  const core = makeCore(n, k, useSym, null);
  console.log(`atoms=${core.nA}  k-subsets=${core.nQ}`);
  const finish = (verdict, ce, tot, extra) => {
    console.log('stats: ' + JSON.stringify(tot) + (extra || ''));
    if (ce) {
      console.log('counterexample x = [' + ce.x.join(', ') + ']   (atoms chosen: ' + ce.atoms.join(' ; ') + ')');
      console.log('brute-force recheck of counterexample in main thread: ' + core.bruteIsCounterexample(ce.x));
    }
    console.log(`VERDICT Q(${n},${k}) = ${verdict}   elapsed ${el()}`);
    process.exit(0);
  };
  try {
    const root = core.rootNode();
    if (threads <= 1) {
      const closed = core.solve(root, 0, null, 0);
      finish(closed ? 'TRUE (root closed: no counterexample exists)' : 'FALSE (explicit counterexample)', core.getCounterexample(), core.stats, ` memo=${core.memo.size}`);
    } else {
      const frontier = [];
      const closed = core.solve(root, 0, frontier, depth);
      if (!closed) finish('FALSE (explicit counterexample)', core.getCounterexample(), core.stats);
      console.log(`master: ${core.stats.nodes} nodes above the frontier, ${frontier.length} distinct frontier nodes at depth ${depth}  (${el()})`);
      if (frontier.length === 0) finish('TRUE (root closed: no counterexample exists)', null, core.stats);
      let next = 0, done = 0, failed = false;
      const cap = 2 ** capLog, KW = 48;
      const sharedBufs = { hdr: new SharedArrayBuffer(4 * cap), keys: new SharedArrayBuffer(2 * cap * KW), cnt: new SharedArrayBuffer(4), KW, cap };
      const sharedCnt = new Int32Array(sharedBufs.cnt);
      const timer = setInterval(() => { const tot = total(); console.log(`progress: ${done}/${frontier.length} frontier nodes closed, nodes=${tot.nodes} memoHits=${tot.memoHits} lp=${tot.lp} sharedMemo=${Atomics.load(sharedCnt, 0)} (${el()})`); }, 60000);
      const wstats = [], wmemo = [];
      const total = () => { const tot = {}; addStats(tot, core.stats); for (const s of wstats) if (s) addStats(tot, s); return tot; };
      const workers = [];
      const nW = Math.min(threads, frontier.length);
      const give = (wi) => {
        if (next >= frontier.length) return;
        const id = next++;
        workers[wi].postMessage({ type: 'task', id, task: frontier[id] });
      };
      for (let wi = 0; wi < nW; wi++) {
        const wk = new Worker(__filename, { workerData: { n, k, useSym, sharedBufs }, resourceLimits: { maxOldGenerationSizeMb: 6144 } });
        workers.push(wk);
        wk.on('message', (msg) => {
          if (failed) return;
          if (msg.type === 'error') { failed = true; console.log('WORKER ERROR on task ' + msg.id + ': ' + msg.error); console.log(`VERDICT Q(${n},${k}) = INCONCLUSIVE (internal error)   elapsed ${el()}`); process.exit(1); }
          wstats[wi] = msg.stats;
          if (msg.type === 'prog') return;
          wmemo[wi] = msg.memo; done++;
          if (!msg.closed) { failed = true; finish('FALSE (explicit counterexample)', msg.ce, total()); }
          if (done === frontier.length) {
            finish('TRUE (root closed: no counterexample exists)', null, total(), ` sharedMemo=${Atomics.load(sharedCnt, 0)} localMemoPerWorker=[${wmemo.join(',')}]`);
          }
          give(wi);
        });
        wk.on('error', (e) => { if (failed) return; failed = true; console.log('WORKER CRASH: ' + (e && e.stack || e)); console.log(`VERDICT Q(${n},${k}) = INCONCLUSIVE (worker crash)   elapsed ${el()}`); process.exit(1); });
        give(wi);
      }
    }
  } catch (e) {
    console.log(String(e && e.stack || e));
    console.log(`VERDICT Q(${n},${k}) = INCONCLUSIVE (internal error)   elapsed ${el()}`);
    process.exit(1);
  }
}
