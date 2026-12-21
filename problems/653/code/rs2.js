// Recocido con reinicios sobre filas-intervalo usando evalFast. uso: node rs2.js H nmin nmax iters seed hmax
const { evalFast } = require('./rows2.js');
const [HS, nminS, nmaxS, itS, seedS, hmaxS] = process.argv.slice(2);
const H = +HS, nmin = +nminS, nmax = +nmaxS, iters = +itS, hmax = +(hmaxS || H + 2); let seed = +seedS || 1;
const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const ri = (k) => Math.floor(rnd() * k);
const clone = (rs) => rs.map(r => [r[0], r[1], r[2]]);
const valid = (rs) => { for (let i = 0; i < rs.length; i++) { if (rs[i][2] < rs[i][1] || rs[i][1] < 0 || rs[i][2] > 4000) return false; for (let j = 0; j < i; j++) if (rs[i][0] === rs[j][0] && !(rs[i][2] < rs[j][1] - 1 || rs[j][2] < rs[i][1] - 1)) return false; } return true; };
const sc = (rs) => { if (!valid(rs)) return -1; const e = evalFast(rs); if (e[0] < nmin || e[0] > nmax) return -1; return e[1] / e[0]; };
function randomRows() { const rows = []; for (let i = 0; i < H; i++) { const len = rnd() < 0.25 ? 0 : Math.floor((nmin / H) * (0.3 + 1.6 * rnd())); const l = 100 + ri(Math.floor(nmax / 3)); rows.push([ri(hmax + 1), l, l + len]); } return rows; }
let gbest = -1, gbestRows = null;
const restarts = 8, per = Math.floor(iters / restarts);
for (let rs_ = 0; rs_ < restarts; rs_++) {
  let rows = randomRows(); let guard = 0; while (sc(rows) < 0 && guard++ < 100000) rows = randomRows();
  let cur = sc(rows); if (cur < 0) continue;
  for (let it = 0; it < per; it++) {
    const T = 0.02 * Math.pow(0.005, it / per);
    const save = clone(rows); const i = ri(H); const m = ri(8);
    const step = rnd() < 0.6 ? 1 : 1 + ri(12); const d = (rnd() < 0.5 ? -step : step);
    if (m === 0) rows[i][1] += d; else if (m === 1) rows[i][2] += d; else if (m === 2) { rows[i][1] += d; rows[i][2] += d; }
    else if (m === 3) rows[i][0] = ri(hmax + 1); else if (m === 4) rows[i][0] += (rnd() < 0.5 ? -1 : 1);
    else if (m === 5) { const j = ri(H); const t = rows[i][0]; rows[i][0] = rows[j][0]; rows[j][0] = t; }
    else if (m === 6) { rows[i][1] -= d; rows[i][2] += d; }
    else { const j = ri(H); rows[i][1] += d; rows[j][2] -= d; }
    if (rows[i][0] < 0 || rows[i][0] > hmax) { rows = save; continue; }
    const s = sc(rows);
    if (s >= 0 && (s >= cur || rnd() < Math.exp((s - cur) / T))) { cur = s; if (s > gbest) { gbest = s; gbestRows = clone(rows); } } else rows = save;
  }
}
const e = evalFast(gbestRows); const m0 = Math.min(...gbestRows.map(r => r[1]));
console.log(JSON.stringify({ H, n: e[0], distinct: e[1], ratio: gbest, rows: gbestRows.sort((p, q) => p[0] - q[0] || p[1] - q[1]).map(r => [r[0], r[1] - m0, r[2] - m0]) }));
