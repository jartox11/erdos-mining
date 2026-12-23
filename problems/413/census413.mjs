// Erdős #413 — exact census of the barriers of omega and of Omega.
//
// n >= 1 is a barrier for f if m + f(m) <= n for every 0 <= m < n   (f(0) = 0).
//   omega(m) = number of distinct primes dividing m,  Omega(m) = number of prime factors with multiplicity.
//
// Method (WRITEUP section 4).  The range (LO, HI] is cut into blocks of BLK integers; a block (lo, hi] is
// processed by one worker, independently of all others, from the integers m in [lo - 64, hi] only (Lemma 2:
// omega(m) <= 11 and Omega(m) <= 39 below 2^40, so the maximum of m + f(m) over m < n is attained at m >= n - 40).
// Inside a block a segmented sieve adds, for every prime p <= sqrt(hi) and every power p^e <= hi dividing m,
// one packed word to V[m]:  bits 26..31 count the primes, bits 18..25 count the prime powers, bits 0..17 add
// round(256*log2 p).  The sum of the rounded logarithms tells whether m has one more prime factor above sqrt(hi)
// (Lemma 4; for m < 2^25 the product of the prime powers is kept exactly instead).
// Barriers are found by the local test, f(n - k) <= k for every k >= 1 (fast scan).  With full=1 the running
// maximum M(n) = max_{m<n} (m + f(m)) <= n is tested as well for every n, and the two tests must agree.
//
// usage: node census413.mjs <LO> <HI> [workers=3] [outdir=results/run] [BLK=1e9] [dump=0|1] [full=0|1]
//   LO and HI must be multiples of BLK.  Finished blocks are appended to <outdir>/blocks.jsonl and skipped on
//   restart.  With dump=1 the barriers themselves are written to <outdir>/list_omega_<lo>.txt and list_bigOmega_<lo>.txt
//   (names that differ by more than letter case), and with full=1 the full double-test scan is used.
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SUB = 1e6;              // sub-block of the table kept for spot checks
const SEGLOG = 17, SEG = 1 << SEGLOG;
const PRE = 64;               // look-back kept in front of every segment
const SC = 256;               // scale of the rounded logarithms
const MASK = (1 << 18) - 1;
const WHEELQ = [2, 4, 8, 3, 9, 5, 7, 11, 13];   // strides laid down by copying a periodic pattern
const WHEEL = WHEELQ.reduce((l, q) => l * q / ((x, y) => { while (y) [x, y] = [y, x % y]; return x; })(l, q), 1);
const EXACT_BELOW = 2 ** 25;  // segments starting below this use the exact-product path

function primesUpTo(R) {
  const comp = new Uint8Array(R + 1), out = [];
  for (let i = 2; i <= R; i++) {
    if (!comp[i]) { out.push(i); for (let j = i * i; j <= R; j += i) comp[j] = 1; }
  }
  return out;
}

