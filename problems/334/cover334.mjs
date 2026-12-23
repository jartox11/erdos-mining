// Erdős #334 — G(y) = least n >= 2 that is not a sum of two positive y-smooth integers (OEIS A062241).
//
// For each stage (y, lo, hi) the program decides, for EVERY n in [lo, hi], whether n = s + t with s, t >= 1 both
// y-smooth, and lists the n that are not.  The stage ends are the least negative pseudosquares (OEIS A045535), which
// are only used as predictions of where the next non-representable n is: the list of failures is an output.
//
// Method (WRITEUP sections 2 and 3):
//   * n < 2^26: literal test of every n against a byte map of the y-smooth numbers.
//   * n >= 2^26: blocks of 2^24 integers.  Only odd n are looked at (an even n is twice a smaller n, Lemma B).
//     Bit pass: for every y-smooth s in (base - D, base + 2^24) the bit pattern of the y-smooth t < D of the other
//     parity is OR-ed, shifted by s, into the block's bitmap.  A zero bit is an odd n with no representation
//     n = s + t with 1 <= t < D.  For each of those that has no prime factor <= y (Lemma B again) the y-smooth
//     numbers s <= n - D are walked downwards and t = n - s is looked up in a bit table of the y-smooth numbers
//     below 2^28; the first hit is t_min(n), the least t >= 1 with t and n - t both y-smooth.  If the walk leaves the
//     table, an exhaustive search over all y-smooth t <= n/2 (trial division of n - t) decides.
//   * y-smooth numbers of a window [A, B) are produced as products l*m, l running over the sorted smooth numbers on
//     the primes <= 23 and m over the sorted smooth numbers on the primes in (23, y].
// All integers are below 2^53, so the double arithmetic is exact.
// The OR of a shifted pattern is done by a 60-byte WebAssembly function (128 bits per step); with E334_JS=1 the same
// OR is done by a plain JavaScript loop on the same memory (slower, same output; used as a cross-check).
//
// usage:
//   node cover334.mjs run <ymax> [workers=3] [results folder=results] [progress folder]
//   node cover334.mjs bench <y> <lo> <len>           (one thread, timing only)
//   node cover334.mjs direct <y> <n>                 (exhaustive search for one n)
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const DBITS = Number(process.env.E334_DBITS || 20);
export const D = 2 ** DBITS;            // the bit pass covers 1 <= t < D
export const BLOCK = 2 ** 24;           // integers per bitmap
export const SBLOCK = 2 ** 26;          // one line of statistics per SBLOCK integers (superblock = floor(n / 2^26))
export const CHUNK = 2 ** 30;           // integers per worker task
export const TBL = 2 ** 28;             // the walk looks t up in a table of the smooth numbers below TBL
export const N0 = 2 ** 26;              // below N0 every n is tested literally
export const RECT = Number(process.env.E334_RECT || 2 ** 24);   // n with t_min >= RECT are listed one by one
const SPLIT = 23;
const USE_JS = process.env.E334_JS === '1';

