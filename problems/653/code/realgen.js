// Búsqueda numérica general: p=(0,0) con R=2 (radios^2 1,u), q=(1,0) con R=B (radios^2 1,s_2..s_B).
// Parámetros: u, s_2..s_B (B en total). Muestreo aleatorio de observador z y de B igualdades de equidistancia; Newton.
// uso: node realgen.js B nmin nmax seed segundos
const B = +process.argv[2], NMIN = +process.argv[3], NMAX = +process.argv[4]; let seed = +process.argv[5] || 1; const SECS = +(process.argv[6] || 300);
const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; const ri = k => Math.floor(rnd() * k);
const D = B; const NP = 2 + 4 * B;
function build(par, tang) { const r2 = [1, par[0]], s2 = [1, ...par.slice(1)]; const P = [[0, 0], [1, 0]];
  for (let i = 0; i < 2; i++) for (let j = 0; j < B; j++) { const x = (r2[i] - s2[j] + 1) / 2; const y2 = r2[i] - x * x; if (y2 > 1e-7) { const y = Math.sqrt(y2); P.push([x, y]); P.push([x, -y]); } else if (tang && y2 > -1e-7) { P.push([x, 0]); P.push(null); } else { P.push(null); P.push(null); } }
  return P; }
const d2 = (P, a, b) => { const dx = P[a][0] - P[b][0], dy = P[a][1] - P[b][1]; return dx * dx + dy * dy; };
function valid(par) { for (let i = 0; i < D; i++) { if (!(par[i] > 1e-3 && par[i] < 60) || Math.abs(par[i] - 1) < 1e-4) return false; for (let j = 1; j < i; j++) if (Math.abs(par[i] - par[j]) < 1e-4) return false; } return true; }
function F(par, z, eqs) { const P = build(par, false); if (!P[z]) return null; const f = []; for (const [a, b] of eqs) { if (!P[a] || !P[b]) return null; f.push(d2(P, z, a) - d2(P, z, b)); } return f; }
function solve(A, b) { const n = b.length; for (let c = 0; c < n; c++) { let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r; if (Math.abs(A[p][c]) < 1e-12) return null; [A[c], A[p]] = [A[p], A[c]]; [b[c], b[p]] = [b[p], b[c]]; for (let r = c + 1; r < n; r++) { const m = A[r][c] / A[c][c]; for (let k = c; k < n; k++) A[r][k] -= m * A[c][k]; b[r] -= m * b[c]; } } const x = new Array(n); for (let r = n - 1; r >= 0; r--) { let s = b[r]; for (let k = r + 1; k < n; k++) s -= A[r][k] * x[k]; x[r] = s / A[r][r]; } return x; }
function newton(par, z, eqs) { for (let it = 0; it < 40; it++) { const f = F(par, z, eqs); if (!f) return null; let nf = 0; for (const v of f) nf += Math.abs(v); if (nf < 1e-12) return par;
    const J = f.map(() => new Array(D).fill(0)); for (let k = 0; k < D; k++) { const h = 1e-6; const pp = par.slice(), pm = par.slice(); pp[k] += h; pm[k] -= h; const fp = F(pp, z, eqs), fm = F(pm, z, eqs); if (!fp || !fm) return null; for (let r = 0; r < D; r++) J[r][k] = (fp[r] - fm[r]) / (2 * h); }
    let d = solve(J, f.map(v => -v)); if (!d) return null; let m = 0; for (const v of d) m = Math.max(m, Math.abs(v)); if (m > 0.5) d = d.map(v => v * 0.5 / m); par = par.map((v, i) => v + d[i]); if (!valid(par)) return null; } return null; }
function spectrum(P, idx) { const vals = new Set(); const R = []; for (const a of idx) { const ds = []; for (const b of idx) if (b !== a) ds.push(d2(P, a, b)); ds.sort((x, y) => x - y); let c = 1; for (let k = 1; k < ds.length; k++) if (ds[k] - ds[k - 1] > 1e-7 * (1 + ds[k])) c++; R.push(c); vals.add(c); } return [vals.size, R]; }
const target = n => { let b = 2; while (2 * b * (b - 1) <= n - 2) b++; return n + 1 - b; };
const seen = new Set(); let sols = 0, hits = 0, tried = 0; const bestBy = {};
function examine(par) { const key = par.map(x => x.toFixed(5)).join(','); if (seen.has(key)) return; seen.add(key); sols++;
  const P = build(par, true); const rest = []; for (let i = 2; i < NP; i++) if (P[i]) rest.push(i);
  const rec = (st, cur) => { const n = cur.length + 2; if (n >= NMIN && n <= NMAX) { const [s, R] = spectrum(P, [0, 1, ...cur]); if (!bestBy[n] || s > bestBy[n]) bestBy[n] = s; if (s >= target(n)) { hits++; console.log(JSON.stringify({ HIT: true, n, s, par, idx: [0, 1, ...cur], R })); } } if (n >= NMAX) return; if (cur.length + (rest.length - st) + 2 < NMIN) return; for (let k = st; k < rest.length; k++) { cur.push(rest[k]); rec(k + 1, cur); cur.pop(); } };
  if (rest.length + 2 >= NMIN) rec(0, []); }
const t0 = Date.now();
while (Date.now() - t0 < SECS * 1000) { for (let rep = 0; rep < 200; rep++) { tried++;
  const z = 2 + ri(4 * B); const eqs = []; let ok = true; const used = new Set();
  while (eqs.length < D) { let a = ri(NP), b = ri(NP); if (a === b || a === z || b === z) continue; if (a > b) [a, b] = [b, a]; if (a >= 2 && a % 2 === 0 && b === a + 1) continue; const k = a * 100 + b; if (used.has(k)) continue; used.add(k); eqs.push([a, b]); }
  const par = []; for (let i = 0; i < D; i++) par.push(Math.exp(-3 + 5.8 * rnd())); if (!valid(par)) continue; const sol = newton(par, z, eqs); if (sol) examine(sol); } }
console.log(JSON.stringify({ B, tried, sols, hits, bestBy }));
