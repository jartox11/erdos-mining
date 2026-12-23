// rev413_Omega12.mjs -- censo independiente y COMPLETO de las barreras de Omega en (10^6, 10^11].
// Escrito por el revisor sin leer el codigo del autor. Metodo distinto del suyo (no se factoriza cada entero):
//   Hecho: una barrera n > 8 de Omega cumple 12 | n  (n-1 primo => n par y n != 1 mod 3; Omega(n-2) <= 2 con
//   n-2 par => n-2 = 2r, r primo impar distinto de 3 => 4 | n y n != 2 mod 3).
//   Con n = 12t:  k=1: 12t-1 primo;  k=2: 6t-1 primo;  k=3: Omega(4t-1) <= 2;  k=4: Omega(3t-1) <= 2;
//   k=5..36: Omega(12t-k) <= k  (para k >= 37 es automatico: Omega(m) <= 36 si m < 2^37).
//   Etapa 1: criba de bytes sobre t con dos clases por primo (12t = 1 y 6t = 1 mod p).
//   Etapa 2: criba de Omega sobre las progresiones 4t-1 y 3t-1 (contador + producto exacto en double).
//   Etapa 3: division por tentativa exacta de 12t-k, k = 5..36, solo para los supervivientes.
// Uso: node rev413_Omega12.mjs <dirSalida> <hilos> <segundosLimite>
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import os from 'node:os';
import fs from 'node:fs';
import path from 'node:path';

const LT = 65536, BIGQ = 1 << 20;
const T0 = 83334, T1 = 8333333334;   // n = 12t en (10^6, 10^11]
const CH = 4e7;

function primesUpTo(n) {
  const s = new Uint8Array(n + 1); const out = [];
  for (let i = 2; i <= n; i++) { if (!s[i]) { out.push(i); for (let j = i * i; j <= n; j += i) s[j] = 1; } }
  return out;
}
const PR = Float64Array.from(primesUpTo(316300)); const NPR = PR.length;

// menor t0 >= 0 con a*t0 = 1 (mod q), gcd(a,q) = 1, a pequeno
function invClass(a, q) { for (let j = 0; j < a; j++) { const v = 1 + j * q; if (v % a === 0) return (v / a) % q; } throw new Error('inv'); }

function bigOmegaLE(N, cap) {
  let c = 0, M = N;
  for (let i = 0; i < NPR; i++) {
    const p = PR[i];
    if (p * p > M) break;
    if (M % p === 0) { do { M /= p; c++; } while (M % p === 0); if (c > cap) return false; }
    const pn = PR[i + 1], rem = cap - c;      // todos los factores primos de M son >= pn
    let b = 1;
    for (let e = 0; e <= rem; e++) { b *= pn; if (b > M) return true; }   // M < pn^(rem+1) => Omega(M) <= rem
    if (rem === 0) return false;
  }
  return c + (M > 1 ? 1 : 0) <= cap;
}

function buildProg(a, tlo, thi, skipP) {   // progresion a*t - 1: entradas de zancada y golpes sueltos
  const vmax = a * thi;
  const eq = [], ep = [], big = [];
  for (let i = 0; i < NPR; i++) {
    const p = PR[i]; if (p * p > vmax) break; if (p === skipP || a % p === 0) continue;
    let q = p;
    while (q <= vmax) {
      const r = invClass(a, q);
      if (q < BIGQ) { eq.push(q); ep.push(p); }
      else { let f = tlo + ((r - tlo) % q + q) % q; for (; f < thi; f += q) big.push([f, p]); }
      q *= p;
    }
  }
  big.sort((x, y) => x[0] - y[0]);
  const NE = eq.length, Q = Int32Array.from(eq), P = Float64Array.from(ep), NXT = new Int32Array(NE);
  for (let i = 0; i < NE; i++) { const r = invClass(a, Q[i]); NXT[i] = ((r - tlo) % Q[i] + Q[i]) % Q[i]; }
  return { a, NE, Q, P, NXT, BPOS: Float64Array.from(big.map(x => x[0])), BP: Float64Array.from(big.map(x => x[1])), hp: 0 };
}

