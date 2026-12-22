// Port of rev_blocks.c to JavaScript (96-bit sets as 3 x int32). usage: node rev_blocks.js n
'use strict';
const n = +process.argv[2], N0 = 100;
const ctz = x => 31 - Math.clz32(x & -x);
const pop = x => { x -= (x >>> 1) & 0x55555555; x = (x & 0x33333333) + ((x >>> 2) & 0x33333333); return Math.imul((x + (x >>> 4)) & 0x0f0f0f0f, 0x01010101) >>> 24; };
const lpf = x => { let r = 1; for (let p = 2; p <= x; p++) while (x % p === 0) { r = p; x = x / p; } return r; };
const gcd = (a, b) => { while (b) { const t = a % b; a = b; b = t; } return a; };
const pos = new Int32Array(n + 1).fill(-1), ord = [], free = [], bp = [], bst = [];
for (let p = n; p >= 2; p--) if (lpf(p) === p) {
  if (2 * p > n) free.push(p);
  else if (p * p > n) { bp.push(p); bst.push(ord.length); for (let x = Math.floor(n / p); x >= 1; x--) ord.push(x * p); }
  else { ord.push(p); for (let x = Math.floor(n / p); x > 1; x--) if (lpf(x * p) === p) ord.push(x * p); }
}
const nb = bp.length; bst.push(nb ? bst[nb - 1] + Math.floor(n / bp[nb - 1]) : 0); ord.push(1);
const N = ord.length; ord.forEach((x, i) => { pos[x] = i; });
if (N + free.length !== n) throw 1;
const fac = Array.from({ length: n * n + 1 }, () => []);
for (let a = 1; a <= n; a++) for (let b = a + 1; b <= n; b++) if (pos[a] >= 0 && pos[b] >= 0) fac[a * b].push(pos[a], pos[b]);
const R = new Int32Array(N + 1), A = new Int32Array(N0), SEL = new Int32Array(N0);
let target = 0, best = [], nodes = 0;
const C = Array.from({ length: N0 }, () => new Int32Array(3 * N)), VS = Array.from({ length: N0 }, () => new Int32Array(N)), US = Array.from({ length: N0 }, () => new Int32Array(N));
const cl = new Int32Array(3 * N);
function edge(c, i, j) { if (i < 0 || j < 0) return; c[3 * i + (j >> 5)] |= 1 << (j & 31); c[3 * j + (i >> 5)] |= 1 << (i & 31); }
function ratio(c, p, q) { const g = gcd(p, q), m = p > q ? p : q; if (m > n * g) return; p = p / g | 0; q = q / g | 0; if (p === q) throw 2; const M = m / g | 0; for (let k = 1; k * M <= n; k++) edge(c, pos[k * q], pos[k * p]); }
function prodv(c, v) { if (v > n * n) return; const f = fac[v]; for (let i = 0; i < f.length; i += 2) edge(c, f[i], f[i + 1]); }
function update(c, k, x) {
  for (let i = 0; i < k; i++) { ratio(c, x, A[i]); prodv(c, x * A[i]); }
  for (let i = 0; i < k; i++) for (let j = i + 1; j < k; j++) { const cd = A[i] * A[j], xcd = cd * x;
    for (let l = 0; l < k; l++) if (l !== i && l !== j) { ratio(c, x * A[l], cd); if (xcd % A[l] === 0) prodv(c, xcd / A[l]); if (l > j) { const e = cd * A[l]; if (e % x === 0) prodv(c, e / x); } } } }
function bound(a, b, d, conf, vs, U) {
  let m = 0; while (a) { vs[m++] = ctz(a); a &= a - 1; } while (b) { vs[m++] = 32 + ctz(b); b &= b - 1; } while (d) { vs[m++] = 64 + ctz(d); d &= d - 1; }
  let nc = 0, base = 0;
  for (let t = m - 1; t >= 0; t--) { const v = vs[t], x = conf[3 * v], y = conf[3 * v + 1], z = conf[3 * v + 2]; let q = 0;
    for (; q < nc; q++) if (!(cl[3 * q] & ~x) && !(cl[3 * q + 1] & ~y) && !(cl[3 * q + 2] & ~z)) break;
    if (q === nc) { cl[3 * q] = cl[3 * q + 1] = cl[3 * q + 2] = 0; nc++; }
    cl[3 * q + (v >> 5)] |= 1 << (v & 31);
    if (base + nc >= R[v]) { base = R[v]; nc = 0; } U[t] = base + nc; }
  return m; }
