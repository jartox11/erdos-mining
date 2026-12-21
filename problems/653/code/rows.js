// Configuraciones "filas-intervalo" en el retículo rectangular genérico Z x eta*Z (eta^2 irracional):
// dos vectores tienen la misma longitud  <=>  (|dx|,|dy|) coinciden.
// fila = {h, l, u}: puntos (x, h) con l<=x<=u.   R(a,b) = nº de claves (|x-a|,|h-h_b|) distintas, sin contar el propio punto.
function evalRows(rows) {
  // devuelve {n, distinct, vals:[...]} ; filas con la misma h no deben solaparse
  let n = 0; for (const r of rows) n += r.u - r.l + 1;
  const seen = new Set(); const H = rows.length; const all = [];
  for (let bi = 0; bi < H; bi++) {
    const rb = rows[bi];
    // agrupar filas por dy
    const groups = new Map();
    for (const r of rows) { const dy = Math.abs(r.h - rb.h); if (!groups.has(dy)) groups.set(dy, []); groups.get(dy).push(r); }
    const glist = [...groups.entries()];
    for (let a = rb.l; a <= rb.u; a++) {
      let R = -1;
      for (const [dy, rs] of glist) {
        const iv = [];
        for (const r of rs) { let lo, hi; if (a < r.l) { lo = r.l - a; hi = r.u - a; } else if (a > r.u) { lo = a - r.u; hi = a - r.l; } else { lo = 0; hi = Math.max(a - r.l, r.u - a); } iv.push([lo, hi]); }
        iv.sort((p, q) => p[0] - q[0]);
        let cl = iv[0][0], ch = iv[0][1];
        for (let k = 1; k < iv.length; k++) { if (iv[k][0] <= ch + 1) { if (iv[k][1] > ch) ch = iv[k][1]; } else { R += ch - cl + 1; cl = iv[k][0]; ch = iv[k][1]; } }
        R += ch - cl + 1;
      }
      seen.add(R); all.push(R);
    }
  }
  return { n, distinct: seen.size, vals: all };
}
module.exports = { evalRows };
if (require.main === module) {
  const [HS, nminS, nmaxS, itS, seedS, hmaxS] = process.argv.slice(2);
  const H = +HS, nmin = +nminS, nmax = +nmaxS, iters = +itS, hmax = +(hmaxS || 2 * H); let seed = +seedS || 1;
  const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
  const ri = (k) => Math.floor(rnd() * k);
  const X = nmax; // rango de x
  let rows = [];
  for (let i = 0; i < H; i++) { const len = Math.floor(nmin / H) + ri(10); const l = ri(Math.floor(X / 2)); rows.push({ h: ri(hmax + 1), l, u: l + len }); }
  const valid = (rs) => { for (let i = 0; i < rs.length; i++) { if (rs[i].u < rs[i].l) return false; for (let j = 0; j < i; j++) if (rs[i].h === rs[j].h && !(rs[i].u < rs[j].l - 1 || rs[j].u < rs[i].l - 1)) return false; } return true; };
  const sc = (rs) => { if (!valid(rs)) return -1; const e = evalRows(rs); if (e.n < nmin || e.n > nmax) return -1; return e.distinct / e.n; };
  while (sc(rows) < 0) { rows = []; for (let i = 0; i < H; i++) { const len = Math.floor(nmin / H) + ri(10); const l = ri(Math.floor(X / 2)); rows.push({ h: ri(hmax + 1), l, u: l + len }); } }
  let cur = sc(rows), best = cur, bestRows = JSON.parse(JSON.stringify(rows));
  for (let it = 0; it < iters; it++) {
    const T = 0.02 * Math.pow(0.02, it / iters);
    const i = ri(H); const old = { ...rows[i] }; const m = ri(6);
    const step = rnd() < 0.5 ? 1 : 1 + ri(12);
    if (m === 0) rows[i].l += (rnd() < 0.5 ? -step : step);
    else if (m === 1) rows[i].u += (rnd() < 0.5 ? -step : step);
    else if (m === 2) { const d = (rnd() < 0.5 ? -step : step); rows[i].l += d; rows[i].u += d; }
    else if (m === 3) rows[i].h = ri(hmax + 1);
    else if (m === 4) { rows[i].h += (rnd() < 0.5 ? -1 : 1); if (rows[i].h < 0 || rows[i].h > hmax) rows[i].h = old.h; }
    else { const j = ri(H); const t = rows[i].h; rows[i].h = rows[j].h; rows[j].h = t; }
    const s = sc(rows);
    if (s >= 0 && (s >= cur || rnd() < Math.exp((s - cur) / T))) { cur = s; if (s > best) { best = s; bestRows = JSON.parse(JSON.stringify(rows)); } }
    else { if (m === 5) { /* deshacer intercambio */ const e2 = rows.findIndex((r, k) => k !== i && r.h === old.h && rows[i].h !== old.h); } rows = rows.map((r, k) => k === i ? old : r); if (m === 5) { /* restaurar desde copia */ } }
    if (m === 5 && !(s >= 0 && s >= cur)) { /* el intercambio pudo quedar a medias: recomputar desde best si inválido */ if (sc(rows) < 0) rows = JSON.parse(JSON.stringify(bestRows)); cur = sc(rows); }
  }
  const e = evalRows(bestRows);
  console.log(JSON.stringify({ H, n: e.n, distinct: e.distinct, ratio: best, rows: bestRows.sort((p, q) => p.h - q.h || p.l - q.l) }));
}
