// Erdős #475 (Graham's sequencing question) — exhaustive check for one prime p.
//
// Claim checked: for EVERY nonempty A ⊆ F_p \ {0} there is an ordering a_1..a_t of A
// whose partial sums a_1, a_1+a_2, ..., a_1+...+a_t are pairwise distinct (mod p).
//
// Reduction: if A works then cA works for any c ≠ 0 (multiply the ordering by c).
// Every nonempty A has a scaling containing 1, so it suffices to check all A with 1 ∈ A:
// 2^(p-2) sets.  We check ALL sizes t = 1..p-1 (no reliance on known results).
//
// Each ordering found is re-verified by an independent routine (verifyOrdering) before
// the set is counted as done.  A set for which the complete search finds no ordering is
// reported as a COUNTEREXAMPLE and written to the output.
//
// Usage:  node search.mjs <p> [--sym] [--threads N] [--chunkbits B] [--forbid-zero] [--out file]
//   --sym          search one representative per multiplicative orbit (exact coverage count).
//   --forbid-zero  control mode: also forbid partial sum 0 (known to fail on zero-sum sets).

import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { fileURLToPath } from 'node:url';
import os from 'node:os';
import fs from 'node:fs';
import crypto from 'node:crypto';

const NODE_BUDGET = 2000;   // DFS nodes per randomized attempt
const RESTARTS = 400;       // randomized attempts before the complete (unbudgeted) search

// ---------- core search (shared by workers) ----------

function makeSolver(p, forbidZero) {
  const elems = new Int32Array(p);
  const order = new Int32Array(p);
  const used = new Uint8Array(p);
  const seen = new Uint8Array(p);
  let t = 0, nodes = 0, budget = 0;
  let rng = 0x9e3779b9 | 0;
  const rand = () => { rng ^= rng << 13; rng ^= rng >>> 17; rng ^= rng << 5; return rng >>> 0; };

  function dfs(depth, sum) {
    if (depth === t) return true;
    if (budget > 0 && ++nodes > budget) return false;
    const off = budget > 0 ? rand() % t : 0;
    for (let k = 0; k < t; k++) {
      const i = (k + off) % t;
      if (used[i]) continue;
      let s = sum + elems[i]; if (s >= p) s -= p;
      if (seen[s]) continue;
      used[i] = 1; seen[s] = 1; order[depth] = elems[i];
      if (dfs(depth + 1, s)) return true;
      used[i] = 0; seen[s] = 0;
      if (budget > 0 && nodes > budget) return false;
    }
    return false;
  }

  function reset() {
    for (let i = 0; i < t; i++) used[i] = 0;
    for (let s = 0; s < p; s++) seen[s] = 0;
    if (forbidZero) seen[0] = 1;
  }

  // returns 0 = found (order filled), 1 = proven impossible
  function solve(list, n) {
    t = n;
    for (let i = 0; i < n; i++) elems[i] = list[i];
    for (let r = 0; r < RESTARTS; r++) {
      // short attempts first; budget doubles every 8 restarts up to NODE_BUDGET
      reset(); nodes = 0; budget = Math.min(NODE_BUDGET, (2 * n + 8) * 2 ** (r >> 3));
      if (dfs(0, 0)) return 0;
    }
    reset(); budget = 0;                 // complete search: decides the case
    return dfs(0, 0) ? 0 : 1;
  }
  return { solve, order, stats: () => nodes };
}

// Independent check, written separately from the search on purpose.
function verifyOrdering(p, setList, n, ord, forbidZero) {
  const inSet = new Uint8Array(p), hit = new Uint8Array(p), sums = new Uint8Array(p);
  for (let i = 0; i < n; i++) inSet[setList[i]] = 1;
  let s = 0;
  for (let i = 0; i < n; i++) {
    const a = ord[i];
    if (a <= 0 || a >= p || !inSet[a] || hit[a]) return false;   // must be a permutation of A
    hit[a] = 1;
    s = (s + a) % p;
    if (sums[s]) return false;                                    // partial sums distinct
    if (forbidZero && s === 0) return false;
    sums[s] = 1;
  }
  return true;
}

// ---------- worker ----------