// ---- hot loops, kept as small functions on 32-bit integers ----
function stridesSmall(V, len, Q, Inc, Off, n) {
  for (let k = 0; k < n; k++) {
    const q = Q[k], inc = Inc[k]; let j = Off[k];
    for (; j < len; j += q) V[j] += inc;
    Off[k] = j - len;
  }
}
function stridesLarge(V, len, Q, Inc, Off, n) {       // q >= SEG: at most one hit per segment
  for (let k = 0; k < n; k++) {
    let j = Off[k];
    if (j < len) { V[j] += Inc[k]; j += Q[k]; }
    Off[k] = j - len;
  }
}
// Positions are relative to the segment start a: word V[PRE + j] belongs to m = a + j.
// Cofactor lemma: m has one more prime factor (above sqrt(hi)) iff the sum of rounded logarithms is below thr.
//
// Fast scan (local test only).  n = a + j is a barrier of f iff f(n - k) <= k for every k >= 1; the first k that
// fails is the "level" of n (0 for a barrier).  If the sieve found two primes in n - 1 the level is 1 for both
// functions and nothing else is read.  lev[0..15] counts the omega levels and lev[16..63] the Omega levels, level 1
// excepted (it is obtained by subtraction).
function scanFast(V, len, jlo, thr, lev, bufw, bufW, st) {
  let nw = 0, nW = 0;
  for (let j = jlo; j < len; j++) {
    const pj = (PRE + j) | 0, v1 = V[pj - 1];
    if (v1 >= 134217728) continue;                    // two or more sieved primes in n - 1
    const c1 = (v1 & MASK) < thr ? 1 : 0;
    if ((v1 >>> 26) + c1 > 1) continue;               // omega(n - 1) >= 2
    let lw = 0;
    for (let k = 2; k <= 12; k++) {
      const v = V[pj - k];
      if ((v >>> 26) + ((v & MASK) < thr ? 1 : 0) > k) { lw = k; break; }
    }
    if (lw === 0) bufw[nw++] = j; else lev[lw]++;
    lev[14]++;                                        // n with omega(n - 1) <= 1
    if (((v1 >>> 18) & 255) + c1 > 1) continue;       // Omega(n - 1) >= 2
    let lW = 0;
    for (let k = 2; k <= 40; k++) {
      const v = V[pj - k];
      if (((v >>> 18) & 255) + ((v & MASK) < thr ? 1 : 0) > k) { lW = k; break; }
    }
    if (lW === 0) bufW[nW++] = j; else lev[16 + lW]++;
    lev[62]++;                                        // n with Omega(n - 1) <= 1
  }
  st[2] = nw; st[3] = nW;
}
// Full scan (double test, used for the control ranges): om, Om are decoded for every m, the running maxima
// Mw = max (m + omega(m)), MW = max (m + Omega(m)) over m < n are kept relative to a, and the answer of the running
// maximum is compared with the local test for every n.  exc*[e + 1] counts the n with excess M(n) - n = e.
function scanFull(V, om, Om, len, jlo, thr, st, levw, levW, excw, excW, bufw, bufW) {
  for (let j = 0; j < len; j++) {
    const v = V[PRE + j], c = (v & MASK) < thr ? 1 : 0;
    om[PRE + j] = (v >>> 26) + c; Om[PRE + j] = ((v >>> 18) & 255) + c;
  }
  let Mw = st[0] | 0, MW = st[1] | 0, nw = 0, nW = 0, mism = 0;
  for (let j = 0; j < len; j++) {
    const pj = (PRE + j) | 0;
    if (j >= jlo) {
      const bw = Mw <= j, bW = MW <= j;
      excw[Mw - j + 1]++; excW[MW - j + 1]++;
      let lw = 0, lW = 0;
      if (om[pj - 1] > 1) lw = 1;
      else { for (let k = 2; k <= 12; k++) if (om[pj - k] > k) { lw = k; break; } }
      if (Om[pj - 1] > 1) lW = 1;
      else { for (let k = 2; k <= 40; k++) if (Om[pj - k] > k) { lW = k; break; } }
      levw[lw]++; levW[lW]++;
      if (bw !== (lw === 0) || bW !== (lW === 0)) mism++;
      if (bw) bufw[nw++] = j;
      if (bW) bufW[nW++] = j;
    }
    const tw = (j + om[pj]) | 0, tW = (j + Om[pj]) | 0;
    if (tw > Mw) Mw = tw;
    if (tW > MW) MW = tW;
  }
  st[0] = Mw - len; st[1] = MW - len; st[2] = nw; st[3] = nW; st[4] += mism;
}