// ---- the OR kernel: or(dst, src, steps, sh) does, for 128-bit steps, mem[dst..] |= pattern << sh  (0 <= sh < 64).
// The pattern must have 8 zero bytes before it and 24 after it; steps = (64-bit words of the pattern) / 2 + 1.
function leb(n) { const o = []; do { let b = n & 0x7f; n >>>= 7; if (n) b |= 0x80; o.push(b); } while (n); return o; }
function section(id, body) { return [id, ...leb(body.length), ...body]; }
function orModule(pages) {
  const code = [
    0x41, 0x3f, 0x20, 0x03, 0x6b, 0x21, 0x04,                 // r = 63 - sh
    0x03, 0x40,                                               // loop
    0x20, 0x00,                                               //   dst (address of the store)
    0x20, 0x00, 0xfd, 0x00, 0x00, 0x00,                       //   v128.load(dst)
    0x20, 0x01, 0xfd, 0x00, 0x00, 0x00, 0x20, 0x03, 0xfd, 0xcb, 0x01, 0xfd, 0x50,   // | (v128.load(src) << sh), per 64-bit lane
    0x20, 0x01, 0x41, 0x08, 0x6b, 0xfd, 0x00, 0x00, 0x00,     //   v128.load(src - 8): the previous 64-bit word of each lane
    0x41, 0x01, 0xfd, 0xcd, 0x01, 0x20, 0x04, 0xfd, 0xcd, 0x01, 0xfd, 0x50,          // | ((.. >>> 1) >>> r): the carried bits
    0xfd, 0x0b, 0x00, 0x00,                                   //   v128.store
    0x20, 0x00, 0x41, 0x10, 0x6a, 0x21, 0x00,                 //   dst += 16
    0x20, 0x01, 0x41, 0x10, 0x6a, 0x21, 0x01,                 //   src += 16
    0x20, 0x02, 0x41, 0x01, 0x6b, 0x22, 0x02, 0x0d, 0x00,     //   if (--steps) continue
    0x0b, 0x0b];
  const body = [0x01, 0x01, 0x7f, ...code];                   // one local of type i32
  const bytes = [0x00, 0x61, 0x73, 0x6d, 0x01, 0x00, 0x00, 0x00,
    ...section(1, [0x01, 0x60, 0x04, 0x7f, 0x7f, 0x7f, 0x7f, 0x00]),              // type (i32, i32, i32, i32) -> ()
    ...section(2, [0x01, 0x01, 0x65, 0x01, 0x6d, 0x02, 0x00, ...leb(pages)]),     // import memory "e"."m"
    ...section(3, [0x01, 0x00]),
    ...section(7, [0x01, 0x02, 0x6f, 0x72, 0x00, 0x00]),                          // export "or"
    ...section(10, [0x01, ...leb(body.length), ...body])];
  const memory = new WebAssembly.Memory({ initial: pages });
  const inst = new WebAssembly.Instance(new WebAssembly.Module(new Uint8Array(bytes)), { e: { m: memory } });
  return { or: inst.exports.or, memory };
}

// (y, G(y)) as predicted by the negative pseudosquares; y = least prime with that value, ymax = largest.
export const STAGES = [
  [2, 2, 7], [3, 3, 23], [5, 5, 71], [7, 7, 311], [11, 11, 479], [13, 13, 1559], [17, 17, 5711], [19, 19, 10559],
  [23, 23, 18191], [29, 29, 31391], [31, 31, 118271], [37, 41, 366791], [43, 53, 2155919], [59, 61, 6077111],
  [67, 67, 98538359], [71, 71, 120293879], [73, 79, 131486759], [83, 83, 508095719], [89, 109, 2570169839],
  [113, 127, 328878692999], [131, 131, 513928659191], [137, 137, 844276851239], [139, 139, 1043702750999],
  [149, 149, 4306732833311], [151, 151, 8402847753431],
];

export function primesUpTo(y) {
  const ps = [];
  for (let i = 2; i <= y; i++) { let ok = true; for (let d = 2; d * d <= i; d++) if (i % d === 0) { ok = false; break; } if (ok) ps.push(i); }
  return ps;
}

// all integers <= limit whose prime factors lie in `primes` (ascending), unsorted
export function smoothList(limit, primes) {
  let cap = 1 << 16, out = new Float64Array(cap), n = 0;
  const rec = (m, i) => {
    if (n === cap) { cap *= 2; const o2 = new Float64Array(cap); o2.set(out); out = o2; }
    out[n++] = m;
    for (let j = i; j < primes.length; j++) { const v = m * primes[j]; if (v > limit) break; rec(v, j); }
  };
  rec(1, 0);
  return out.slice(0, n);
}

function isSmooth(x, primes) {
  for (let i = 0; i < primes.length; i++) {
    const p = primes[i];
    let q = Math.floor(x / p);
    while (q * p === x) { x = q; q = Math.floor(x / p); }
    if (x === 1) return true;
  }
  return x === 1;
}

