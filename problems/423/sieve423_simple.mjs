// Erdős #423 — exact census of the integers omitted by Hofstadter's consecutive-sum sequence (OEIS A005243).
//
// A = {1, 2} ∪ {sums of at least two consecutive terms of A}.  A "hole" is a positive integer not in A.
// Frontier lemma (WRITEUP §2): if membership is known below T and P is the largest term below T, every block
// that contains a term >= T has sum >= T + P.  So membership on [T, T + P) is decided by blocks of terms < T.
//
// The program doubles the frontier.  For one window [lo, hi) it goes through every block length m >= 2, finds by
// bisection the first block of m consecutive terms whose sum is >= lo, and slides it one term at a time, setting
// one bit per sum.  Zero bits are the holes of the window.  Windows are independent, so they run in workers.
//
// usage: node sieve423.mjs <log2 limit> [workers=4] [log2 window bits=30]
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

function lowerBound(h, K, x) {            // first index i with h[i] >= x
  let a = 0, b = K;
  while (a < b) { const mid = (a + b) >>> 1; if (h[mid] < x) a = mid + 1; else b = mid; }
  return a;
}

// Window of m consecutive terms starting at the first term >= u0.  Returns [u, w, S] (S = Infinity if it leaves [1,T)).
function block(h, K, T, u0, m, out) {
  let u = u0, iu = lowerBound(h, K, u);
  while (iu < K && h[iu] === u) { u++; iu++; }             // u is now a term; iu = first hole > u
  let w = u + m - 1, c = 0;
  for (;;) {
    const iw = lowerBound(h, K, w + 1);                    // holes <= w
    const c2 = iw - iu;                                    // holes in (u, w]
    if (c2 === c) { c = c2; break; }
    c = c2; w = u + m - 1 + c;
  }
  out[0] = u; out[1] = w;
  if (w >= T) { out[2] = Infinity; return; }
  const len = w - u + 1, a = u + w;
  let S = (a % 2 === 0) ? (a / 2) * len : a * (len / 2);
  for (let i = iu; i < iu + c; i++) S -= h[i];
  out[2] = S;
}

function runWindow(h, K, T, lo, hi) {
  const size = hi - lo;
  const bits = new Uint32Array(Math.ceil(size / 32));
  const out = [0, 0, 0];
  let marks = 0, mmax = 0;
  for (let m = 2; ; m++) {
    block(h, K, T, 1, m, out);
    if (out[2] >= hi) break;                               // the first m terms already exceed the window
    mmax = m;
    // bisection for the least start value whose block sum is >= lo
    let a = 1, b = Math.max(1, Math.ceil((lo - m * (m - 1) / 2) / m));
    block(h, K, T, b, m, out);
    if (out[2] < lo) throw new Error('bisection upper end too small');
    while (a < b) {
      const mid = Math.floor((a + b) / 2);
      block(h, K, T, mid, m, out);
      if (out[2] >= lo) b = mid; else a = mid + 1;
    }
    block(h, K, T, a, m, out);
    let u = out[0], w = out[1], S = out[2];
    let pu = lowerBound(h, K, u + 1), pw = lowerBound(h, K, w + 1);
    while (S < hi) {
      const d = S - lo;
      bits[d >>> 5] |= (1 << (d & 31));
      marks++;
      let u2 = u + 1; while (pu < K && h[pu] === u2) { u2++; pu++; }
      let w2 = w + 1; while (pw < K && h[pw] === w2) { w2++; pw++; }
      if (w2 >= T) break;
      S += w2 - u; u = u2; w = w2;
    }
  }
  const holes = [];
  const words = bits.length;
  for (let i = 0; i < words; i++) {
    const x = bits[i];
    if (x === 0xFFFFFFFF) continue;
    for (let j = 0; j < 32; j++) {
      if (((x >>> j) & 1) === 0) { const n = lo + i * 32 + j; if (n < hi) holes.push(n); }
    }
  }
  return { holes, marks, mmax };
}