function processChunk(tlo, thi) {
  const t0 = Date.now();
  // etapa 1
  const p1 = [], n1a = [], n1b = [];
  for (let i = 2; i < NPR; i++) {     // p >= 5
    const p = PR[i]; if (p * p > 12 * thi) break;
    p1.push(p);
    n1a.push(((invClass(12, p) - tlo) % p + p) % p);
    n1b.push(((invClass(6, p) - tlo) % p + p) % p);
  }
  const N1 = p1.length, P1 = Int32Array.from(p1), NA = Int32Array.from(n1a), NB = Int32Array.from(n1b);
  const progs = [buildProg(4, tlo, thi, -1), buildProg(3, tlo, thi, -1)];
  const dead = new Uint8Array(LT), cnt = new Uint8Array(LT), PRD = new Float64Array(LT);
  let s1 = 0, s2 = 0, s3 = 0; const lv = new Array(40).fill(0); const out = [];
  for (let ta = tlo; ta < thi; ta += LT) {
    const len = Math.min(LT, thi - ta);
    dead.fill(0, 0, len);
    for (let i = 0; i < N1; i++) {
      const p = P1[i];
      let j = NA[i]; while (j < len) { dead[j] = 1; j += p; } NA[i] = j - len;
      j = NB[i]; while (j < len) { dead[j] = 1; j += p; } NB[i] = j - len;
    }
    for (let j = 0; j < len; j++) if (dead[j] === 0) s1++;
    for (let g = 0; g < 2; g++) {
      const pg = progs[g], a = pg.a, Q = pg.Q, PPp = pg.P, NXT = pg.NXT, NE = pg.NE;
      cnt.fill(0, 0, len); PRD.fill(1, 0, len);
      for (let i = 0; i < NE; i++) {
        let j = NXT[i];
        if (j < len) { const q = Q[i], p = PPp[i]; do { cnt[j]++; PRD[j] *= p; j += q; } while (j < len); }
        NXT[i] = j - len;
      }
      const tend = ta + len, BPOS = pg.BPOS, BP = pg.BP;
      while (pg.hp < BPOS.length && BPOS[pg.hp] < tend) { const j = BPOS[pg.hp] - ta; cnt[j]++; PRD[j] *= BP[pg.hp]; pg.hp++; }
      for (let j = 0; j < len; j++) {
        if (dead[j] === 0) {
          const v = a * (ta + j) - 1;
          const W = cnt[j] + (PRD[j] !== v ? 1 : 0);
          if (W > 2) dead[j] = 1; else if (g === 0) s2++; else s3++;
        }
      }
    }
    for (let j = 0; j < len; j++) {
      if (dead[j] === 0) {
        const n = 12 * (ta + j);
        let lvl = 0;
        for (let k = 5; k <= 36; k++) if (!bigOmegaLE(n - k, k)) { lvl = k; break; }
        lv[lvl]++;
        if (lvl === 0) out.push(n);
      }
    }
  }
  return { tlo, thi, s1, s2, s3, lv, barriers: out, ms: Date.now() - t0 };
}

if (!isMainThread) {
  parentPort.on('message', (msg) => {
    if (msg === null) process.exit(0);
    const rec = processChunk(msg.tlo, msg.thi);
    fs.writeFileSync(msg.file + '.tmp', JSON.stringify(rec));
    fs.renameSync(msg.file + '.tmp', msg.file);
    parentPort.postMessage({ tlo: msg.tlo, thi: msg.thi, nb: rec.barriers.length, ms: rec.ms });
  });
} else {
  try { os.setPriority(os.constants.priority.PRIORITY_LOW); } catch (e) { console.error('setPriority', e.message); }
  const [outDir, thrS, limS, maxChunksS] = process.argv.slice(2);
  const threads = Math.min(3, Number(thrS || 3)), limit = Number(limS || 1200) * 1000;
  fs.mkdirSync(outDir, { recursive: true });
  let chunks = [];
  for (let t = T0; t < T1; t += CH) chunks.push([t, Math.min(T1, t + CH)]);
  if (maxChunksS !== undefined) chunks = chunks.slice(0, Number(maxChunksS));
  const fileOf = c => path.join(outDir, `O12_${c[0]}_${c[1]}.json`);
  const todo = chunks.filter(c => !fs.existsSync(fileOf(c)));
  console.log(`trozos pendientes: ${todo.length} de ${chunks.length}; hilos ${threads}; limite ${limit / 1000} s`);
  const tStart = Date.now(); let tot = 0, ndone = 0;
  const next = (w) => {
    if (todo.length === 0 || Date.now() - tStart > limit) { w.postMessage(null); return; }
    const c = todo.shift(); w.postMessage({ tlo: c[0], thi: c[1], file: fileOf(c) });
  };
  for (let i = 0; i < threads; i++) {
    const w = new Worker(new URL(import.meta.url));
    w.on('message', (r) => { tot += r.nb; ndone++; if (ndone % 10 === 0 || r.tlo === T0) console.log(`${((Date.now() - tStart) / 1000).toFixed(0)} s  hechos ${ndone}  t<${r.thi}  barreras acumuladas ${tot}  (${r.ms} ms el ultimo)`); next(w); });
    w.on('error', (e) => { console.error('worker error', e); process.exitCode = 1; });
    next(w);
  }
}