// least t >= 1 with t and n - t both smooth, by enumeration of ALL smooth t <= n/2; 0 if there is none
export function exhaustive(n, primes) {
  const lim = Math.floor(n / 2);
  let best = 0, visited = 0;
  const rec = (m, i) => {
    visited++;
    if ((best === 0 || m < best) && isSmooth(n - m, primes)) best = m;
    for (let j = i; j < primes.length; j++) { const v = m * primes[j]; if (v > lim) break; rec(v, j); }
  };
  rec(1, 0);
  exhaustive.visited = visited;
  return best;
}

function lowerBound(a, x) { let lo = 0, hi = a.length; while (lo < hi) { const mid = (lo + hi) >>> 1; if (a[mid] < x) lo = mid + 1; else hi = mid; } return lo; }

let ctx = null;
function context(y, gmax) {
  if (ctx && ctx.y === y && ctx.gmax >= gmax) return ctx;
  const primes = primesUpTo(y);
  const tbl = new Uint32Array(TBL / 32);
  const small = smoothList(TBL - 1, primes);
  for (let i = 0; i < small.length; i++) { const v = small[i]; tbl[v >>> 5] |= (1 << (v & 31)); }
  // memory: [pattern for odd t][pattern for even t][bitmap of the block], with zero guards around each
  const PW64 = D / 128, CW64 = BLOCK / 128;        // 64-bit words of a pattern (D/2 bits) and of a block (BLOCK/2 bits)
  const aPo = 64, aPe = aPo + PW64 * 8 + 64, aC = aPe + PW64 * 8 + 64 + (PW64 + 4) * 8;
  const total = aC + (CW64 + PW64 + 8) * 8;
  const { or, memory } = orModule(Math.ceil(total / 65536));
  const u32 = new Uint32Array(memory.buffer);
  for (let tau = 0; tau < D / 2; tau++) {
    const o = 2 * tau + 1, e = 2 * tau;             // bit tau of the odd pattern: t = 2 tau + 1; of the even pattern: t = 2 tau
    if ((tbl[o >>> 5] >>> (o & 31)) & 1) u32[aPo / 4 + (tau >>> 5)] |= (1 << (tau & 31));
    if (e > 0 && ((tbl[e >>> 5] >>> (e & 31)) & 1)) u32[aPe / 4 + (tau >>> 5)] |= (1 << (tau & 31));
  }
  const L = smoothList(gmax, primes.filter(p => p <= SPLIT)).sort();
  const big = primes.filter(p => p > SPLIT);
  const M2 = (big.length ? smoothList(gmax, big) : Float64Array.of(1)).sort();
  ctx = { y, gmax, primes, odd: primes.filter(p => p > 2), tbl, or, u32, aPo, aPe, aC, PW64, CW64, L, M2 };
  return ctx;
}

// sorted y-smooth numbers v with A <= v < B
function genSmooth(c, A, B) {
  const { L, M2 } = c;
  let cap = 1 << 16, out = new Float64Array(cap), n = 0, i = L.length;
  for (let k = 0; k < M2.length; k++) {
    const m = M2[k];
    if (m >= B) break;
    while (i > 0 && L[i - 1] * m >= A) i--;
    for (let j = i; j < L.length; j++) {
      const v = L[j] * m;
      if (v >= B) break;
      if (n === cap) { cap *= 2; const o2 = new Float64Array(cap); o2.set(out); out = o2; }
      out[n++] = v;
    }
  }
  return out.slice(0, n).sort();
}

