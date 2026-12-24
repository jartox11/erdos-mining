#!/usr/bin/env node
/*
Erdos #979, k = 4: exhaustive census of sums of four fourth powers of primes (Node.js).

Third implementation, in another language, of the census done by enum4.py / enum4_mod.py:
for every integer n in [X0, X1) it enumerates ALL unordered quadruples of primes
p <= q <= r <= s with p^4 + q^4 + r^4 + s^4 = n and reports, per job (a block of
consecutive value windows), the number N of quadruples, the checksum T (sum of all sums
mod 2^64), the number c[m] and checksum S[m] of the integers with exactly m
representations, and the list of integers with at least 4 representations.
The output has the format of enum4.py, so aggregate.py and verify.py read it.

Method.  A quadruple i <= j <= k <= l (prime indices) = low pair (i, j) + high pair (k, l)
with j <= k.  ONE list of all pair sums sorted by value (with the larger index j of each
pair) is kept.  Every high pair (k, l) owns a cursor into that list; the low sums are
visited in increasing order, so the totals of a fixed high pair increase and each value
window [lo, lo + W) receives a contiguous stretch of the list, of which the entries with
j <= k are kept.  (No bands, no binary search per window: the cursor just moves on.)
Inside a window the offsets n - lo < 2^45 are bucketed by their high bits (counting
sort), and inside each bucket the multiplicities of the 32-bit low parts are counted
with a hash table (open addressing).

Exact arithmetic: sums are below 2^60 and are held as two limbs in base 2^30 and
compared limb by limb; the offset n - lo is computed in a double from limb differences.
Every offset that is kept is below W <= 2^44, hence exact.  The offset of the entry at
which a cursor leaves the window can exceed 2^53 and is then rounded, but it is only
compared with W (the comparison stays correct) and never stored.  Checksums are
accumulated in BigInt.

Usage:  node enum4.mjs X0 X1 OUT.jsonl [threads=4] [windowsPerJob=8] [stopAt=0]
(stopAt = 5: hand out no further jobs once some n with >= 5 representations is listed;
jobs are handed out in increasing order, so the covered range stays contiguous.)
Resumable: jobs already present in OUT.jsonl are skipped.
*/
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import fs from 'node:fs';

const B30 = 1073741824;
const TWO32 = 4294967296;
const INV32 = 1 / 4294967296;     // exact power of two: off * INV32 truncates to off >> 32
const M64 = (1n << 64n) - 1n;
const CAP = 160_000_000;         // capacity of a window (quadruples)
const TARGET = 1e8;              // aimed number of quadruples per window

function primesUpto(n) {
  const s = new Uint8Array(n + 1).fill(1); s[0] = 0; if (n >= 1) s[1] = 0;
  for (let i = 2; i * i <= n; i++) if (s[i]) for (let j = i * i; j <= n; j += i) s[j] = 0;
  const out = []; for (let i = 2; i <= n; i++) if (s[i]) out.push(i);
  return out;
}

function iroot4(X) {               // floor of the fourth root of the BigInt X
  let r = BigInt(Math.floor(Math.pow(Number(X), 0.25)));
  while (r ** 4n > X) r -= 1n;
  while ((r + 1n) ** 4n <= X) r += 1n;
  return Number(r);
}

function windowWidth(lo) {         // deterministic: a power of two depending only on lo
  const x = Math.max(Number(lo), 1e9);
  const dens = 1.45 * 0.0281 / Math.pow(Math.log(x) / 4 - 0.5, 4);
  let e = Math.floor(Math.log2(TARGET / dens));
  e = Math.max(30, Math.min(44, e));
  return 1n << BigInt(e);
}

function windowBounds(X0, X1) {
  const b = [X0];
  while (b[b.length - 1] < X1) {
    const lo = b[b.length - 1];
    let hi = lo + windowWidth(lo);
    if (hi > X1) hi = X1;
    b.push(hi);
  }
  return b;
}

