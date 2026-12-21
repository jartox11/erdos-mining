// Recocido simulado: maximiza el nº de valores distintos de R(p) para n puntos en un retículo.
// uso: node anneal.js <tipo> <n> <W> <H> <iters> <seed>
// tipo: rect (retículo rectangular genérico: clase=(|dx|,|dy|)), sq (cuadrado: dx^2+dy^2), tri (triangular: dx^2+dx*dy+dy^2)
const [type, nS, WS, HS, itS, seedS] = process.argv.slice(2);
const n = +nS, W = +WS, H = +HS, iters = +itS; let seed = +seedS || 1;
function rnd() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }
const key = type === 'rect' ? (dx, dy) => Math.abs(dx) * 4096 + Math.abs(dy)
  : type === 'sq' ? (dx, dy) => dx * dx + dy * dy
  : (dx, dy) => dx * dx + dx * dy + dy * dy;
let px = [], py = [], occ = new Set();
while (px.length < n) { const x = Math.floor(rnd() * W), y = Math.floor(rnd() * H); if (!occ.has(x * 4096 + y)) { occ.add(x * 4096 + y); px.push(x); py.push(y); } }
function Rvals() {
  const R = new Array(n);
  for (let i = 0; i < n; i++) { const s = new Set(); for (let j = 0; j < n; j++) if (j !== i) s.add(key(px[j] - px[i], py[j] - py[i])); R[i] = s.size; }
  return R;
}
function score(R) { return new Set(R).size; }
let cur = score(Rvals()), best = cur, bestP = null;
let T0 = 1.0, T1 = 0.05;
for (let it = 0; it < iters; it++) {
  const T = T0 * Math.pow(T1 / T0, it / iters);
  const i = Math.floor(rnd() * n); const ox = px[i], oy = py[i];
  let x, y;
  if (rnd() < 0.5) { x = ox + Math.floor(rnd() * 3) - 1; y = oy + Math.floor(rnd() * 3) - 1; } else { x = Math.floor(rnd() * W); y = Math.floor(rnd() * H); }
  if (x < 0 || y < 0 || x >= W || y >= H || occ.has(x * 4096 + y)) continue;
  occ.delete(ox * 4096 + oy); occ.add(x * 4096 + y); px[i] = x; py[i] = y;
  const sc = score(Rvals());
  if (sc >= cur || rnd() < Math.exp((sc - cur) / T)) { cur = sc; if (sc > best) { best = sc; bestP = px.map((v, k) => [v, py[k]]); } }
  else { occ.delete(x * 4096 + y); occ.add(ox * 4096 + oy); px[i] = ox; py[i] = oy; }
}
console.log(JSON.stringify({ type, n, W, H, best, ratio: best / n, pts: bestP }));
