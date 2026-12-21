// Búsqueda (recocido con reinicios) sobre configuraciones filas-intervalo. uso: node rowsearch.js H nmin nmax iters seed hmax
const { evalRows } = require('./rows.js');
const [HS, nminS, nmaxS, itS, seedS, hmaxS] = process.argv.slice(2);
const H = +HS, nmin = +nminS, nmax = +nmaxS, iters = +itS, hmax = +(hmaxS || H + 2); let seed = +seedS || 1;
const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const ri = (k) => Math.floor(rnd() * k);
const clone = (rs) => rs.map(r => ({ h: r.h, l: r.l, u: r.u }));
const valid = (rs) => { for (let i = 0; i < rs.length; i++) { if (rs[i].u < rs[i].l) return false; for (let j = 0; j < i; j++) if (rs[i].h === rs[j].h && !(rs[i].u < rs[j].l - 1 || rs[j].u < rs[i].l - 1)) return false; } return true; };
const sc = (rs) => { if (!valid(rs)) return -1; const e = evalRows(rs); if (e.n < nmin || e.n > nmax) return -1; return e.distinct / e.n; };
function randomRows() { const rows = []; for (let i = 0; i < H; i++) { const len = rnd() < 0.3 ? 0 : Math.floor((nmin / H) * (0.3 + 1.6 * rnd())); const l = ri(Math.floor(nmax / 3)); rows.push({ h: ri(hmax + 1), l, u: l + len }); } return rows; }
let gbest = -1, gbestRows = null;
const restarts = 6, per = Math.floor(iters / restarts);
for (let rs_ = 0; rs_ < restarts; rs_++) {
  let rows = randomRows(); let guard = 0; while (sc(rows) < 0 && guard++ < 10000) rows = randomRows();
  let cur = sc(rows); if (cur < 0) continue;
  for (let it = 0; it < per; it++) {
    const T = 0.03 * Math.pow(0.01, it / per);
    const save = clone(rows); const i = ri(H); const m = ri(7);
    const step = rnd() < 0.6 ? 1 : 1 + ri(10); const d = (rnd() < 0.5 ? -step : step);
    if (m === 0) rows[i].l += d; else if (m === 1) rows[i].u += d; else if (m === 2) { rows[i].l += d; rows[i].u += d; }
    else if (m === 3) rows[i].h = ri(hmax + 1); else if (m === 4) rows[i].h += (rnd() < 0.5 ? -1 : 1);
    else if (m === 5) { const j = ri(H); const t = rows[i].h; rows[i].h = rows[j].h; rows[j].h = t; }
    else { rows[i].l -= d; rows[i].u += d; }
    if (rows[i].h < 0 || rows[i].h > hmax) { rows = save; continue; }
    const s = sc(rows);
    if (s >= 0 && (s >= cur || rnd() < Math.exp((s - cur) / T))) { cur = s; if (s > gbest) { gbest = s; gbestRows = clone(rows); } } else rows = save;
  }
}
const e = evalRows(gbestRows);
console.log(JSON.stringify({ H, n: e.n, distinct: e.distinct, ratio: gbest, rows: gbestRows.sort((p, q) => p.h - q.h || p.l - q.l).map(r => [r.h, r.l, r.u]) }));
