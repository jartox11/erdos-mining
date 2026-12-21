// Búsqueda numérica sobre TODOS los parámetros reales para n = 11, 12, 13 con espectro {2,...,n-1}.
// p=(0,0) con R=2 (radios^2: 1,u), q=(1,0) con R=3 (radios^2: 1,v,w). Los demás puntos son intersecciones (i,j,±).
// Para cada observador z y cada terna de igualdades d(z,a)=d(z,b) se resuelve (u,v,w) por Newton y se examina la configuración.
// uso: node real11.js <viewerIndex 0..5> <seed>
const NMIN = +(process.argv[4] || 11); const NMAX = +(process.argv[5] || 13);
const VI = +process.argv[2]; let seed = +(process.argv[3] || 1);
const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const IJ = [[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2]];
function build(u, v, w) { // devuelve 14 puntos o null si alguno no es real
  const r2 = [1, u], s2 = [1, v, w]; const P = [[0, 0], [1, 0]];
  for (const [i, j] of IJ) { const x = (r2[i] - s2[j] + 1) / 2; const y2 = r2[i] - x * x; if (!(y2 > 1e-9)) { P.push(null); P.push(null); continue; } const y = Math.sqrt(y2); P.push([x, y]); P.push([x, -y]); }
  let c = 0; for (const q of P) if (q) c++; if (c < NMIN) return null;
  return P;
}
function buildT(u, v, w) { // como build, pero incluye los puntos de tangencia (y = 0) como un solo punto
  const r2 = [1, u], s2 = [1, v, w]; const P = [[0, 0], [1, 0]];
  for (const [i, j] of IJ) { const x = (r2[i] - s2[j] + 1) / 2; const y2 = r2[i] - x * x; if (y2 > 1e-7) { const y = Math.sqrt(y2); P.push([x, y]); P.push([x, -y]); } else if (y2 > -1e-7) { P.push([x, 0]); P.push(null); } else { P.push(null); P.push(null); } }
  return P;
}
const d2 = (P, a, b) => { const dx = P[a][0] - P[b][0], dy = P[a][1] - P[b][1]; return dx * dx + dy * dy; };
function valid(u, v, w) { return u > 1e-3 && v > 1e-3 && w > 1e-3 && Math.abs(u - 1) > 1e-4 && Math.abs(v - 1) > 1e-4 && Math.abs(w - 1) > 1e-4 && Math.abs(v - w) > 1e-4 && u < 50 && v < 50 && w < 50; }
function F(par, z, eqs) { const P = build(par[0], par[1], par[2]); if (!P || !P[z]) return null; for (const [a, b] of eqs) if (!P[a] || !P[b]) return null; return eqs.map(([a, b]) => d2(P, z, a) - d2(P, z, b)); }
function newton(par, z, eqs) {
  for (let it = 0; it < 40; it++) {
    const f = F(par, z, eqs); if (!f) return null; const nf = Math.abs(f[0]) + Math.abs(f[1]) + Math.abs(f[2]); if (nf < 1e-13) return par;
    const J = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
    for (let k = 0; k < 3; k++) { const h = 1e-6; const pp = par.slice(), pm = par.slice(); pp[k] += h; pm[k] -= h; const fp = F(pp, z, eqs), fm = F(pm, z, eqs); if (!fp || !fm) return null; for (let r = 0; r < 3; r++) J[r][k] = (fp[r] - fm[r]) / (2 * h); }
    // resolver J d = -f (Cramer)
    const det = J[0][0] * (J[1][1] * J[2][2] - J[1][2] * J[2][1]) - J[0][1] * (J[1][0] * J[2][2] - J[1][2] * J[2][0]) + J[0][2] * (J[1][0] * J[2][1] - J[1][1] * J[2][0]);
    if (Math.abs(det) < 1e-14) return null;
    const b = f.map(x => -x); const col = (k) => { const M = J.map(r => r.slice()); for (let r = 0; r < 3; r++) M[r][k] = b[r]; return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0]) + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])) / det; };
    let d = [col(0), col(1), col(2)]; const m = Math.max(Math.abs(d[0]), Math.abs(d[1]), Math.abs(d[2])); if (m > 0.5) d = d.map(x => x * 0.5 / m);
    par = [par[0] + d[0], par[1] + d[1], par[2] + d[2]]; if (!valid(par[0], par[1], par[2])) return null;
  }
  return null;
}
function spectrum(P, idx) { const n = idx.length; const vals = new Set(); const R = [];
  for (let a = 0; a < n; a++) { const ds = []; for (let b = 0; b < n; b++) if (b !== a) ds.push(d2(P, idx[a], idx[b])); ds.sort((x, y) => x - y); let c = 1; for (let k = 1; k < ds.length; k++) if (ds[k] - ds[k - 1] > 1e-7 * (1 + ds[k])) c++; R.push(c); vals.add(c); }
  return [vals.size, R]; }
const z = 2 + 2 * VI; // punto (i,j,+)
const others = []; for (let a = 0; a < 14; a++) if (a !== z && a !== z + 1) others.push(a); others.push(z + 1);
const pairs = []; for (let a = 0; a < 14; a++) for (let b = a + 1; b < 14; b++) { if (a === z || b === z) continue; if (a >= 2 && (a % 2 === 0) && b === a + 1) continue; pairs.push([a, b]); }
const seen = new Set(); let solved = 0, tried = 0; const hits = [];
function examine(par) {
  const key = par.map(x => x.toFixed(6)).join(','); if (seen.has(key)) return; seen.add(key); solved++;
  const P = buildT(par[0], par[1], par[2]);
  // subconjuntos X de las 12 intersecciones, quitando 1, 2 o 3
  const all = [...Array(14).keys()].filter(i => P[i]); const m = all.length;
  const test = (idx) => { const n = idx.length; const [s, R] = spectrum(P, idx); if (s >= n - 2) { hits.push(1); console.log(JSON.stringify({ HIT: true, n, par, idx, R })); } };
  // subconjuntos de tamaño NMIN..NMAX que contienen p y q (índices 0,1)
  const rest = all.filter(i => i >= 2);
  const rec = (start, cur) => { const n = cur.length + 2; if (n >= NMIN && n <= NMAX) test([0, 1, ...cur]); if (n >= NMAX) return; if (cur.length + (rest.length - start) + 2 < NMIN) return; for (let k = start; k < rest.length; k++) { cur.push(rest[k]); rec(k + 1, cur); cur.pop(); } };
  rec(0, []);
}
for (let i1 = 0; i1 < pairs.length; i1++) for (let i2 = i1 + 1; i2 < pairs.length; i2++) for (let i3 = i2 + 1; i3 < pairs.length; i3++) {
  const eqs = [pairs[i1], pairs[i2], pairs[i3]];
  // descartar triángulos (dependientes)
  const vs = new Set(eqs.flat()); if (vs.size === 3) continue;
  tried++;
  for (let st = 0; st < 8; st++) { const par = [Math.exp(-3 + 5.5 * rnd()), Math.exp(-3 + 5.5 * rnd()), Math.exp(-3 + 5.5 * rnd())]; if (!valid(...par)) continue; const sol = newton(par, z, eqs); if (sol) examine(sol); }
}
console.log(JSON.stringify({ viewer: VI, tried, solutions: solved, hits: hits.length }));
