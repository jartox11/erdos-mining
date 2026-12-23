// Erdos #820 -- second, independent determination of H(n) and of its least partner k (Node.js, BigInt).
//
// usage:  node second820.mjs NMIN NMAX [R M]      (only the n with n % M == R; default: all)
// output: one line "n H k pairs exact" per n
//
// Written after h820.py, on purpose with a different enumeration and a different exact test:
//   * pairs are enumerated by their product.  If gcd(k^n-1, l^n-1) = 1 then P | k*l (Lemma 1), so k*l = m*P
//     for some m >= 1; every divisor l of m*P is b*e with b | P and e | m.  For a bound L, the pairs with
//     l <= L are those with m*P < L^2, l a divisor of m*P, sqrt(m*P) < l <= L, k = m*P/l >= 2.
//   * a pair is rejected only by an explicit q > 1 with k^n = l^n = 1 (mod q), or by the exact gcd;
//   * the exact gcd is taken on the two integers k^n - 1 and l^n - 1 themselves, by the function gcdBig below
//     (BigInt arithmetic of V8; h820.py uses Python's math.gcd).
// The bound L grows by doubling steps; inside a step the pairs are tested in increasing order of (l, k), so the
// first pair with gcd 1 has the least l and, for that l, the least k.

const NMIN = Number(process.argv[2]), NMAX = Number(process.argv[3]);
const R = process.argv[4] === undefined ? 0 : Number(process.argv[4]);
const M = process.argv[5] === undefined ? 1 : Number(process.argv[5]);
const IMAX = 200;

const LIM = IMAX * NMAX + 2;
const comp = new Uint8Array(LIM + 1);
comp[0] = comp[1] = 1;
for (let i = 2; i * i <= LIM; i++) if (!comp[i]) for (let j = i * i; j <= LIM; j += i) comp[j] = 1;
const isPrime = (x) => !comp[x];

function divisorsOf(n) {
  const out = [];
  for (let d = 1; d * d <= n; d++) if (n % d === 0) { out.push(d); if (d * d !== n) out.push(n / d); }
  return out.sort((a, b) => a - b);
}
function isqrt(N) {            // floor of the square root of a BigInt
  if (N < 2n) return N;
  let x = 1n << BigInt((N.toString(2).length + 1) >> 1);
  for (;;) { const y = (x + N / x) >> 1n; if (y >= x) return x; x = y; }
}
function gcdNum(a, b) { while (b) { [a, b] = [b, a % b]; } return a; }
function powmod(b, e, q) {     // numbers; q < 2^26 so every product is below 2^53
  let r = 1; b %= q;
  while (e > 0) { if (e & 1) r = (r * b) % q; b = (b * b) % q; e = Math.floor(e / 2); }
  return r;
}
// gcd of two positive BigInts.  Lehmer's scheme: the leading 124 bits of a and b drive a run of Euclidean
// steps whose combined effect is a matrix (A B; C D) of determinant +-1, which is then applied to (a, b) with
// four multiplications by one-word numbers.  Whatever the matrix, det = +-1 keeps gcd(a, b) unchanged, and so
// do sign changes and swaps; the leading-digit conditions only matter for speed.  (V8's own a % b costs far
// more than linear time on long operands, even when the quotient is tiny.)
function gcdBig(a, b) {
  if (a < b) { const t = a; a = b; b = t; }
  const TOP = 124;
  let sh = Math.max(0, 4 * a.toString(16).length - TOP);
  if (sh < 2000) { while (b) { const t = a % b; a = b; b = t; } return a; }
  const LOW = 1n << 120n;
  for (;;) {
    if (b === 0n) return a;
    let x = a >> BigInt(sh);
    while (sh > 0 && x < LOW) {
      sh -= Math.min(sh, TOP - (x === 0n ? 0 : 4 * x.toString(16).length));
      x = a >> BigInt(sh);
    }
    if (sh === 0) { while (b) { const t = a % b; a = b; b = t; } return a; }
    let y = b >> BigInt(sh);
    let A = 1n, B = 0n, C = 0n, D = 1n;
    for (;;) {
      if (y + C === 0n || y + D === 0n) break;
      const q = (x + A) / (y + C);
      if (q !== (x + B) / (y + D)) break;
      let T = A - q * C; A = C; C = T;
      T = B - q * D; B = D; D = T;
      T = x - q * y; x = y; y = T;
    }
    if (B === 0n) { const t = a % b; a = b; b = t; }
    else {
      const na = A * a + B * b, nb = C * a + D * b;
      a = na < 0n ? -na : na; b = nb < 0n ? -nb : nb;
    }
    if (a < b) { const t = a; a = b; b = t; }
  }
}
const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
function lowerBound(arr, v) {  // first index with arr[i] >= v
  let lo = 0, hi = arr.length;
  while (lo < hi) { const mid = (lo + hi) >> 1; if (arr[mid] < v) lo = mid + 1; else hi = mid; }
  return lo;
}
function products(ps) { let a = [1n]; for (const p of ps) a = a.concat(a.map((x) => x * BigInt(p))); return a; }

