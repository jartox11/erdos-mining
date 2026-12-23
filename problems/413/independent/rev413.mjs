// rev413.mjs -- recuento independiente de barreras de omega y Omega (Erdos #413).
// Escrito por el revisor SIN leer census413.mjs ni indep413.py.
// Metodo: criba segmentada (segmentos de 2^16) con DOS acumuladores por entero m:
//   cnt[m]  = 256*(numero de primos p<=sqrt(hi) que dividen m) + (numero de potencias p^e | m)
//   P[m]    = producto EXACTO (double, < 2^53) de un factor p por cada potencia p^e | m
// m tiene un factor primo mayor que sqrt(hi) (uno solo, exponente 1) si y solo si P[m] != m.
// Sin logaritmos, sin division, sin rueda. La barrera se decide por la DEFINICION
// (maximo acumulado M(n) = max_{m<n} m+f(m) <= n); el nivel (primer k con f(n-k) > k) se calcula
// aparte y se exige que nivel 0 <=> barrera.
// Uso: node rev413.mjs <dirSalida> <hilos> <segundosLimite> [bloqueIni bloqueFin | g:9,10,98,...]
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import os from 'node:os';
import fs from 'node:fs';
import path from 'node:path';

const L = 65536, PRE = 64, SUB = 1e6, BIGQ = 1 << 20;

function primesUpTo(n) {
  const s = new Uint8Array(n + 1); const out = [];
  for (let i = 2; i <= n; i++) { if (!s[i]) { out.push(i); for (let j = i * i; j <= n; j += i) s[j] = 1; } }
  return out;
}

function processChunk(lo, hi) {
  const t0 = Date.now();
  const start = Math.max(1, lo - (PRE - 1));
  let R = Math.floor(Math.sqrt(hi)); while (R * R <= hi) R++; while ((R - 1) * (R - 1) > hi) R--; // R = floor(sqrt(hi))+1
  const primes = primesUpTo(R).filter(p => p * p <= hi);
  // entradas de zancada (q < 2^20) y golpes sueltos (q >= 2^20, siempre potencias propias)
  const eq = [], ep = [], einc = [];
  const big = [];
  for (const p of primes) {
    let q = p, e = 1;
    while (q <= hi) {
      if (q < BIGQ) { eq.push(q); ep.push(p); einc.push(e === 1 ? 257 : 1); }
      else {
        let f = Math.ceil(start / q) * q;
        for (; f <= hi; f += q) big.push([f, p, e === 1 ? 257 : 1]);
      }
      q *= p; e++;
    }
  }
  big.sort((x, y) => x[0] - y[0]);
  const NE = eq.length;
  const Q = Int32Array.from(eq), PP = Float64Array.from(ep), INC = Int32Array.from(einc);
  const NXT = new Int32Array(NE);
  for (let i = 0; i < NE; i++) { const r = start % Q[i]; NXT[i] = r === 0 ? 0 : Q[i] - r; }
  const NB = big.length; let hp = 0;
  const BPOS = new Float64Array(NB), BP = new Float64Array(NB), BINC = new Int32Array(NB);
  for (let i = 0; i < NB; i++) { BPOS[i] = big[i][0]; BP[i] = big[i][1]; BINC[i] = big[i][2]; }

  const cnt = new Uint16Array(L), P = new Float64Array(L);
  const om = new Uint8Array(L + PRE), Om = new Uint8Array(L + PRE);
  const s0 = Math.floor(lo / SUB), ns = Math.ceil(hi / SUB) - s0;
  const subCw = new Float64Array(ns), subSw = new Float64Array(ns), subCW = new Float64Array(ns), subSW = new Float64Array(ns);
  const lvw = new Float64Array(48), lvW = new Float64Array(48), exw = new Float64Array(48), exW = new Float64Array(48);
  let Mw = -1, MW = -1;
  if (lo === 0) { Mw = 0; MW = 0; } // m = 0: 0 + f(0) = 0
  let bw = 0, bW = 0, firstw = -1, lastw = -1, gapw = 0, gapwAfter = -1, firstW = -1, lastW = -1, gapW = 0, gapWAfter = -1;
  let predPrime = 0, predSafe = 0, mismatch = 0, notSubset = 0, not12 = 0;
  const predPP = [];
  let prevLen = 0;
  for (let a = start; a <= hi; a += L) {
    const len = Math.min(L, hi - a + 1);
    cnt.fill(0, 0, len); P.fill(1, 0, len);
    for (let i = 0; i < NE; i++) {
      let j = NXT[i];
      if (j < len) {
        const q = Q[i], p = PP[i], inc = INC[i];
        do { cnt[j] += inc; P[j] *= p; j += q; } while (j < len);
      }
      NXT[i] = j - len;
    }
    const aend = a + len;
    while (hp < NB && BPOS[hp] < aend) { const j = BPOS[hp] - a; cnt[j] += BINC[hp]; P[j] *= BP[hp]; hp++; }
    // arrastre de los ultimos PRE valores
    if (prevLen > 0) { om.copyWithin(0, prevLen, prevLen + PRE); Om.copyWithin(0, prevLen, prevLen + PRE); }
    prevLen = len;
    for (let j = 0; j < len; j++) {
      const m = a + j, c = cnt[j];
      let w = c >> 8, W = c & 255;
      if (P[j] !== m) { w++; W++; }
      const x = PRE + j;
      om[x] = w; Om[x] = W;
      if (m > lo) {
        const ew = Mw - m, eW = MW - m;
        exw[ew + 1]++; exW[eW + 1]++;
        // niveles
        let lw = 0, lW = 0;
        if (m > 1) {
          if (om[x - 1] > 1) lw = 1;
          else { const kmax = m - 1 < 40 ? m - 1 : 40; for (let k = 2; k <= kmax; k++) if (om[x - k] > k) { lw = k; break; } }
          if (Om[x - 1] > 1) lW = 1;
          else { const kmax = m - 1 < 40 ? m - 1 : 40; for (let k = 2; k <= kmax; k++) if (Om[x - k] > k) { lW = k; break; } }
        }
        lvw[lw]++; lvW[lW]++;
        if ((lw === 0) !== (ew <= 0)) mismatch++;
        if ((lW === 0) !== (eW <= 0)) mismatch++;
        if (ew <= 0) {
          bw++;
          const s = Math.floor((m - 1) / SUB);
          subCw[s - s0]++; subSw[s - s0] += m - s * SUB;
          if (lastw >= 0) { const g = m - lastw; if (g > gapw) { gapw = g; gapwAfter = lastw; } } else firstw = m;
          lastw = m;
          if (m >= 3) {
            const Wp = Om[x - 1];
            if (Wp === 1) { predPrime++; if (m >= 6 && m % 2 === 0 && Om[x - 2] === 2) predSafe++; }
            else predPP.push(m);
          }
        }
        if (eW <= 0) {
          bW++;
          const s = Math.floor((m - 1) / SUB);
          subCW[s - s0]++; subSW[s - s0] += m - s * SUB;
          if (lastW >= 0) { const g = m - lastW; if (g > gapW) { gapW = g; gapWAfter = lastW; } } else firstW = m;
          lastW = m;
          if (ew > 0) notSubset++;
          if (m > 8 && m % 12 !== 0) not12++;
        }
      }
      if (m + w > Mw) Mw = m + w;
      if (m + W > MW) MW = m + W;
    }
  }
  return { lo, hi, bw, bW, firstw, lastw, gapw, gapwAfter, firstW, lastW, gapW, gapWAfter, predPrime, predSafe, predPP,
    mismatch, notSubset, not12, s0, subCw: Array.from(subCw), subSw: Array.from(subSw), subCW: Array.from(subCW), subSW: Array.from(subSW),
    lvw: Array.from(lvw), lvW: Array.from(lvW), exw: Array.from(exw), exW: Array.from(exW), ms: Date.now() - t0 };
}

