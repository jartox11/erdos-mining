// Arreglos de segmentos en un retículo (Z^2: norma x^2+y^2; A2: norma x^2+xy+y^2), con evaluación exacta por fuerza bruta.
// segmento = [bx, by, dir, len, step]: puntos (bx,by) + k*step*DIRS[dir], k=0..len-1.
const LAT = process.argv[2] || 'sq';
const DIRS = LAT === 'sq' ? [[1, 0], [0, 1], [1, 1], [1, -1]] : [[1, 0], [0, 1], [1, -1], [1, 1], [2, -1], [1, -2]]; // A2: 3 cortas + 3 largas
const norm = LAT === 'sq' ? (x, y) => x * x + y * y : (x, y) => x * x + x * y + y * y;
function points(segs) { const m = new Map(); for (const s of segs) { const d = DIRS[s[2]]; for (let k = 0; k < s[3]; k++) { const x = s[0] + k * s[4] * d[0], y = s[1] + k * s[4] * d[1]; m.set(x * 100003 + y, [x, y]); } } return [...m.values()]; }
function evalPts(P) { const n = P.length; const vals = new Set(); const R = [];
  for (let i = 0; i < n; i++) { const s = new Set(); const xi = P[i][0], yi = P[i][1]; for (let j = 0; j < n; j++) if (j !== i) s.add(norm(P[j][0] - xi, P[j][1] - yi)); vals.add(s.size); R.push(s.size); }
  return { n, distinct: vals.size, R }; }
module.exports = { DIRS, points, evalPts, norm };
if (require.main === module) {
  const [, , , KS, nminS, nmaxS, itS, seedS, modeS] = process.argv; const K = +KS, nmin = +nminS, nmax = +nmaxS, iters = +itS; let seed = +seedS || 1; const star = modeS === 'star';
  const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }; const ri = k => Math.floor(rnd() * k);
  const clone = s => s.map(r => r.slice());
  const sc = segs => { const P = points(segs); if (P.length < nmin || P.length > nmax) return -1; const e = evalPts(P); return e.distinct / e.n; };
  const rndSeg = () => { const dir = ri(DIRS.length); const len = 1 + ri(Math.floor(2 * nmin / K)); if (star) { return [0, 0, dir, len, 1, -ri(len)]; } return [ri(40) - 20, ri(40) - 20, dir, len, 1, 0]; };
  // en modo estrella el segmento pasa por el origen: base = off*step*dir
  const norml = segs => star ? segs.map(s => { const d = DIRS[s[2]]; return [s[5] * s[4] * d[0], s[5] * s[4] * d[1], s[2], s[3], s[4], s[5]]; }) : segs;
  let gbest = -1, gb = null;
  for (let rs = 0; rs < 4; rs++) {
    let segs = []; let cur = -1, guard = 0; while (cur < 0 && guard++ < 5000) { segs = []; for (let i = 0; i < K; i++) segs.push(rndSeg()); cur = sc(norml(segs)); }
    if (cur < 0) continue; const per = Math.floor(iters / 4);
    for (let it = 0; it < per; it++) {
      const T = 0.02 * Math.pow(0.01, it / per); const save = clone(segs); const i = ri(K); const m = ri(star ? 4 : 6); const d = (rnd() < 0.5 ? -1 : 1) * (rnd() < 0.6 ? 1 : 1 + ri(6));
      if (m === 0) segs[i][3] = Math.max(1, segs[i][3] + d); else if (m === 1) { if (star) segs[i][5] += d; else { const v = DIRS[segs[i][2]]; segs[i][0] += d * v[0]; segs[i][1] += d * v[1]; } }
      else if (m === 2) segs[i][2] = ri(DIRS.length); else if (m === 3) { if (star) { segs[i][5] -= d; segs[i][3] = Math.max(1, segs[i][3] + d); } else segs[i][4] = 1 + ri(2); }
      else if (m === 4) segs[i][0] += d; else segs[i][1] += d;
      const s = sc(norml(segs)); if (s >= 0 && (s >= cur || rnd() < Math.exp((s - cur) / T))) { cur = s; if (s > gbest) { gbest = s; gb = clone(norml(segs)); } } else segs = save;
    }
  }
  const e = evalPts(points(gb)); console.log(JSON.stringify({ LAT, K, n: e.n, distinct: e.distinct, ratio: gbest, segs: gb }));
}