const save = s => { best = Array.from(SEL.subarray(0, s)); return true; };
function core(k, sz, a, b, d, conf, dep) {
  if (sz >= target) return save(sz);
  nodes++; if (sz + pop(a) + pop(b) + pop(d) < target) return false;
  const vs = VS[dep], U = US[dep], m = bound(a, b, d, conf, vs, U);
  for (let t = 0; t < m; t++) { const v = vs[t]; if (sz + U[t] < target) return false;
    const w = v >> 5, bit = ~(1 << (v & 31)); if (w === 0) a &= bit; else if (w === 1) b &= bit; else d &= bit;
    const a2 = a & ~conf[3 * v], b2 = b & ~conf[3 * v + 1], d2 = d & ~conf[3 * v + 2]; SEL[sz] = A[k] = ord[v];
    if (sz + 1 >= target) return save(sz + 1);
    if (sz + 1 + pop(a2) + pop(b2) + pop(d2) < target) continue;
    const f = a2 ? ctz(a2) : b2 ? 32 + ctz(b2) : 64 + ctz(d2);
    if (sz + 1 + R[f] < target) continue;
    if (sz + 2 === target) { SEL[sz + 1] = ord[f]; return save(target); }
    const c2 = C[dep + 1]; c2.set(conf); update(c2, k, ord[v]); A[k] = ord[v];
    if (core(k + 1, sz + 1, a2, b2, d2, c2, dep + 1)) return true; }
  return false; }
const bm = bp.map((p, b) => { const r = [0, 0, 0]; for (let i = bst[b]; i < bst[b + 1]; i++) r[i >> 5] |= 1 << (i & 31); return r; });
function nxt(b, k, sz, x, y, z, conf, msk, dep) { if (b === nb) return core(k, sz, x, y, z, conf, dep);
  return blk(b, k, sz, x, y, z, conf, 0, b > 0 && msk && Math.floor(n / bp[b - 1]) === Math.floor(n / bp[b]) ? msk : 1 << 30, dep); }
function blk(b, k, sz, x, y, z, conf, msk, cap, dep) {
  nodes++; const vs = VS[dep], U = US[dep], m = bound(x, y, z, conf, vs, U), c = pop(msk), M = bm[b];
  if (sz + (m ? U[0] : 0) < target) return false;
  if (c === 0) { SEL[sz] = bp[b]; if (nxt(b + 1, k, sz + 1, x & ~M[0], y & ~M[1], z & ~M[2], conf, 1, dep + 1 )) return true; if (cap === 1) return false; }
  else if (c >= 2 && msk <= cap) { if (nxt(b + 1, k, sz, x & ~M[0], y & ~M[1], z & ~M[2], conf, msk, dep + 1)) return true; }
  for (let t = 0; t < m && vs[t] < bst[b + 1]; t++) { const v = vs[t]; if (sz + U[t] < target) return false;
    const w = v >> 5, bit = ~(1 << (v & 31)); if (w === 0) x &= bit; else if (w === 1) y &= bit; else z &= bit;
    const a = x & ~conf[3 * v], e = y & ~conf[3 * v + 1], d = z & ~conf[3 * v + 2];
    if (c === 0 && !((a & M[0]) | (e & M[1]) | (d & M[2]))) continue;
    const c2 = C[dep + 1]; c2.set(conf); update(c2, k, ord[v]); A[k] = SEL[sz] = ord[v];
    if (blk(b, k + 1, sz + 1, a, e, d, c2, msk | 1 << (ord[v] / bp[b] - 1), cap, dep + 1)) return true; }
  return false; }
const t0 = Date.now(), zero = new Int32Array(3 * N), all = [0, 0, 0];
for (let i = N - 1; i >= bst[nb]; i--) { target = R[i + 1] + 1; A[0] = SEL[0] = ord[i]; R[i] = core(1, 1, all[0], all[1], all[2], zero, 0) ? target : R[i + 1]; all[i >> 5] |= 1 << (i & 31); }
for (let b = nb - 1; b >= 0; b--) { const s = bst[b], e = bst[b + 1]; for (let j = 0; j < 3; j++) all[j] |= bm[b][j];
  for (let i = s; i < e; i++) R[i] = R[e] + e - i;
  for (target = R[e] + 1; target <= R[e] + e - s; target++) if (!nxt(b, 0, 0, all[0], all[1], all[2], zero, 0, 0)) break;
  for (let i = s; i < e; i++) R[i] = Math.min(R[i], target - 1);
  if (process.env.VERB) console.log(`block ${bp[b]} R=${target - 1} ${((Date.now() - t0) / 1000).toFixed(1)}s`); }
console.log(`${n} ${R[0] + free.length} t=${((Date.now() - t0) / 1000).toFixed(1)} nodes=${nodes} A=${best.concat(free).join(' ')}`);
