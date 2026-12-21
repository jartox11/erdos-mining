// Evaluador rápido de configuraciones filas-intervalo (retículo rectangular genérico).
// rows: array de [h,l,u]. Devuelve nº de valores distintos de R y n.  (misma semántica que rows.js)
const MARK = new Int32Array(1 << 16); let stamp = 0;
function evalFast(rows) {
  const H = rows.length; let n = 0; for (let i = 0; i < H; i++) n += rows[i][2] - rows[i][1] + 1;
  stamp++; let distinct = 0;
  for (let bi = 0; bi < H; bi++) {
    const hb = rows[bi][0], lb = rows[bi][1], ub = rows[bi][2];
    // lista de filas ordenada por dy
    const idx = []; for (let r = 0; r < H; r++) idx.push(r);
    idx.sort((p, q) => Math.abs(rows[p][0] - hb) - Math.abs(rows[q][0] - hb));
    const dys = idx.map(r => Math.abs(rows[r][0] - hb));
    for (let a = lb; a <= ub; a++) {
      let R = -1; let k = 0;
      while (k < H) {
        let k2 = k; while (k2 < H && dys[k2] === dys[k]) k2++;
        if (k2 - k === 1) { const r = rows[idx[k]]; if (a < r[1] || a > r[2]) R += r[2] - r[1] + 1; else R += Math.max(a - r[1], r[2] - a) + 1; }
        else {
          // unir intervalos plegados (pocos): inserción ordenada
          const lo = [], hi = [];
          for (let t = k; t < k2; t++) { const r = rows[idx[t]]; let x, y; if (a < r[1]) { x = r[1] - a; y = r[2] - a; } else if (a > r[2]) { x = a - r[2]; y = a - r[1]; } else { x = 0; y = Math.max(a - r[1], r[2] - a); }
            let p = lo.length; lo.push(x); hi.push(y); while (p > 0 && lo[p - 1] > x) { lo[p] = lo[p - 1]; hi[p] = hi[p - 1]; p--; } lo[p] = x; hi[p] = y; }
          let cl = lo[0], ch = hi[0];
          for (let t = 1; t < lo.length; t++) { if (lo[t] <= ch + 1) { if (hi[t] > ch) ch = hi[t]; } else { R += ch - cl + 1; cl = lo[t]; ch = hi[t]; } }
          R += ch - cl + 1;
        }
        k = k2;
      }
      if (MARK[R] !== stamp) { MARK[R] = stamp; distinct++; }
    }
  }
  return [n, distinct];
}
module.exports = { evalFast };
if (require.main === module) {
  const { evalRows } = require('./rows.js');
  const rows = [[0, 42, 89], [1, 53, 77], [2, 42, 89], [3, 53, 53]];
  console.log(evalFast(rows), evalRows(rows.map(r => ({ h: r[0], l: r[1], u: r[2] }))).distinct);
  const t0 = Date.now(); let s = 0; for (let i = 0; i < 20000; i++) s += evalFast(rows)[1]; console.log('ms/eval', (Date.now() - t0) / 20000);
}