if (!isMainThread) {
  parentPort.on('message', (msg) => {
    if (msg === null) process.exit(0);
    const rec = processChunk(msg.lo, msg.hi);
    fs.writeFileSync(msg.file + '.tmp', JSON.stringify(rec));
    fs.renameSync(msg.file + '.tmp', msg.file);
    parentPort.postMessage({ lo: msg.lo, hi: msg.hi, bw: rec.bw, bW: rec.bW, ms: rec.ms, mismatch: rec.mismatch });
  });
} else {
  try { os.setPriority(os.constants.priority.PRIORITY_LOW); } catch (e) { console.error('setPriority', e.message); }
  const [outDir, thrS, limS, b0S, b1S] = process.argv.slice(2);
  const threads = Math.min(3, Number(thrS || 3)), limit = Number(limS || 1200) * 1000;
  fs.mkdirSync(outDir, { recursive: true });
  // bloques: decadas hasta 1e9 y luego miles de millones 1..99
  let blocks = [[0, 10]];
  for (let k = 1; k < 9; k++) blocks.push([10 ** k, 10 ** (k + 1)]);
  const giga = [];
  for (let g = 1; g < 100; g++) giga.push([g * 1e9, (g + 1) * 1e9]);
  // orden: los bloques que el autor NO recalculo con su segundo programa (3..98) primero, de arriba abajo
  // intercalados (98, 3, 97, 4, ...), y al final 1, 2 y 99.
  const mid = giga.filter(b => b[0] >= 3e9 && b[0] < 99e9);
  const order = [];
  for (let i = 0, j = mid.length - 1; i <= j; i++, j--) { order.push(mid[j]); if (i !== j) order.push(mid[i]); }
  blocks = blocks.concat(order, giga.filter(b => b[0] < 3e9 || b[0] >= 99e9));
  if (b0S !== undefined && b0S.startsWith('g:')) {   // lista explicita: decadas hasta 1e9 y los miles de millones indicados
    blocks = blocks.slice(0, 9).concat(b0S.slice(2).split(',').map(Number).map(g => [g * 1e9, (g + 1) * 1e9]));
  } else if (b0S !== undefined) blocks = blocks.slice(Number(b0S), Number(b1S));
  const fileOf = b => path.join(outDir, `rec_${b[0]}_${b[1]}.json`);
  const todo = blocks.filter(b => !fs.existsSync(fileOf(b)));
  console.log(`bloques pendientes: ${todo.length} de ${blocks.length}; hilos ${threads}; limite ${limit / 1000} s`);
  const tStart = Date.now(); let active = 0, done = 0;
  const next = (w) => {
    if (todo.length === 0 || Date.now() - tStart > limit) { w.postMessage(null); return; }
    const b = todo.shift(); active++;
    w.postMessage({ lo: b[0], hi: b[1], file: fileOf(b) });
  };
  for (let t = 0; t < threads; t++) {
    const w = new Worker(new URL(import.meta.url));
    w.on('message', (r) => { active--; done++; console.log(`${((Date.now() - tStart) / 1000).toFixed(0)} s  (${r.lo}, ${r.hi}]  omega ${r.bw}  Omega ${r.bW}  ${r.ms} ms  mismatch ${r.mismatch}`); next(w); });
    w.on('error', (e) => { console.error('worker error', e); process.exitCode = 1; });
    next(w);
  }
}