// Symmetry (option --sym): multiplying by c ≠ 0 preserves the property, so only one set per
// orbit {cA} needs a search.  Among the orbit members that contain 1 (these are a⁻¹A, a ∈ A)
// we search only the one with the smallest bitmask (bit e-1 ⇔ element e).  Coverage is
// accounted exactly: a canonical A with stabiliser S = {a ∈ A : a⁻¹A = A} stands for
// |A|/|S| distinct sets containing 1, and the run checks that these add up to 2^(p-2).
function makeScaleTables(p) {
  const nBytes = Math.ceil((p - 1) / 8);
  const T = [];                        // T[c][k*256 + byte] = bitmask (as Number) of c·(byte k)
  for (let c = 0; c < p; c++) {
    const tab = new Float64Array(nBytes * 256);
    if (c > 0) for (let k = 0; k < nBytes; k++) for (let b = 0; b < 256; b++) {
      let v = 0;
      for (let j = 0; j < 8; j++) if ((b >> j) & 1) {
        const e = k * 8 + j + 1;           // element encoded by this bit
        if (e < p) v += 2 ** (((c * e) % p) - 1);
      }
      tab[k * 256 + b] = v;
    }
    T.push(tab);
  }
  const inv = new Int32Array(p);
  for (let a = 1; a < p; a++) for (let b = 1; b < p; b++) if ((a * b) % p === 1) inv[a] = b;
  return { T, inv, nBytes };
}

function runChunk(p, chunkBits, chunk, forbidZero, sym) {
  // Elements 2..p-1 are encoded as bits 0..p-3.  Low `lowBits` bits vary inside the chunk.
  const free = p - 2;
  const lowBits = free - chunkBits;
  const highList = [];
  for (let b = 0; b < chunkBits; b++) if ((chunk >>> b) & 1) highList.push(2 + lowBits + b);
  const solver = makeSolver(p, forbidZero);
  const list = new Int32Array(p);
  const bySize = new Float64Array(p);   // sets containing 1 accounted for, by size
  const searched = new Float64Array(p); // sets actually searched, by size
  const counterexamples = [];
  let failW = 0;
  const st = sym ? makeScaleTables(p) : null;
  const bytes = new Int32Array(8);
  const lowCount = 2 ** lowBits;
  for (let low = 0; low < lowCount; low++) {
    let n = 0;
    list[n++] = 1;
    let m = low, e = 2;
    while (m) { if (m & 1) list[n++] = e; m >>>= 1; e++; }
    for (let j = 0; j < highList.length; j++) list[n++] = highList[j];
    let weight = 1;
    if (sym) {
      // bitmask of A as bytes (bit e-1 for element e), and as a Number
      for (let k = 0; k < st.nBytes; k++) bytes[k] = 0;
      for (let i = 0; i < n; i++) { const b = list[i] - 1; bytes[b >> 3] |= 1 << (b & 7); }
      let M = 0;
      for (let k = 0; k < st.nBytes; k++) M += bytes[k] * 2 ** (8 * k);
      let stab = 1, canonical = true;
      for (let i = 1; i < n; i++) {
        const tab = st.T[st.inv[list[i]]];
        let S = 0;
        for (let k = 0; k < st.nBytes; k++) S += tab[k * 256 + bytes[k]];
        if (S < M) { canonical = false; break; }
        if (S === M) stab++;
      }
      if (!canonical) continue;
      if (n % stab !== 0) throw new Error('stabiliser size does not divide |A|');
      weight = n / stab;
    }
    const r = solver.solve(list, n);
    if (r === 0) {
      if (!verifyOrdering(p, list, n, solver.order, forbidZero)) throw new Error('verifier rejected an ordering: ' + Array.from(list.slice(0, n)));
    } else {
      counterexamples.push(Array.from(list.slice(0, n)));
      failW += weight;
      if (counterexamples.length > 100000) throw new Error('too many failures');
    }
    bySize[n] += weight;
    searched[n]++;
  }
  return { bySize: Array.from(bySize), searched: Array.from(searched), counterexamples, failW };
}