function solve(n) {
  const divs = divisorsOf(n);
  const primes = divs.map((d) => d + 1).filter(isPrime);
  let P = 1n; for (const p of primes) P *= BigInt(p);
  // filter moduli (any q > 1 is legitimate: the rejection test is explicit)
  const idx = new Map();
  for (const d of divs) for (let i = 1; i <= IMAX; i++) {
    const q = i * d + 1;
    if (isPrime(q)) { const ix = (q - 1) / gcdNum(n, q - 1); if (ix > 1) idx.set(q, ix); }
  }
  const Q = [...idx.keys()].sort((a, b) => idx.get(a) - idx.get(b) || a - b);
  // divisors of P: one sorted list, or two halves
  const split = primes.length > 16 ? primes.length >> 1 : 0;
  const X = products(primes.slice(0, split));
  const Y = products(primes.slice(split)).sort(cmp);
  function pushDivisors(lo, hi, e, N, out) {         // all b | P with lo < b <= hi; pair l = b*e, k = N/l
    for (const x of X) {
      const bh = hi / x; if (bh < 1n) continue;
      const bl = lo / x + 1n; if (bh < bl) continue;
      for (let i = lowerBound(Y, bl); i < Y.length && Y[i] <= bh; i++) {
        const l = x * Y[i] * e, k = N / l;
        if (k >= 2n) out.push([l, k]);
      }
    }
  }
  const L0 = isqrt(P);
  let step = L0 >> BigInt(Math.max(0, primes.length - 4)); if (step < 1n) step = 1n;
  let Lprev = L0, pairs = 0, exact = 0;
  const nB = BigInt(n);
  for (;;) {
    const L = Lprev + step;
    const list = [];
    for (let m = 1; BigInt(m) * P < L * L; m++) {
      const N = BigInt(m) * P;
      const s = isqrt(N);                       // l*l > N  <=>  l > s
      const lo = s > Lprev ? s : Lprev;
      if (L <= lo) continue;
      for (const e of divisorsOf(m)) {
        const eB = BigInt(e);
        pushDivisors(lo / eB, L / eB, eB, N, list);   // b*e > lo <=> b > floor(lo/e);  b*e <= L <=> b <= floor(L/e)
      }
    }
    list.sort((a, b) => cmp(a[0], b[0]) || cmp(a[1], b[1]));
    let lastL = -1n, lastK = -1n, Ql = null, xl = null;
    for (const [l, k] of list) {
      if (l === lastL && k === lastK) continue;       // the same pair reached through two (b, e)
      if (l !== lastL) { Ql = null; xl = null; }
      lastL = l; lastK = k;
      if (Ql === null) Ql = Q.filter((q) => powmod(Number(l % BigInt(q)), n, q) === 1);
      let dead = false;
      for (const q of Ql) if (powmod(Number(k % BigInt(q)), n, q) === 1) { dead = true; break; }
      if (!dead) {
        exact++;
        if (xl === null) xl = l ** nB - 1n;
        if (gcdBig(xl, k ** nB - 1n) === 1n) return `${n} ${l} ${k} ${pairs} ${exact}`;
      }
      pairs++;
    }
    Lprev = L; step *= 2n;
  }
}

for (let n = NMIN; n <= NMAX; n++) if (n % M === R) console.log(solve(n));