function processBlock(lo, hi, dump, full) {
  const R = Math.floor(Math.sqrt(hi)) + 1;
  const primes = primesUpTo(R).filter((p) => p * p <= hi);
  const start0 = Math.max(1, lo - PRE);
  const lg = (p) => Math.round(Math.log2(p) * SC);

  // strides: every prime p and every power q = p^e <= hi (e >= 2), with its packed increment
  const stQ = [], stInc = [], stP = [];
  for (const p of primes) {
    stQ.push(p); stInc.push(2 ** 26 + 2 ** 18 + lg(p)); stP.push(p);
    for (let q = p * p; q <= hi; q *= p) { stQ.push(q); stInc.push(2 ** 18 + lg(p)); stP.push(p); }
  }
  // wheel pattern: the strides in WHEELQ, whose least common multiple is WHEEL
  const inWheel = (q) => WHEELQ.includes(q);
  const pat = new Uint32Array(WHEEL + SEG);
  for (let i = 0; i < stQ.length; i++) {
    if (!inWheel(stQ[i])) continue;
    for (let j = 0; j < pat.length; j += stQ[i]) pat[j] += stInc[i];
  }
  const idx = [];
  for (let i = 0; i < stQ.length; i++) if (!inWheel(stQ[i])) idx.push(i);
  const smallI = idx.filter((i) => stQ[i] < SEG), largeI = idx.filter((i) => stQ[i] >= SEG);
  const sQ = Int32Array.from(smallI.map((i) => stQ[i])), sInc = Uint32Array.from(smallI.map((i) => stInc[i]));
  const sOff = Int32Array.from(smallI.map((i) => (stQ[i] - (start0 % stQ[i])) % stQ[i]));
  const lQ = Float64Array.from(largeI.map((i) => stQ[i])), lInc = Uint32Array.from(largeI.map((i) => stInc[i]));
  const lOff = Float64Array.from(largeI.map((i) => (stQ[i] - (start0 % stQ[i])) % stQ[i]));
  const nS = sQ.length, nL = lQ.length;

  const V = new Uint32Array(PRE + SEG), Vs = V.subarray(PRE);            // V[PRE + j]  <->  m = a + j
  const om = new Uint8Array(PRE + SEG), Om = new Uint8Array(PRE + SEG);
  const prod = new Float64Array(SEG);
  const bufw = new Int32Array(SEG), bufW = new Int32Array(SEG);

  const nsub = Math.round((hi - lo) / SUB);
  const subCw = new Int32Array(nsub), subSw = new Float64Array(nsub), subCW = new Int32Array(nsub), subSW = new Float64Array(nsub);
  const lev = new Int32Array(64);                                        // fast scan
  const levw = new Int32Array(16), levW = new Int32Array(48);           // full scan: first failing level
  const excw = new Int32Array(16), excW = new Int32Array(48);           // full scan: excess + 1
  let cw = 0, cW = 0, firstw = 0, lastw = 0, firstW = 0, lastW = 0, cwPrime = 0, cwSafe = 0;
  const powerBarriers = [];
  const dumpw = [], dumpW = [];
  // running maxima over m in [start0, n), relative to the segment start: a - 1 at the start, which is the value
  // m = 0 gives when a = 1 and is below every value that matters otherwise (64 integers are read before lo + 1)
  const st = new Int32Array([-1, -1, 0, 0, 0]);
  let tSieve = 0, tScan = 0, tScanOnly = 0;

  for (let a = start0; a <= hi; a += SEG) {
    const b = Math.min(hi, a + SEG - 1), len = b - a + 1;
    const tA = performance.now();
    // any thr in [1, MASK] decodes the words of the exact path; for the packed path see the cofactor lemma
    const thr = Math.max(1, Math.floor(Math.log2(a) * SC) - 2 * SC);
    if (a >= EXACT_BELOW) {
      const w0 = a % WHEEL;
      Vs.set(pat.subarray(w0, w0 + len));
      stridesSmall(Vs, len, sQ, sInc, sOff, nS);
      stridesLarge(Vs, len, lQ, lInc, lOff, nL);
    } else {
      // exact path: the product of the prime powers found is kept as an exact integer; the low 18 bits of the
      // word are then overwritten with 0 (one more prime factor) or MASK (none)
      Vs.fill(0, 0, len); prod.fill(1, 0, len);
      for (let i = 0; i < stQ.length; i++) {
        const q = stQ[i], inc = stInc[i], p = stP[i];
        if (q > b) continue;
        for (let j = (q - (a % q)) % q; j < len; j += q) { Vs[j] += inc; prod[j] *= p; }
      }
      for (let j = 0; j < len; j++) Vs[j] = ((Vs[j] >>> 18) << 18) + (prod[j] !== a + j ? 0 : MASK);
      // keep the stride offsets of the packed path in step
      for (let k = 0; k < nS; k++) { const q = sQ[k]; sOff[k] = (q - ((a + len) % q)) % q; }
      for (let k = 0; k < nL; k++) { const q = lQ[k]; lOff[k] = (q - ((a + len) % q)) % q; }
    }
    const tB = performance.now(); tSieve += tB - tA;
    const jlo = Math.max(0, lo + 1 - a) | 0;
    const tC = performance.now();
    if (full) scanFull(V, om, Om, len, jlo, thr, st, levw, levW, excw, excW, bufw, bufW);
    else if (jlo < len) scanFast(V, len, jlo, thr, lev, bufw, bufW, st);
    else { st[2] = 0; st[3] = 0; }
    tScanOnly += performance.now() - tC;
    const dec = (v) => ((v & MASK) < thr ? 1 : 0);
    for (let i = 0; i < st[2]; i++) {
      const j = bufw[i], n = a + j, v1 = V[PRE + j - 1], v2 = V[PRE + j - 2];
      cw++; if (!firstw) firstw = n; lastw = n;
      const s = Math.floor((n - 1 - lo) / SUB); subCw[s]++; subSw[s] += n - (lo + s * SUB);
      if (n > 2) {
        if (((v1 >>> 18) & 255) + dec(v1) === 1) {                       // n - 1 prime
          cwPrime++;
          if ((v2 >>> 26) + dec(v2) === 2 && ((v2 >>> 18) & 255) + dec(v2) === 2) cwSafe++;   // n - 2 = 2q
        } else powerBarriers.push(n);
      }
      if (dump) dumpw.push(n);
    }
    for (let i = 0; i < st[3]; i++) {
      const n = a + bufW[i];
      cW++; if (!firstW) firstW = n; lastW = n;
      const s = Math.floor((n - 1 - lo) / SUB); subCW[s]++; subSW[s] += n - (lo + s * SUB);
      if (dump) dumpW.push(n);
    }
    V.copyWithin(0, len, len + PRE);
    if (full) { om.copyWithin(0, len, len + PRE); Om.copyWithin(0, len, len + PRE); }
    tScan += performance.now() - tB;
  }
  const out = {
    lo, hi, full: full ? 1 : 0, tSieve: Math.round(tSieve) / 1000, tScan: Math.round(tScan) / 1000, tScanOnly: Math.round(tScanOnly) / 1000,
    cw, cW, firstw, lastw, firstW, lastW, cwPrime, cwSafe, powerBarriers, mismatch: st[4],
    subCw: Array.from(subCw), subSw: Array.from(subSw), subCW: Array.from(subCW), subSW: Array.from(subSW),
    dumpw, dumpW,
  };
  if (full) {
    out.levw = Array.from(levw); out.levW = Array.from(levW); out.excw = Array.from(excw); out.excW = Array.from(excW);
  } else {
    // level 1 by subtraction: the n with omega(n - 1) >= 2, resp. Omega(n - 1) >= 2
    const lw = Array.from(lev.subarray(0, 14)), lW = Array.from(lev.subarray(16, 62));
    lw[0] = cw; lW[0] = cW; lw[1] = (hi - lo) - lev[14]; lW[1] = (hi - lo) - lev[62];
    out.levw = lw; out.levW = lW;
  }
  return out;
}