if (!isMainThread) {
  const { p, chunkBits, forbidZero, sym } = workerData;
  parentPort.on('message', (chunk) => {
    if (chunk < 0) process.exit(0);
    parentPort.postMessage({ chunk, ...runChunk(p, chunkBits, chunk, forbidZero, sym) });
  });
} else {
  const args = process.argv.slice(2);
  const p = parseInt(args[0], 10);
  const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
  const threads = parseInt(opt('--threads', String(os.availableParallelism())), 10);
  const forbidZero = args.includes('--forbid-zero');
  const sym = args.includes('--sym');
  const free = p - 2;
  const chunkBits = parseInt(opt('--chunkbits', String(Math.max(0, free - 22))), 10);
  const outFile = opt('--out', null);
  const isPrime = n => { if (!Number.isInteger(n) || n < 2) return false; for (let d = 2; d * d <= n; d++) if (n % d === 0) return false; return true; };
  // p ≤ 53 keeps every bitmask below 2^53 (exact in a JS Number); the bit loops use >>> (32 bits),
  // so both the in-chunk part and the chunk index must stay within 30 bits.
  if (!isPrime(p) || p < 3 || p > 53) { console.error('p must be a prime, 3 ≤ p ≤ 53'); process.exit(2); }
  if (!Number.isInteger(chunkBits) || chunkBits < 0 || chunkBits > Math.min(free, 30) || free - chunkBits > 30) {
    console.error(`--chunkbits must satisfy 0 ≤ B ≤ 30 and ${free} − B ≤ 30`); process.exit(2);
  }

  const nChunks = 2 ** chunkBits;
  const total = new Float64Array(p);
  const searchedTot = new Float64Array(p);
  const counterexamples = [];
  let next = 0, done = 0, failW = 0;
  const t0 = Date.now();
  const self = fileURLToPath(import.meta.url);
  const nW = Math.min(threads, nChunks);
  console.log(`p=${p} sets=2^${free} chunks=${nChunks} threads=${nW} forbidZero=${forbidZero} sym=${sym}`);
  for (let w = 0; w < nW; w++) {
    const worker = new Worker(self, { workerData: { p, chunkBits, forbidZero, sym } });
    worker.on('message', (msg) => {
      msg.bySize.forEach((v, i) => { total[i] += v; });
      msg.searched.forEach((v, i) => { searchedTot[i] += v; });
      counterexamples.push(...msg.counterexamples);
      failW += msg.failW;
      done++;
      if (done % Math.max(1, Math.floor(nChunks / 50)) === 0 || done === nChunks) {
        const el = (Date.now() - t0) / 1000;
        console.log(`  ${done}/${nChunks} chunks  ${el.toFixed(0)} s  ETA ${(el / done * (nChunks - done)).toFixed(0)} s  failures=${counterexamples.length}`);
      }
      if (next < nChunks) worker.postMessage(next++); else worker.postMessage(-1);
      if (done === nChunks) finish();
    });
    worker.on('error', (e) => { console.error('WORKER ERROR', e); process.exit(1); });
    worker.on('exit', (code) => { if (code !== 0) { console.error('WORKER EXIT', code); process.exit(1); } });
    worker.postMessage(next++);
  }
  function finish() {
    const secs = (Date.now() - t0) / 1000;
    const checked = total.reduce((a, b) => a + b, 0);
    const searchedN = searchedTot.reduce((a, b) => a + b, 0);
    // Independent coverage checks: sizes must be binomial; in --sym mode the number of
    // representatives must equal the number of orbits of nonempty subsets (Burnside).
    const binom = (n, k) => { let r = 1n; for (let i = 0n; i < BigInt(k); i++) r = r * (BigInt(n) - i) / (i + 1n); return r; };
    const bySizeOk = Array.from(total).every((v, t) => t === 0 ? v === 0 : BigInt(v) === binom(p - 2, t - 1));
    const phi = n => { let r = n, m = n; for (let q = 2; q * q <= m; q++) if (m % q === 0) { while (m % q === 0) m /= q; r -= r / q; } if (m > 1) r -= r / m; return r; };
    let burn = 0n;
    for (let d = 1; d <= p - 1; d++) if ((p - 1) % d === 0) burn += BigInt(phi(d)) * 2n ** BigInt((p - 1) / d);
    const orbits = burn / BigInt(p - 1) - 1n;
    const orbitsOk = !sym || BigInt(searchedN) === orbits;
    const res = {
      problem: 475, p, forbidZero, symmetry: sym, setsChecked: checked, expected: 2 ** free,
      setsSearched: searchedN, orbitsBurnside: Number(orbits), bySizeBinomialOk: bySizeOk, orbitCountOk: orbitsOk,
      bySize: Object.fromEntries(Array.from(total).map((v, i) => [i, v]).filter(([, v]) => v > 0)),
      failures: counterexamples.length, failingSetsContaining1: failW, counterexamples: counterexamples.slice(0, 50),
      seconds: secs, threads: nW, chunkBits, node: process.version, cpu: os.cpus()[0]?.model,
      scriptSha256: crypto.createHash('sha256').update(fs.readFileSync(self)).digest('hex'),
      date: new Date().toISOString(),
    };
    console.log(JSON.stringify({ ...res, counterexamples: res.counterexamples.slice(0, 5) }));
    if (checked !== 2 ** free) { console.error('COUNT MISMATCH'); process.exitCode = 3; }
    if (!bySizeOk || !orbitsOk) { console.error('COVERAGE CHECK FAILED'); process.exitCode = 3; }
    if (counterexamples.length > 0 && !forbidZero) { console.error('COUNTEREXAMPLES FOUND'); process.exitCode = 5; }
    if (outFile) fs.writeFileSync(outFile, JSON.stringify(res, null, 2));
  }
}