if (!isMainThread) {
  parentPort.on('message', (t) => {
    const r = runWindow(t.h, t.K, t.T, t.lo, t.hi);
    parentPort.postMessage({ id: t.id, lo: t.lo, hi: t.hi, holes: r.holes, marks: r.marks, mmax: r.mmax });
  });
} else {
  const LOG = Number(process.argv[2] || 30);
  const NW = Number(process.argv[3] || 4);
  const WB = Number(process.argv[4] || 30);
  const LIMIT = 2 ** LOG, DELTA = 2 ** WB;
  const dir = fileURLToPath(new URL('./results/', import.meta.url));
  fs.mkdirSync(dir, { recursive: true });
  const ckpt = dir + 'checkpoint.json', logf = dir + 'sieve_log.txt';

  // start: literal sieve below T0 (every block sum ending at each accepted term is marked)
  const T0 = 1 << 12;
  let T, holes;
  if (fs.existsSync(ckpt)) {
    const c = JSON.parse(fs.readFileSync(ckpt, 'utf8')); T = c.T; holes = c.holes;
    console.log(`resumed at T = ${T}, ${holes.length} holes`);
  } else {
    const is = new Uint8Array(T0 + 1); is[1] = 1; is[2] = 1;
    const terms = [];
    for (let v = 1; v <= T0; v++) {
      if (!is[v]) continue;
      let s = v;
      for (let i = terms.length - 1; i >= 0; i--) { s += terms[i]; if (s > T0) break; is[s] = 1; }
      terms.push(v);
    }
    holes = []; for (let v = 1; v < T0; v++) if (!is[v]) holes.push(v);
    T = T0;
  }
  const workers = [];
  for (let i = 0; i < NW; i++) workers.push(new Worker(fileURLToPath(import.meta.url)));
  const t00 = Date.now();
  while (T < LIMIT) {
    const K = holes.length;
    let P = T - 1; { let i = K - 1; while (i >= 0 && holes[i] === P) { P--; i--; } }
    const next = Math.min(T + P, LIMIT);
    const h = Float64Array.from(holes);
    const tasks = [];
    for (let lo = T; lo < next; lo += DELTA) tasks.push({ id: tasks.length, h, K, T, lo, hi: Math.min(lo + DELTA, next) });
    const t0 = Date.now();
    let marks = 0; const found = [];
    await new Promise((resolve, reject) => {
      let nextTask = 0, done = 0;
      const feed = (wk) => { if (nextTask < tasks.length) wk.postMessage(tasks[nextTask++]); };
      for (const wk of workers) {
        wk.removeAllListeners('message'); wk.removeAllListeners('error');
        wk.on('error', reject);
        wk.on('message', (r) => {
          marks += r.marks; for (const x of r.holes) found.push(x);
          done++;
          if (done === tasks.length) resolve(); else feed(wk);
        });
        feed(wk);
      }
    });
    found.sort((a, b) => a - b);
    for (const x of found) holes.push(x);
    const line = `stage [${T}, ${next}): P=${P} windows=${tasks.length} marks=${marks} new_holes=${found.length} total_holes=${holes.length} sec=${((Date.now() - t0) / 1000).toFixed(1)}`;
    console.log(line); fs.appendFileSync(logf, line + '\n');
    T = next;
    fs.writeFileSync(ckpt + '.tmp', JSON.stringify({ T, holes })); fs.renameSync(ckpt + '.tmp', ckpt);
  }
  for (const wk of workers) await wk.terminate();
  fs.writeFileSync(dir + `holes_below_2^${LOG}.txt`, holes.join('\n') + '\n');
  let out = 'k  H(2^k)\n';
  for (let k = 2; k <= LOG; k++) { const x = 2 ** k; out += `${k}  ${lowerBound(holes, holes.length, x + 1)}\n`; }
  // note: H(2^k) for k = LOG counts holes <= 2^LOG, but 2^LOG itself was not decided; see WRITEUP
  fs.writeFileSync(dir + `H_table_2^${LOG}.txt`, out);
  console.log(out); console.log(`total sec ${((Date.now() - t00) / 1000).toFixed(1)}`);
}