// ------------------------------------------------------------------ worker
function buildTables(X1) {
  const P = iroot4(X1);
  const pr = primesUpto(P);
  const n = pr.length;
  if (n >= 65536) throw new Error('too many primes');
  const w = pr.map(p => BigInt(p) ** 4n);
  if (4n * w[n - 1] >= (1n << 60n)) throw new Error('sums must stay below 2^60');
  const P2 = n * (n + 1) / 2;
  const sums = new BigUint64Array(P2);
  const jj = new Uint16Array(P2);
  let t = 0;
  for (let i = 0; i < n; i++) for (let j = i; j < n; j++) { sums[t] = w[i] + w[j]; jj[t] = j; t++; }
  const order = new Uint32Array(P2);
  for (let i = 0; i < P2; i++) order[i] = i;
  order.sort((a, b) => (sums[a] < sums[b] ? -1 : sums[a] > sums[b] ? 1 : a - b));
  const LS = new BigUint64Array(P2);       // sorted low sums (exact)
  const L3 = new Uint32Array(3 * P2);      // per low pair: high limb, low limb, larger index j
  for (let x = 0; x < P2; x++) {
    const s = sums[order[x]];
    LS[x] = s; L3[3 * x] = Number(s >> 30n); L3[3 * x + 1] = Number(s & 1073741823n); L3[3 * x + 2] = jj[order[x]];
  }
  const lowerBound = (v) => {              // first x with LS[x] >= v
    let a = 0, b = P2;
    while (a < b) { const m = (a + b) >>> 1; if (LS[m] < v) a = m + 1; else b = m; }
    return a;
  };
  const endIdx = new Uint32Array(n);       // number of low sums <= 2 w_k
  for (let k = 0; k < n; k++) endIdx[k] = lowerBound(2n * w[k] + 1n);
  const wH = new Float64Array(n), wL = new Float64Array(n);
  for (let k = 0; k < n; k++) { wH[k] = Number(w[k] >> 30n); wL[k] = Number(w[k] & 1073741823n); }
  const base = new Uint32Array(n);         // index of the high pair (k, k)
  for (let k = 0, s = 0; k < n; k++) { base[k] = s; s += n - k; }
  return { n, w, P2, LS, L3, endIdx, wH, wL, base, lowerBound };
}

// All quadruples with sum in [lo, lo + W): offsets (plus 2^52) are appended to tmp.
function genWindow(n, wH, wL, endIdx, base, cur, L3, loH, loL, hiH, hiL, W, tmp, bcount) {
  let cnt = 0;
  const limit = tmp.length - 20_000_000;
  for (let k = 0; k < n; k++) {
    const kH = wH[k], kL = wL[k], kEnd = endIdx[k], bk = base[k];
    {                                      // the smallest high sum with this k is 2 w_k
      let bL = kL + kL, bH = kH + kH; if (bL >= B30) { bL -= B30; bH += 1; }
      if (bH > hiH || (bH === hiH && bL >= hiL)) break;
    }
    for (let l = k; l < n; l++) {
      let bL = kL + wL[l], bH = kH + wH[l];
      if (bL >= B30) { bL -= B30; bH += 1; }
      if (bH > hiH || (bH === hiH && bL >= hiL)) break;       // b >= hi
      const h = bk + (l - k);
      let x = cur[h];
      if (x >= kEnd) continue;
      let tL = loL - bL, tH = loH - bH;                       // t = lo - b (may be negative)
      if (tL < 0) { tL += B30; tH -= 1; }
      while (x < kEnd) {
        const x3 = 3 * x;
        const off = (L3[x3] - tH) * B30 + (L3[x3 + 1] - tL);  // a + b - lo: exact if < 2^53; else rounded, and only compared with W
        if (off >= W) break;
        if (L3[x3 + 2] <= k) { tmp[cnt++] = off + 4503599627370496; bcount[((off * INV32) | 0) + 1]++; }
        x++;
      }
      cur[h] = x;
    }
    if (cnt > limit) throw new Error('window capacity exceeded');
  }
  return cnt;
}

