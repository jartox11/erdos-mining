// Reexamina cada solución incluyendo puntos de tangencia (y=0) y prueba todos los subconjuntos de tamaño 11..13.
const L = require('fs').readFileSync('out/hits11.jsonl', 'utf8').trim().split('\n').map(JSON.parse);
const IJ = [[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2]];
const seen = new Set(); const best = {};
for (const h of L) { const k = h.par.map(x => x.toFixed(6)).join(','); if (seen.has(k)) continue; seen.add(k);
  const [u, v, w] = h.par; const r2 = [1, u], s2 = [1, v, w]; const P = [[0, 0], [1, 0]];
  for (const [i, j] of IJ) { const x = (r2[i] - s2[j] + 1) / 2; const y2 = r2[i] - x * x; if (y2 > 1e-7) { const y = Math.sqrt(y2); P.push([x, y]); P.push([x, -y]); } else if (y2 > -1e-7) P.push([x, 0]); }
  const m = P.length; const d2 = (a, b) => (P[a][0] - P[b][0]) ** 2 + (P[a][1] - P[b][1]) ** 2;
  const spec = idx => { const vals = new Set(); const R = []; for (const a of idx) { const ds = idx.filter(b => b !== a).map(b => d2(a, b)).sort((x, y) => x - y); let c = 1; for (let t = 1; t < ds.length; t++) if (ds[t] - ds[t - 1] > 1e-7 * (1 + ds[t])) c++; R.push(c); vals.add(c); } return [vals.size, R]; };
  const rest = [...Array(m).keys()].slice(2);
  const rec = (st, cur) => { const n = cur.length + 2; if (n >= 11) { const [s, R] = spec([0, 1, ...cur]); if (!best[n] || s > best[n].s) best[n] = { s, par: h.par, idx: [0, 1, ...cur], R, m }; } if (n >= 13) return; for (let t = st; t < rest.length; t++) { cur.push(rest[t]); rec(t + 1, cur); cur.pop(); } };
  rec(0, []);
}
console.log(seen.size, JSON.stringify(best));