// one task: all n in [lo, hiEx) that lie in chunk number c
export function runChunk(task) {
  const { y, c, lo, hiEx, gmax } = task;
  const cx = context(y, gmax);
  const { primes, odd, tbl, or, u32, aPo, aPe, aC, PW64, CW64 } = cx;
  const cLo = Math.max(c * CHUNK, lo), cHi = Math.min((c + 1) * CHUNK, hiEx);
  const S = genSmooth(cx, Math.max(1, cLo - TBL), cHi);
  const cFrom = aC / 4 - (PW64 + 4) * 2, cTo = aC / 4 + (CW64 + PW64 + 8) * 2;   // bitmap with its guards, in 32-bit words
  const steps = PW64 / 2 + 1, PW32 = PW64 * 2, c32 = aC / 4;
  const stats = [], nonrep = [], records = [];
  let fallbacks = 0, ors = 0, cur = null;
  for (let b = Math.floor(cLo / BLOCK); b * BLOCK < cHi; b++) {
    const base = b * BLOCK, nlo = Math.max(base, cLo), nhi = Math.min(base + BLOCK, cHi);
    u32.fill(0, cFrom, cTo);
    // ---- bit pass
    const sEnd = base + BLOCK;
    for (let si = lowerBound(S, base - D + 1); si < S.length; si++) {
      const s = S[si];
      if (s >= sEnd) break;
      const o = s - base;                               // -D < o < BLOCK, same parity as s
      const aP = (o & 1) ? aPe : aPo;                   // odd s takes even t, even s takes odd t
      const off = (o & 1) ? (o - 1) >> 1 : o >> 1;      // bit index of n = s + t is off + tau
      if (!USE_JS) or(aC + (off >> 6) * 8, aP, steps, off & 63);
      else {
        const sh = off & 31, w = c32 + (off >> 5), p = aP / 4;
        if (sh === 0) { for (let k = 0; k < PW32; k++) u32[w + k] |= u32[p + k]; }
        else {
          const r = 32 - sh; let prev = 0;
          for (let k = 0; k < PW32; k++) { const x = u32[p + k]; u32[w + k] |= (x << sh) | prev; prev = x >>> r; }
          u32[w + PW32] |= prev;
        }
      }
      ors++;
    }
    // ---- zero bits
    const sb = Math.floor(base / SBLOCK);
    if (!cur || cur[0] !== sb) { cur = [sb, 0, 0, 0, 0, 0]; stats.push(cur); }
    let U = 0, H = 0, sumT = 0, maxT = cur[4], argn = cur[5];
    let wp = lowerBound(S, nlo - D + 1) - 1;            // S[wp] <= nlo - D
    const wlo = ((nlo - base) / 2) >>> 5, whi = ((nhi - 1 - base) / 2) >>> 5;
    for (let wi = wlo; wi <= whi; wi++) {
      let x = ~u32[c32 + wi];
      while (x !== 0) {
        const low = x & -x; x ^= low;
        const n = base + 2 * (wi * 32 + (31 - Math.clz32(low))) + 1;
        if (n < nlo || n >= nhi) continue;
        U++;
        let rough = true;
        for (let i = 0; i < odd.length; i++) { const p = odd[i]; if (Math.floor(n / p) * p === n) { rough = false; break; } }
        if (!rough) continue;
        while (wp + 1 < S.length && S[wp + 1] <= n - D) wp++;
        let t = 0;
        for (let k = wp; k >= 0; k--) {
          const g = n - S[k];
          if (g >= TBL) break;
          if ((tbl[g >>> 5] >>> (g & 31)) & 1) { t = g; break; }
        }
        if (t === 0) {
          fallbacks++;
          t = exhaustive(n, primes);
          if (t === 0) { nonrep.push(n); continue; }
        }
        if (t < D) throw new Error(`bit pass missed n=${n} t=${t} y=${y}`);
        H++; sumT += t;
        if (t > maxT) { maxT = t; argn = n; }
        if (t >= RECT) records.push([n, t]);
      }
    }
    cur[1] += U; cur[2] += H; cur[3] += sumT; cur[4] = maxT; cur[5] = argn;
  }
  return { y, c, cLo, cHi, smooth: S.length, ors, fallbacks, stats, nonrep, records };
}

// literal test of every n in [lo, hi] (hi < N0)
function simpleStage(y, lo, hi) {
  const primes = primesUpTo(y);
  const sm = smoothList(hi, primes).sort();
  const bm = new Uint8Array(hi + 1);
  for (let i = 0; i < sm.length; i++) bm[sm[i]] = 1;
  const nonrep = []; let maxT = 0, argn = 0;
  for (let n = lo; n <= hi; n++) {
    let t = 0;
    for (let i = 0; i < sm.length; i++) { const a = sm[i]; if (2 * a > n) break; if (bm[n - a]) { t = a; break; } }
    if (t === 0) nonrep.push(n); else if (t > maxT) { maxT = t; argn = n; }
  }
  return { y, lo, hi, smooth: sm.length, nonrep, maxT, argn };
}