// Multiplicities inside one bucket a[s..e) of 32-bit values, by open addressing in a
// table that fits in cache.  Returns the number of slots holding a value seen at least
// twice (their indices are written to MULTI); HSUM[0] receives the sum of all values.
const HBITS_MAX = 23;
const HKEY = new Uint32Array(1 << HBITS_MAX), HCNT = new Uint8Array(1 << HBITS_MAX);
const MULTI = new Int32Array(1 << 21), HSUM = new Float64Array(1);
function countBucket(a, s, e) {
  const len = e - s;
  let bits = 10;
  while ((1 << bits) < 4 * len) bits++;
  if (bits > HBITS_MAX) throw new Error('bucket too large');
  const mask = (1 << bits) - 1, shift = 32 - bits;
  HCNT.fill(0, 0, 1 << bits);
  let nm = 0, acc = 0;
  for (let i = s; i < e; i++) {
    const v = a[i];
    acc += v;
    let h = Math.imul(v, 0x9E3779B1) >>> shift;
    for (;;) {
      const c = HCNT[h];
      if (c === 0) { HKEY[h] = v; HCNT[h] = 1; break; }
      if (HKEY[h] === v) {
        if (c === 255) throw new Error('multiplicity overflow');
        HCNT[h] = c + 1;
        if (c === 1) MULTI[nm++] = h;
        break;
      }
      h = (h + 1) & mask;
    }
  }
  HSUM[0] = acc;                          // len < 2^21 values below 2^32: exact
  return nm;
}

const BUF = {};
function runJob(tab, bounds) {
  const { n, w, P2, L3, endIdx, wH, wL, base, lowerBound } = tab;
  const A = bounds[0], Bend = bounds[bounds.length - 1];
  if (!BUF.cur) BUF.cur = new Uint32Array(P2);
  const cur = BUF.cur;
  // cursors at the start of the job: first low sum >= A - b (limb comparisons, exact)
  const tInit = Date.now();
  for (let k = 0; k < n; k++) {
    const twoWk = 2n * w[k];
    for (let l = k; l < n; l++) {
      const b = w[k] + w[l];
      if (b >= Bend) break;
      const h = base[k] + (l - k);
      if (b >= A) cur[h] = 0;
      else if (A - b > twoWk) cur[h] = endIdx[k];
      else {
        const v = A - b, vH = Number(v >> 30n), vL = Number(v & 1073741823n);
        let lo2 = 0, hi2 = endIdx[k];
        while (lo2 < hi2) {
          const m = (lo2 + hi2) >>> 1, m3 = 3 * m;
          if (L3[m3] < vH || (L3[m3] === vH && L3[m3 + 1] < vL)) lo2 = m + 1; else hi2 = m;
        }
        cur[h] = lo2;
      }
    }
  }
  let msInit = Date.now() - tInit, msGen = 0, msSort = 0;
  if (!BUF.tmp) {                                    // allocated once per worker
    BUF.tmp = new Float64Array(CAP);                 // offsets + 2^52: mantissa = offset
    BUF.tmpU = new Uint32Array(BUF.tmp.buffer);      // [2i] = low 32 bits, [2i+1] & 0xFFFFF = high bits
    BUF.out = new Uint32Array(CAP);
  }
  const { tmp, tmpU, out } = BUF;
  const res = { lo: A.toString(), hi: Bend.toString(), N: 0, T: 0n, c: {}, S: {}, list: [], windows: bounds.length - 1 };
  for (let wi = 0; wi + 1 < bounds.length; wi++) {
    const lo = bounds[wi], hi = bounds[wi + 1];
    const W = Number(hi - lo);
    const nb = Math.ceil(W / TWO32);
    const bcount = new Uint32Array(nb + 1);
    const loH = Number(lo >> 30n), loL = Number(lo & 1073741823n);
    const hiH = Number(hi >> 30n), hiL = Number(hi & 1073741823n);
    const tGen = Date.now();
    const cnt = genWindow(n, wH, wL, endIdx, base, cur, L3, loH, loL, hiH, hiL, W, tmp, bcount);
    msGen += Date.now() - tGen;
    const tSort = Date.now();
    // counting sort by the high part of the offset
    for (let q = 0; q < nb; q++) bcount[q + 1] += bcount[q];
    const pos = bcount.slice(0, nb);
    for (let i = 0; i < cnt; i++) out[pos[tmpU[2 * i + 1] & 0xFFFFF]++] = tmpU[2 * i];
    let sumOff = 0n;
    for (let q = 0; q < nb; q++) {
      const s = bcount[q], e = bcount[q + 1];
      if (e === s) continue;
      const nm = countBucket(out, s, e);
      const len = e - s;
      const baseVal = lo + BigInt(q) * 4294967296n;
      for (let t = 0; t < nm; t++) {
        const m = HCNT[MULTI[t]];
        const nval = baseVal + BigInt(HKEY[MULTI[t]]);
        res.c[m] = (res.c[m] || 0) + 1;
        res.S[m] = ((res.S[m] || 0n) + nval) & M64;
        if (m >= 4) res.list.push([nval.toString(), m]);
      }
      const acc = HSUM[0];
      sumOff += BigInt(acc) + BigInt(q) * 4294967296n * BigInt(len);
    }
    msSort += Date.now() - tSort;
    res.N += cnt;
    res.T = (res.T + BigInt(cnt) * lo + sumOff) & M64;
  }
  // integers with exactly one representation
  let multi = 0, wsum = 0n;
  for (const m of Object.keys(res.c)) { multi += Number(m) * res.c[m]; wsum = (wsum + BigInt(m) * res.S[m]) & M64; }
  res.ms = [msInit, msGen, msSort];
  res.c[1] = res.N - multi;
  res.S[1] = (res.T - wsum) & M64;
  return res;
}