if (!isMainThread) {
  parentPort.on('message', (t) => {
    const t0 = Date.now();
    const r = processBlock(t.lo, t.hi, t.dump, t.full);
    r.sec = (Date.now() - t0) / 1000;
    parentPort.postMessage(r);
  });
} else {
  const LO = Number(process.argv[2]), HI = Number(process.argv[3]);
  const NW = Number(process.argv[4] || 3);
  const here = path.dirname(fileURLToPath(import.meta.url));
  const outdir = path.resolve(here, process.argv[5] || 'results/run');
  const BLK = Number(process.argv[6] || 1e9);
  const dump = Number(process.argv[7] || 0) === 1;
  const full = Number(process.argv[8] || 0) === 1;
  if (!(HI > LO) || LO % BLK || HI % BLK || BLK % SUB || HI > 2 ** 40) throw new Error('bad range');
  fs.mkdirSync(outdir, { recursive: true });
  const file = path.join(outdir, 'blocks.jsonl');
  const done = new Set();
  if (fs.existsSync(file)) {
    for (const line of fs.readFileSync(file, 'utf8').split('\n')) if (line.trim()) done.add(JSON.parse(line).lo);
  }
  const tasks = [];
  for (let lo = LO; lo < HI; lo += BLK) if (!done.has(lo)) tasks.push({ lo, hi: lo + BLK, dump, full });
  console.log(`range (${LO}, ${HI}], ${tasks.length} blocks to do, ${done.size} already done, ${NW} workers`);
  const t00 = Date.now();
  let next = 0, finished = 0;
  await new Promise((resolve, reject) => {
    if (!tasks.length) return resolve();
    const feed = (wk) => { if (next < tasks.length) wk.postMessage(tasks[next++]); else wk.terminate(); };
    for (let i = 0; i < Math.min(NW, tasks.length); i++) {
      const wk = new Worker(fileURLToPath(import.meta.url));
      wk.on('error', reject);
      wk.on('message', (r) => {
        if (r.mismatch) return reject(new Error(`block ${r.lo}: running-maximum and local tests disagree`));
        if (dump) {
          fs.writeFileSync(path.join(outdir, `list_omega_${r.lo}.txt`), r.dumpw.join('\n') + (r.dumpw.length ? '\n' : ''));
          fs.writeFileSync(path.join(outdir, `list_bigOmega_${r.lo}.txt`), r.dumpW.join('\n') + (r.dumpW.length ? '\n' : ''));
        }
        delete r.dumpw; delete r.dumpW;
        fs.appendFileSync(file, JSON.stringify(r) + '\n');
        finished++;
        console.log(`block (${r.lo}, ${r.hi}]: omega ${r.cw}, Omega ${r.cW}, ${r.sec.toFixed(1)} s (sieve ${r.tSieve}, scan ${r.tScan}, of which loop ${r.tScanOnly})  [${finished}/${tasks.length}, ${((Date.now() - t00) / 1000).toFixed(0)} s]`);
        if (finished === tasks.length) resolve(); else feed(wk);
      });
      feed(wk);
    }
  });
  console.log(`done in ${((Date.now() - t00) / 1000).toFixed(1)} s`);
  process.exit(0);
}