if (!isMainThread) {
  parentPort.on('message', (t) => {
    if (t.type === 'chunk') parentPort.postMessage({ type: 'chunk', key: t.key, res: runChunk(t) });
    else if (t.type === 'direct') {
      const tm = exhaustive(t.n, primesUpTo(t.y));
      parentPort.postMessage({ type: 'direct', key: t.key, res: { y: t.y, n: t.n, t: tm, visited: exhaustive.visited } });
    }
  });
} else if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const mode = process.argv[2];
  if (mode === 'bench') {
    const y = Number(process.argv[3]), lo = Number(process.argv[4]), len = Number(process.argv[5]);
    let t0 = Date.now();
    context(y, lo + len + 1);
    console.log(`context y=${y}: L=${ctx.L.length} M2=${ctx.M2.length} ms=${Date.now() - t0}`);
    t0 = Date.now();
    let U = 0, H = 0, maxT = 0, argn = 0, sm = 0, ors = 0, fb = 0, nonrep = [], recs = 0;
    for (let c = Math.floor(lo / CHUNK); c * CHUNK < lo + len; c++) {
      const r = runChunk({ y, c, lo, hiEx: lo + len, gmax: lo + len + 1 });
      sm += r.smooth; ors += r.ors; fb += r.fallbacks; nonrep = nonrep.concat(r.nonrep); recs += r.records.length;
      for (const s of r.stats) { U += s[1]; H += s[2]; if (s[4] > maxT) { maxT = s[4]; argn = s[5]; } }
    }
    const ms = Date.now() - t0;
    console.log(`y=${y} [${lo}, ${lo + len}) D=2^${DBITS}${USE_JS ? ' (JS kernel)' : ''}: smooth_listed=${sm} ors=${ors} uncovered_odd=${U} hard_rough=${H} maxT=${maxT} at n=${argn} records=${recs} fallbacks=${fb} nonrep=${JSON.stringify(nonrep)} ms=${ms} ns/int=${(ms * 1e6 / len).toFixed(2)}`);
  } else if (mode === 'selftest') {
    // every odd n of [lo, lo+len): t_min by a plain walk from the nearest smooth number below n, no bit pass;
    // compared with what runChunk reports (U, H, sumT, maxT) for the same range.
    const y = Number(process.argv[3]), lo = Number(process.argv[4]), len = Number(process.argv[5]);
    const cx = context(y, lo + len + 1);
    const S = genSmooth(cx, Math.max(1, lo - TBL), lo + len);
    let U = 0, H = 0, sumT = 0, maxT = 0, argn = 0, k0 = 0;
    for (let n = lo + (lo % 2 === 0 ? 1 : 0); n < lo + len; n += 2) {
      while (k0 + 1 < S.length && S[k0 + 1] < n) k0++;
      let t = 0;
      for (let k = k0; k >= 0; k--) { const g = n - S[k]; if (g >= TBL) break; if ((cx.tbl[g >>> 5] >>> (g & 31)) & 1) { t = g; break; } }
      if (t === 0) t = exhaustive(n, cx.primes);
      if (t !== 0 && t < D) continue;
      U++;
      if (cx.odd.some(p => n % p === 0)) continue;
      if (t === 0) { console.log('non-representable', n); continue; }
      H++; sumT += t; if (t > maxT) { maxT = t; argn = n; }
    }
    let U2 = 0, H2 = 0, sum2 = 0, max2 = 0, arg2 = 0;
    for (let c = Math.floor(lo / CHUNK); c * CHUNK < lo + len; c++) {
      const r = runChunk({ y, c, lo, hiEx: lo + len, gmax: lo + len + 1 });
      for (const q of r.stats) { U2 += q[1]; H2 += q[2]; sum2 += q[3]; if (q[4] > max2) { max2 = q[4]; arg2 = q[5]; } }
    }
    const same = U === U2 && H === H2 && sumT === sum2 && maxT === max2 && argn === arg2;
    console.log(`selftest y=${y} [${lo}, ${lo + len}) D=2^${DBITS}: plain walk U=${U} H=${H} sumT=${sumT} maxT=${maxT} argn=${argn}; bit pass U=${U2} H=${H2} sumT=${sum2} maxT=${max2} argn=${arg2}; ${same ? 'AGREE' : 'DISAGREE'}`);
  } else if (mode === 'direct') {
    const y = Number(process.argv[3]), n = Number(process.argv[4]);
    const t0 = Date.now(); const t = exhaustive(n, primesUpTo(y));
    console.log(`y=${y} n=${n}: least t = ${t} (0 = not a sum of two ${y}-smooth numbers); smooth t <= n/2 visited: ${exhaustive.visited}; ms=${Date.now() - t0}`);
  } else if (mode === 'run') {
    const YMAX = Number(process.argv[3]);
    const NW = Number(process.argv[4] || 3);
    const here = path.dirname(fileURLToPath(import.meta.url));
    const dir = path.resolve(here, process.argv[5] || 'results');
    const pdir = path.resolve(process.argv[6] || dir);
    fs.mkdirSync(dir, { recursive: true }); fs.mkdirSync(pdir, { recursive: true });
    const tag = `y${YMAX}`;
    const progf = path.join(pdir, 'progress.jsonl'), logf = path.join(dir, `run_log_${tag}.txt`);
    const log = (s) => { console.log(s); fs.appendFileSync(logf, s + '\n'); };
    const stages = STAGES.filter(s => s[0] <= YMAX);
    const gmax = stages[stages.length - 1][2] + 1;
    const T0 = Date.now();
    log(`# cover334 run ymax=${YMAX} workers=${NW} D=2^${DBITS} BLOCK=2^24 SBLOCK=2^26 CHUNK=2^30 TBL=2^28 N0=2^26 RECT=${RECT} kernel=${USE_JS ? 'js' : 'wasm'} node=${process.version} started=${new Date().toISOString()}`);

    const done = new Map();
    if (fs.existsSync(progf)) for (const line of fs.readFileSync(progf, 'utf8').split('\n')) if (line) { const r = JSON.parse(line); done.set(r.key, r.res); }
    if (done.size) log(`# resumed: ${done.size} finished tasks read from the progress file`);

    // ---- part 1: n < N0, literal
    const small = [];
    let prev = 2;
    for (const [y, , M] of stages) {
      const lo = prev, hi = Math.min(M, N0 - 1);
      if (lo <= hi) { const r = simpleStage(y, lo, hi); small.push(r); log(`literal  y=${y} n in [${lo}, ${hi}]: smooth=${r.smooth} max t_min=${r.maxT} at n=${r.argn} non-representable=${JSON.stringify(r.nonrep)}`); }
      prev = M;
    }
    // ---- part 2: tasks
    const tasks = [];
    prev = 2;
    for (const [y, ymax, M] of stages) {
      const lo = Math.max(prev, N0), hiEx = M + 1;
      if (lo < hiEx) for (let c = Math.floor(lo / CHUNK); c * CHUNK < hiEx; c++) tasks.push({ type: 'chunk', key: `c:${y}:${c}`, y, c, lo, hiEx, gmax });
      prev = M;
    }
    for (const [y, ymax, M] of stages) if (M >= N0) tasks.push({ type: 'direct', key: `d:${ymax}:${M}`, y: ymax, n: M });
    const todo = tasks.filter(t => !done.has(t.key));
    log(`# tasks: ${tasks.length} (${todo.length} to do)`);
    if (todo.length) await new Promise((resolve, reject) => {
      let next = 0, fin = 0, ints = 0, lastLog = Date.now();
      const workers = [];
      const feed = (wk) => { if (next < todo.length) wk.postMessage(todo[next++]); };
      for (let i = 0; i < Math.min(NW, todo.length); i++) {
        const wk = new Worker(fileURLToPath(import.meta.url));
        workers.push(wk);
        wk.on('error', reject);
        wk.on('message', (m) => {
          done.set(m.key, m.res);
          fs.appendFileSync(progf, JSON.stringify({ key: m.key, res: m.res }) + '\n');
          fin++;
          if (m.type === 'chunk') ints += m.res.cHi - m.res.cLo;
          if (m.type === 'direct' || m.res.nonrep.length || m.res.fallbacks) log(`  task ${m.key}: ${m.type === 'direct' ? `least t=${m.res.t}, smooth t visited=${m.res.visited}` : `fallbacks=${m.res.fallbacks} non-representable=${JSON.stringify(m.res.nonrep)}`}`);
          if (Date.now() - lastLog > 60000 || fin === todo.length) { lastLog = Date.now(); console.log(`  ${fin}/${todo.length} tasks, ${(ints / 1e9).toFixed(1)}e9 integers this session, ${((Date.now() - T0) / 1000).toFixed(0)} s`); }
          if (fin === todo.length) { for (const w of workers) w.terminate(); resolve(); } else feed(wk);
        });
        feed(wk);
      }
    });
    // ---- output
    const blocks = [`# y superblock U H sumT maxT argn   (superblock = floor(n / 2^26); D = 2^${DBITS}; U = odd n of the superblock and stage with no representation with t < D;`,
      `# H = how many of them have no prime factor <= y; sumT = sum of t_min over those H; maxT = largest t_min, at n = argn)`];
    const recs = ['# y n t_min   (every n >= 2^26 without prime factors <= y whose t_min is >= ' + RECT + ')'];
    const table = ['# y  G(y)  [non-representable n found in the stage]  direct exhaustive check with the largest y of the group'];
    let totU = 0, totH = 0, totS = 0, totOr = 0, totFb = 0;
    prev = 2;
    for (const [y, ymax, M] of stages) {
      const nonrep = [];
      for (const r of small) if (r.y === y) nonrep.push(...r.nonrep);
      let gU = 0, gH = 0, gmaxT = 0, gargn = 0, ints = 0;
      for (const t of tasks) if (t.type === 'chunk' && t.y === y) {
        const r = done.get(t.key);
        nonrep.push(...r.nonrep);
        for (const s of r.stats) { blocks.push(`${y} ${s.join(' ')}`); gU += s[1]; gH += s[2]; if (s[4] > gmaxT) { gmaxT = s[4]; gargn = s[5]; } }
        for (const q of r.records) recs.push(`${y} ${q[0]} ${q[1]}`);
        totS += r.smooth; totOr += r.ors; totFb += r.fallbacks; ints += r.cHi - r.cLo;
      }
      totU += gU; totH += gH;
      nonrep.sort((a, b) => a - b);
      const d = done.get(`d:${ymax}:${M}`);
      const dtxt = d ? `direct y=${ymax}: ${d.t === 0 ? 'no representation' : 'REPRESENTABLE t=' + d.t} (${d.visited} smooth t <= n/2 tried)` : 'direct: literal part';
      const ok = nonrep.length === 1 && nonrep[0] === M && (!d || d.t === 0);
      log(`stage y=${y}..${ymax} n in [${prev}, ${M}]: bit part ${ints} integers, U=${gU} H=${gH} max t_min=${gmaxT} at n=${gargn}; non-representable: ${JSON.stringify(nonrep)}; ${dtxt}; ${ok ? 'OK G=' + M : 'UNEXPECTED'}`);
      for (const p of primesUpTo(ymax)) if (p >= y) table.push(`${p} ${ok ? M : '?'} ${JSON.stringify(nonrep)} ${dtxt}`);
      prev = M;
    }
    log(`# totals: uncovered odd U=${totU}, hard rough H=${totH}, smooth numbers listed=${totS}, pattern ORs=${totOr}, exhaustive fallbacks=${totFb}`);
    fs.writeFileSync(path.join(dir, `blocks_${tag}.txt`), blocks.join('\n') + '\n');
    fs.writeFileSync(path.join(dir, `records_${tag}.txt`), recs.join('\n') + '\n');
    fs.writeFileSync(path.join(dir, `table_${tag}.txt`), table.join('\n') + '\n');
    log(`# finished ${new Date().toISOString()}, ${((Date.now() - T0) / 1000).toFixed(0)} s in this session`);
  } else {
    console.log('usage: node cover334.mjs run <ymax> [workers] [results folder] [progress folder] | bench <y> <lo> <len> | direct <y> <n>');
  }
}