function toJSON(res, sec) {
  // numbers above 2^53 are written as bare JSON integers (Python reads them exactly)
  const c = Object.keys(res.c).map(m => `"${m}": ${res.c[m]}`).join(', ');
  const S = Object.keys(res.S).map(m => `"${m}": ${res.S[m].toString()}`).join(', ');
  const list = res.list.map(([v, m]) => `[${v}, ${m}]`).join(', ');
  return `{"lo": ${res.lo}, "hi": ${res.hi}, "N": ${res.N}, "T": ${res.T.toString()}, "c": {${c}}, "S": {${S}}, ` +
         `"list": [${list}], "windows": ${res.windows}, "sec": ${sec}, "ms": [${res.ms}]}`;
}

if (!isMainThread) {
  const tab = buildTables(BigInt(workerData.X1));
  parentPort.on('message', (msg) => {
    const t0 = Date.now();
    const res = runJob(tab, msg.bounds.map(BigInt));
    parentPort.postMessage({ id: msg.id, line: toJSON(res, ((Date.now() - t0) / 1000).toFixed(1)), five: res.list.filter(x => x[1] >= 5), maxm: res.list.reduce((a, x) => Math.max(a, x[1]), 0), lo: res.lo, hi: res.hi, N: res.N });
  });
  parentPort.postMessage({ ready: true });
} else {
  const X0 = BigInt(process.argv[2]), X1 = BigInt(process.argv[3]);
  const outFile = process.argv[4];
  const threads = parseInt(process.argv[5] || '4', 10);
  const perJob = parseInt(process.argv[6] || '8', 10);
  const stopAt = parseInt(process.argv[7] || '0', 10);   // stop after a job lists an n with >= stopAt representations
  const b = windowBounds(X0, X1);
  const done = new Set();
  if (fs.existsSync(outFile)) {
    for (const line of fs.readFileSync(outFile, 'utf8').split('\n')) {
      const m = line.match(/^\{"lo": (\d+),/); if (m) done.add(m[1]);
    }
  }
  const jobs = [];
  for (let i = 0; i + 1 < b.length; i += perJob) {
    const bb = b.slice(i, Math.min(i + perJob + 1, b.length));
    if (!done.has(bb[0].toString())) jobs.push(bb.map(String));
  }
  console.log(`${b.length - 1} windows, ${jobs.length} jobs to do, ${threads} threads`);
  const t0 = Date.now();
  let next = 0, finished = 0, alive = 0, stop = false;
  const fd = fs.openSync(outFile, 'a');
  for (let t = 0; t < Math.min(threads, jobs.length); t++) {
    const wk = new Worker(new URL(import.meta.url), { workerData: { X1: X1.toString() } });
    alive++;
    const give = () => {
      if (next < jobs.length && !stop) { wk.postMessage({ id: next, bounds: jobs[next] }); next++; }
      else { wk.terminate(); alive--; if (alive === 0) fs.closeSync(fd); }
    };
    wk.on('message', (msg) => {
      if (!msg.ready) {
        fs.writeSync(fd, msg.line + '\n');
        finished++;
        if (stopAt && msg.maxm >= stopAt) stop = true;       // jobs already handed out still finish
        if (msg.five.length || finished % 10 === 0)
          console.log(`[${((Date.now() - t0) / 1000).toFixed(0)}s] ${finished}/${jobs.length} hi=${Number(msg.hi).toExponential(4)} N=${msg.N} FIVE=${JSON.stringify(msg.five)}`);
      }
      give();
    });
    wk.on('error', (e) => { console.error('worker error', e); process.exit(1); });
  }
}
