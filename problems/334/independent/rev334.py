#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Revisión independiente del resultado sobre el problema de Erdős #334 (G(y) para y <= 139).

Escrito SIN leer el código del autor (cover334.mjs, verify334_np.py, check334.py); solo su WRITEUP.md y el
formato de sus archivos de resultados. Método distinto del suyo:

  * números y-lisos de una ventana: CRIBA MULTIPLICATIVA (P[x] = producto de p^v_p(x) para p <= y; x es
    liso si y solo si P[x] == x). No hay generador por productos.
  * representaciones con sumando menor t < D: CONVOLUCIÓN POR FFT. r_D(n) = #{t liso, 1 <= t < D, n - t liso}
    se calcula exactamente (redondeo de una transformada real de doble precisión) para TODO n del tramo,
    pares e impares. No hay mapas de bits ni desplazamientos.
  * t_min de los n que quedan sin resolver: recorrido vectorizado por los lisos s <= n - D en orden
    decreciente, mirando n - s en una tabla de lisos < 2^25. Se hace para TODOS los n sin resolver
    (también los pares y los que tienen factor primo <= y), así que en lo muestreado no se usa el lema B.
  * pseudocuadrados negativos: rueda módulo 8*3*5*7*11*13*17*19 y filtro primo a primo (criterio de Euler).
  * parte literal: autoconvolución completa por FFT (número de representaciones de todo n < 2^24).

Para llegar más lejos en el tiempo dado hay un segundo método propio (B), más rápido y menos distinto del
del autor, que se contrasta con el anterior (A) en los superbloques donde se ejecutan los dos:

  * B: lista global de todos los 139-lisos <= 1,05·10^12 con su mayor factor primo (generada una vez por
    productos y ordenada), y OR de un patrón de bits empaquetado (numpy.packbits) por cada liso s de la
    ventana. Sigue mirando todo n (pares e impares) y sigue sin usar el lema B.

Modos:
  python rev334.py list    OUT               -> OUT/vals.npy, OUT/tags.npy (lista global para el método B)
  python rev334.py pseudo  OUT               -> OUT/pseudo.json
  python rev334.py literal OUT               -> OUT/literal.json
  python rev334.py points  OUT RESULTS_DIR   -> sumas puntuales, récords
  python rev334.py run     OUT RESULTS_DIR MINUTOS [HILOS [ETIQUETA ARCHIVO]] -> OUT/blocks*.jsonl (superbloques)
  python rev334.py exhaust OUT n y           -> búsqueda exhaustiva de n = a + b con a, b y-lisos
  python rev334.py compare OUT RESULTS_DIR   -> compara blocks.jsonl con results/blocks_y139.txt
"""
import sys, os, json, time, math, random
import numpy as np
import scipy.fft as sfft

D = 1 << 20          # mismo corte que el autor, para poder comparar U, H, sumT
TMAX = 1 << 25       # tabla de lisos pequeños para el recorrido
CH = 1 << 24         # tramo de trabajo
SB = 1 << 26         # superbloque del autor
YMAX = 139
SEED = 20261223334


def primes_upto(y):
    return [p for p in range(2, y + 1) if all(p % q for q in range(2, int(p ** 0.5) + 1))]


def low_priority():
    try:
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x40)   # IDLE_PRIORITY_CLASS
    except Exception:
        try:
            os.nice(19)
        except Exception:
            pass


# ---------------------------------------------------------------- lisos por criba multiplicativa
def smooth_mask(a, L, y, seg=1 << 16):
    """Máscara booleana de los x y-lisos de [a, a+L). x = 0 no es liso. Criba multiplicativa por trozos."""
    if a == 0:
        m = np.zeros(L, dtype=bool)
        m[1:] = smooth_mask(1, L - 1, y)
        return m
    out = np.empty(L, dtype=bool)
    hi = a + L - 1
    pp = []
    for p in primes_upto(y):
        q = p
        while q <= hi:
            pp.append((q, p))
            q *= p
    for s0 in range(0, L, seg):
        l = min(seg, L - s0)
        b = a + s0
        P = np.ones(l, dtype=np.int64)
        for q, p in pp:
            first = (-b) % q
            if first < l:
                P[first::q] *= p
        out[s0:s0 + l] = P == np.arange(b, b + l, dtype=np.int64)
    return out


def is_smooth_int(x, y):
    for p in primes_upto(y):
        while x % p == 0:
            x //= p
    return x == 1


def factor_str(x):
    out = []
    p = 2
    while p * p <= x:
        e = 0
        while x % p == 0:
            x //= p
            e += 1
        if e:
            out.append(f"{p}^{e}" if e > 1 else str(p))
        p += 1
    if x > 1:
        out.append(str(x))
    return "·".join(out) if out else "1"


# ---------------------------------------------------------------- pseudocuadrados negativos
def lemmaA_holds(M, y):
    """M = 7 (mod 8) y -M residuo cuadrático no nulo módulo cada primo impar p <= y (criterio de Euler)."""
    if M % 8 != 7:
        return False
    for p in primes_upto(y):
        if p == 2:
            continue
        if pow((-M) % p, (p - 1) // 2, p) != 1:
            return False
    return True


def mode_pseudo(out):
    t0 = time.time()
    ps = [p for p in primes_upto(YMAX) if p > 2]
    LIMIT = 1_100_000_000_000
    # tabla de clases admisibles: ok[p][r] <=> -r es residuo cuadrático no nulo mod p (por cuadrados, sin Euler)
    ok = {}
    for p in ps:
        t = np.zeros(p, dtype=bool)
        for x in range(1, p):
            t[(-x * x) % p] = True
        ok[p] = t
    # (1) fuerza bruta m = 7 (mod 8) < 2^28
    m = np.arange(7, 1 << 28, 8, dtype=np.int64)
    least_small = {}
    cur = m
    for p in ps:
        cur = cur[ok[p][cur % p]]
        least_small[p] = int(cur[0]) if len(cur) else None
    # (2) rueda
    wheel_primes = [3, 5, 7, 11, 13, 17, 19]
    W = 8
    R = np.array([7], dtype=np.int64)
    for p in wheel_primes:
        # levantar R de módulo W a módulo W*p
        cand = (R[None, :] + W * np.arange(p, dtype=np.int64)[:, None]).ravel()
        cand = cand[ok[p][cand % p]]
        R = np.sort(cand)
        W *= p
    rest = [p for p in ps if p not in wheel_primes]
    least = {p: None for p in rest}
    count = {p: 0 for p in rest}
    all_last = []                      # todos los que pasan hasta 139 por debajo de LIMIT
    kmax = LIMIT // W + 1
    step = 256
    for k0 in range(0, kmax, step):
        ks = np.arange(k0, min(k0 + step, kmax), dtype=np.int64)
        cur = (R[None, :] + W * ks[:, None]).ravel()
        cur = cur[cur < LIMIT]
        for p in rest:
            cur = cur[ok[p][cur % p]]
            if len(cur) == 0:
                break
            mn = int(cur.min())
            count[p] += len(cur)
            if least[p] is None or mn < least[p]:
                least[p] = mn
        else:
            all_last.extend(int(v) for v in cur)
    table = {}
    for p in primes_upto(YMAX):
        if p == 2:
            table[2] = 7
        elif p in wheel_primes:
            table[p] = least_small[p]
        else:
            table[p] = least[p]
            if least_small[p] is not None:
                assert least_small[p] == least[p], (p, least_small[p], least[p])
    for p, M in table.items():
        assert lemmaA_holds(M, p), (p, M)
    res = {"limit": LIMIT, "wheel": W, "residues": int(len(R)), "table": {str(p): table[p] for p in table},
           "survivors_139_below_limit": sorted(all_last), "count_per_prime": {str(p): count[p] for p in rest},
           "seconds": round(time.time() - t0, 1)}
    json.dump(res, open(os.path.join(out, "pseudo.json"), "w"), indent=1)
    for p in table:
        print(p, table[p])
    print("supervivientes hasta 139 por debajo de", LIMIT, ":", sorted(all_last))
    print("segundos", res["seconds"])


def load_stages(out):
    tab = json.load(open(os.path.join(out, "pseudo.json")))["table"]
    tab = {int(k): v for k, v in tab.items()}
    stages = []            # (y, M_prev, M)
    prev = 2
    for p in primes_upto(YMAX):
        if tab[p] != prev and (not stages or tab[p] != stages[-1][2]):
            stages.append((p, prev, tab[p]))
            prev = tab[p]
    return tab, stages


# ---------------------------------------------------------------- parte literal: autoconvolución
def mode_literal(out):
    t0 = time.time()
    N = 1 << 24
    res = {}
    for y in primes_upto(YMAX):
        f = smooth_mask(0, N, y).astype(np.float64)
        Ff = sfft.rfft(f, 2 * N)
        r = sfft.irfft(Ff * Ff, 2 * N)[:N]
        err = float(np.abs(r - np.rint(r)).max())
        zeros = np.flatnonzero(r[2:] < 0.5) + 2
        res[str(y)] = {"G_literal": int(zeros[0]) if len(zeros) else None, "n_sin_repr_bajo_2^24": int(len(zeros)),
                       "primeros": [int(v) for v in zeros[:5]], "fft_err": err, "lisos": int(f.sum())}
        print(y, res[str(y)], flush=True)
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(out, "literal.json"), "w"), indent=1)


# ---------------------------------------------------------------- tramos: FFT (A) u OR de bits (B) + recorrido
class Ctx:
    def __init__(self, y):
        self.y = y
        self.primes = primes_upto(y)
        self.small = smooth_mask(0, TMAX + 1, y)
        self.F = sfft.next_fast_len(CH + D - 1, real=True)
        self._Kf = None
        self._pats = None
        self.nT = int(self.small[1:D].sum())

    @property
    def Kf(self):
        if self._Kf is None:
            k = np.zeros(self.F, dtype=np.float64)
            k[1:D] = self.small[1:D]
            self._Kf = sfft.rfft(k)
        return self._Kf

    @property
    def pats(self):
        if self._pats is None:
            bits = self.small[:D].astype(np.uint8)
            bits[0] = 0
            PL = (D >> 3) + 8                 # múltiplo de 8: el OR se hace por palabras de 64 bits
            ps = []
            for sh in range(8):
                v = np.packbits(np.concatenate([np.zeros(sh, dtype=np.uint8), bits]))
                w = np.zeros(PL, dtype=np.uint8)
                w[:len(v)] = v
                ps.append(w.view(np.uint64))
            self._pats = ps
        return self._pats


_ctx = {}
_glob = {}


def get_ctx(y):
    if y not in _ctx:
        _ctx[y] = Ctx(y)
    return _ctx[y]


def glob_list(out):
    if "vals" not in _glob:
        _glob["vals"] = np.load(os.path.join(out, "vals.npy"), mmap_mode="r")
        _glob["tags"] = np.load(os.path.join(out, "tags.npy"), mmap_mode="r")
    return _glob["vals"], _glob["tags"]


def list_window(out, y, lo, hi):
    """y-lisos de [lo, hi) sacados de la lista global."""
    vals, tags = glob_list(out)
    i0 = int(np.searchsorted(vals, lo, side="left"))
    i1 = int(np.searchsorted(vals, hi, side="left"))
    v = np.array(vals[i0:i1])
    t = np.array(tags[i0:i1])
    return v[t <= len(primes_upto(y)) - 1]


def process_range(y, n_lo, n_hi, method="A", out=None):
    """Todo n de [n_lo, n_hi]. Devuelve estadísticas por superbloque y la lista de n sin representación hallada."""
    c = get_ctx(y)
    a0 = (n_lo // CH) * CH
    w_lo = max(1, a0 - TMAX)
    if method == "A":
        parts = []
        x = w_lo
        while x < a0:
            L = min(CH, a0 - x)
            parts.append(np.flatnonzero(smooth_mask(x, L, y)) + x)
            x += L
        S = np.concatenate(parts) if parts else np.zeros(0, dtype=np.int64)
    stats = {}
    fails = []
    info = {"fft_err": 0.0, "even_open": 0, "nonrough_open": 0, "walk_all": 0, "nonrough_beyond": 0, "chunks": 0}
    a = a0
    KW = 48
    kk = np.arange(KW, dtype=np.int64)[None, :]
    while a <= n_hi:
        info["chunks"] += 1
        wstart = max(1, a - TMAX)          # S contiene todos los lisos de [wstart, a + CH)
        if method == "A":
            new = np.flatnonzero(smooth_mask(a, CH, y)) + a
            S = np.concatenate([S[S >= a - TMAX], new])
            base = a - D + 1
            buf = np.zeros(c.F, dtype=np.float64)
            sel = S[S >= base]
            buf[sel - base] = 1.0
            r = sfft.irfft(sfft.rfft(buf) * c.Kf, c.F)[D - 1:D - 1 + CH]
            del buf
            rs = r[::37]
            info["fft_err"] = max(info["fft_err"], float(np.abs(rs - np.rint(rs)).max()))
            open_all = np.flatnonzero(r < 0.5) + a                              # r_D(n) = 0
            del r
        else:
            S = list_window(out, y, wstart, a + CH)
            pats = c.pats
            PL = 8 * len(pats[0])
            rep = np.zeros(((CH + 2 * D) >> 3) + 16, dtype=np.uint8)
            js = S[S >= a - D + 1] - a + D            # bit del propio s; el de n = s + t es js + t
            for j in js.tolist():
                b = j >> 3
                v = rep[b:b + PL].view(np.uint64)
                np.bitwise_or(v, pats[j & 7], out=v)
            segm = rep[D >> 3:(D + CH) >> 3]
            nzb = np.flatnonzero(segm != 255)
            bits = np.unpackbits(segm[nzb]).reshape(-1, 8)
            rr, cc = np.nonzero(bits == 0)
            open_all = a + nzb[rr] * 8 + cc
            open_all.sort()
        i_lo = max(n_lo, a, 2)
        i_hi = min(n_hi, a + CH - 1)
        open_n = open_all[(open_all >= i_lo) & (open_all <= i_hi)].astype(np.int64)
        if len(open_n):
            odd = (open_n & 1) == 1
            rough = np.ones(len(open_n), dtype=bool)
            for p in c.primes:
                rough &= (open_n % p) != 0
            info["even_open"] += int((~odd).sum())
            info["nonrough_open"] += int((odd & ~rough).sum())
            info["walk_all"] += int(len(open_n))
            # recorrido: s liso <= n - D decreciente, t = n - s creciente; KW pasos de una vez
            tmin = np.zeros(len(open_n), dtype=np.int64)
            pos = np.searchsorted(S, open_n - D, side="right") - 1
            act = np.arange(len(open_n))
            beyond = []
            while len(act):
                idx = pos[act][:, None] - kk
                valid = idx >= 0
                s = S[np.maximum(idx, 0)]
                t = open_n[act][:, None] - s
                inr = valid & (t <= TMAX)
                hit = inr & c.small[np.minimum(t, TMAX)]
                anyhit = hit.any(axis=1)
                first = hit.argmax(axis=1)
                ah = np.flatnonzero(anyhit)
                tmin[act[ah]] = t[ah, first[ah]]
                far = (~anyhit) & (~inr[:, -1])
                beyond.extend(int(j) for j in act[far])
                act = act[~(anyhit | far)]
                pos[act] -= KW
            assert (tmin[tmin > 0] >= D).all()
            for j in beyond:
                n = int(open_n[j])
                exhausted = (wstart == 1)       # se han mirado todos los lisos s < n
                if not rough[j] and not exhausted:
                    info["nonrough_beyond"] += 1
                    continue
                fails.append({"n": n, "lemmaA": lemmaA_holds(n, y), "exhausted_window": bool(exhausted),
                              "rough": bool(rough[j]), "note": "sin representación con t <= 2^25"})
            sbs = open_n // SB
            for sb in np.unique(sbs):
                msk = sbs == sb
                st = stats.setdefault(int(sb), [0, 0, 0, 0, 0])
                st[0] += int((msk & odd).sum())
                hm = msk & odd & rough & (tmin > 0)
                st[1] += int(hm.sum())
                if hm.any():
                    st[2] += int(tmin[hm].sum())
                    tm = tmin[hm]
                    k = int(tm.argmax())
                    if int(tm[k]) > st[3]:
                        st[3] = int(tm[k])
                        st[4] = int(open_n[hm][k])
        a += CH
    for sb in range(n_lo // SB, n_hi // SB + 1):
        stats.setdefault(sb, [0, 0, 0, 0, 0])
    return stats, fails, info


def worker(task):
    low_priority()
    y, n_lo, n_hi, tag, method, out, deadline = task
    if time.time() > deadline:
        return None
    t0 = time.time()
    stats, fails, info = process_range(y, n_lo, n_hi, method, out)
    return {"y": y, "n_lo": n_lo, "n_hi": n_hi, "tag": tag, "method": method,
            "stats": {str(k): v for k, v in stats.items()},
            "fails": fails, "info": info, "seconds": round(time.time() - t0, 2)}


def build_tasks(out, results_dir):
    tab, stages = load_stages(out)
    tasks = []

    def add(y, lo, hi, tag, method, run=4, dest=None):
        dest = tasks if dest is None else dest
        sb = lo // SB
        while sb * SB <= hi:
            e = min(hi, (sb + run) * SB - 1)
            dest.append((y, max(lo, sb * SB), e, tag, method))
            sb += run

    big = [s for s in stages if s[2] > (1 << 32)]
    # 1. bordes de las etapas grandes con el método A (FFT): los 2 últimos superbloques de cada etapa y los
    #    2 primeros de la siguiente; y lo mismo con el método B
    for meth in ("A", "B"):
        for (y, mp, m) in big:
            add(y, max(mp, (m // SB - 1) * SB), m, "fin-etapa", meth, run=2)
            add(y, mp, min(m, (mp // SB + 2) * SB - 1), "inicio-etapa", meth, run=2)
    # 2. superbloques de los récords del autor (B)
    rec = os.path.join(results_dir, "records_y139.txt")
    for line in open(rec):
        if line.startswith("#") or not line.strip():
            continue
        y, n, t = map(int, line.split())
        sb = n // SB
        st = [s for s in stages if s[0] == y][0]
        tasks.append((y, max(st[1], sb * SB), min(st[2], (sb + 1) * SB - 1), "record", "B"))
    # 3. todo por debajo de 2570169839 (lo publicado en OEIS), incluido el hueco [2^24, 2^26) (B)
    for (y, mp, m) in stages:
        if m <= (1 << 24) or m > (1 << 32):
            continue
        add(y, max(mp, 1 << 24), m, "oeis-completo", "B", run=4)
    # 4. el resto: partición de las cuatro etapas grandes en rachas de 4 superbloques, barajada con semilla
    #    fija (B); cada 60 rachas, un superbloque suelto con el método A elegido al azar
    rng = random.Random(SEED)
    runs = []
    for (y, mp, m) in big:
        add(y, mp, m, "aleatorio", "B", run=4, dest=runs)
    rng.shuffle(runs)
    for i, t in enumerate(runs):
        if i % 60 == 0:
            y, mp, m = big[rng.randrange(len(big))]
            sb = rng.randrange(mp // SB + 1, m // SB)
            tasks.append((y, sb * SB, (sb + 1) * SB - 1, "aleatorio-A", "A"))
        tasks.append(t)
    return tasks


def mode_run(out, results_dir, minutes, threads, only=None, fname="blocks.jsonl"):
    import multiprocessing as mp
    low_priority()
    tasks = build_tasks(out, results_dir)
    if only:
        tasks = [t for t in tasks if t[3] == only]
    deadline = time.time() + 60 * minutes
    path = os.path.join(out, fname)
    t0 = time.time()
    done = 0
    with open(path, "w") as fo, mp.Pool(threads) as pool:
        for res in pool.imap(worker, [t + (out, deadline) for t in tasks], chunksize=1):
            if res is None:
                continue
            fo.write(json.dumps(res) + "\n")
            fo.flush()
            done += 1
            if done % 50 == 0:
                print(f"{done} tareas, {time.time() - t0:.0f} s, última {res['tag']} y={res['y']} {res['n_lo']}", flush=True)
    print("tareas hechas", done, "de", len(tasks), "segundos", round(time.time() - t0, 1))


def mode_list(out):
    low_priority()
    t0 = time.time()
    X = 1_050_000_000_000
    vals = np.array([1], dtype=np.int64)
    tags = np.array([0], dtype=np.uint8)      # índice del mayor factor primo (1 lleva 0, como las potencias de 2)
    for i, p in enumerate(primes_upto(YMAX)):
        pv, pt = [vals], [tags]
        cur = vals
        while True:
            cur = cur[cur <= X // p] * p
            if len(cur) == 0:
                break
            pv.append(cur)
            pt.append(np.full(len(cur), i, dtype=np.uint8))
        vals = np.concatenate(pv)
        tags = np.concatenate(pt)
    enc = vals * 64 + tags
    del vals, tags
    enc.sort()
    vals = enc >> 6
    tags = (enc & 63).astype(np.uint8)
    assert (np.diff(vals) > 0).all()
    np.save(os.path.join(out, "vals.npy"), vals)
    np.save(os.path.join(out, "tags.npy"), tags)
    print("139-lisos <=", X, ":", len(vals), "segundos", round(time.time() - t0, 1))


def mode_compare(out, results_dir):
    theirs = {}
    for line in open(os.path.join(results_dir, "blocks_y139.txt")):
        if line.startswith("#") or not line.strip():
            continue
        v = list(map(int, line.split()))
        theirs[(v[0], v[1])] = v[2:]
    tab, stages = load_stages(out)
    stage_of = {s[0]: s for s in stages}
    mine = {}
    fails = []
    info_tot = {"even_open": 0, "nonrough_open": 0, "walk_all": 0, "nonrough_beyond": 0, "chunks": 0}
    fft_err = 0.0
    tags = {}
    meths = {}
    incoh = 0
    secs = 0.0
    all_lines = []
    for fn in sorted(os.listdir(out)):
        if fn.startswith("blocks") and fn.endswith(".jsonl"):
            all_lines += open(os.path.join(out, fn)).read().splitlines()
    for line in all_lines:
        r = json.loads(line)
        y = r["y"]
        secs += r["seconds"]
        fft_err = max(fft_err, r["info"]["fft_err"])
        for k in info_tot:
            info_tot[k] += r["info"][k]
        for f in r["fails"]:
            fails.append((y, f))
        for sb, st in r["stats"].items():
            sb = int(sb)
            # solo superbloques cubiertos enteros dentro de la etapa
            mp_, m_ = stage_of[y][1], stage_of[y][2]
            full_lo, full_hi = max(sb * SB, mp_), min((sb + 1) * SB - 1, m_)
            if r["n_lo"] <= full_lo and r["n_hi"] >= full_hi and sb * SB >= SB:
                if (y, sb) in mine and mine[(y, sb)] != st:
                    print("INCOHERENCIA PROPIA", y, sb, mine[(y, sb)], st)
                    incoh += 1
                if (y, sb) not in mine:
                    tags[r["tag"]] = tags.get(r["tag"], 0) + 1
                meths.setdefault((y, sb), set()).add(r["method"])
                mine[(y, sb)] = st
    bad = 0
    ints = 0
    per_y = {}
    for (y, sb), st in sorted(mine.items()):
        mp_, m_ = stage_of[y][1], stage_of[y][2]
        ints += min((sb + 1) * SB - 1, m_) - max(sb * SB, mp_) + 1
        per_y[y] = per_y.get(y, 0) + 1
        th = theirs.get((y, sb))
        if th is None:
            print("FALTA en el autor", y, sb, st)
            bad += 1
        elif th != st:
            print("DISCREPANCIA", y, sb, "autor", th, "revisor", st)
            bad += 1
    print("superbloques (y, sb) comparados:", len(mine), "de", len(theirs), "| discrepancias:", bad)
    print("por etapa:", per_y, "| por tipo de tarea:", tags)
    nA = sum(1 for v in meths.values() if "A" in v)
    nAB = sum(1 for v in meths.values() if len(v) == 2)
    print("con el método A (FFT):", nA, "| con A y B a la vez:", nAB, "| incoherencias entre A y B:", incoh)
    print("enteros cubiertos:", ints, f"({100 * ints / 1043702750999:.2f} % de [2, 1043702750999])")
    print("segundos de CPU sumados:", round(secs, 1), "| error máximo de redondeo de la FFT:", fft_err)
    print("n abiertos tras t < 2^20 recorridos:", info_tot)
    print("n sin representación hallados:")
    for y, f in sorted(fails, key=lambda z: z[1]["n"]):
        print("  y =", y, f)
    sH = sum(v[1] for v in mine.values())
    sT = sum(v[2] for v in mine.values())
    mT = max(mine.values(), key=lambda v: v[3])
    print("suma de H en la muestra:", sH, "suma de t_min:", sT, "máximo:", mT[3], "en n =", mT[4])


# ---------------------------------------------------------------- sumas puntuales y récords
def tmin_literal(n, y, small):
    """Menor t y-liso con n - t y-liso, mirando todos los t lisos <= 2^25 por división de n - t."""
    T = np.flatnonzero(small)
    rest = n - T
    for p in primes_upto(y):
        while True:
            m = rest % p == 0
            if not m.any():
                break
            rest = np.where(m, rest // p, rest)
    hit = np.flatnonzero(rest == 1)
    return int(T[hit[0]]) if len(hit) else None


def mode_points(out, results_dir):
    tab, stages = load_stages(out)
    primes = primes_upto(149)
    print("== sumas puntuales (archivo del autor) ==")
    for line in open(os.path.join(results_dir, "pointwise_y139.txt")):
        if line.startswith("#") or not line.strip():
            continue
        y, n, t = map(int, line.split())
        prev = primes[primes.index(y) - 1]
        small = smooth_mask(0, TMAX + 1, y)
        tm = tmin_literal(n, y, small)
        print(f"n={n} y={y}: t={t}={factor_str(t)}, n-t={n - t}={factor_str(n - t)}; lisos: {is_smooth_int(t, y)} "
              f"{is_smooth_int(n - t, y)}; t mínimo propio={tm} ({'OK' if tm == t else 'DISTINTO'}); "
              f"lema A con y'={prev}: {lemmaA_holds(n, prev)}")
    print("== récords del autor: t_min literal ==")
    for line in open(os.path.join(results_dir, "records_y139.txt")):
        if line.startswith("#") or not line.strip():
            continue
        y, n, t = map(int, line.split())
        small = smooth_mask(0, TMAX + 1, y)
        tm = tmin_literal(n, y, small)
        rough = all(n % p for p in primes_upto(y))
        print(f"y={y} n={n} t_autor={t} t_propio={tm} {'OK' if tm == t else 'DISTINTO'} n sin factor <= y: {rough}")


# ---------------------------------------------------------------- búsqueda exhaustiva
def all_smooth(X, y):
    arr = np.array([1], dtype=np.int64)
    for p in primes_upto(y):
        pieces = [arr]
        cur = arr
        while True:
            cur = cur[cur <= X // p] * p
            if len(cur) == 0:
                break
            pieces.append(cur)
        arr = np.concatenate(pieces)
    return arr


def mode_exhaust(out, n, y):
    low_priority()
    t0 = time.time()
    A = all_smooth(n - 1, y)
    A.sort()
    half = int(np.searchsorted(A, n // 2, side="right"))
    B = (n - A[:half])[::-1]                 # creciente; todos en [n/2, n-1]
    idx = np.searchsorted(A, B)
    idx[idx >= len(A)] = len(A) - 1
    hits = B[A[idx] == B]
    res = {"n": n, "y": y, "lisos_menores_que_n": int(len(A)), "lisos_t_hasta_n/2": half,
           "representaciones": int(len(hits)), "ejemplo": [int(n - hits[0]), int(hits[0])] if len(hits) else None,
           "seconds": round(time.time() - t0, 1)}
    print(res, flush=True)
    with open(os.path.join(out, "exhaust.jsonl"), "a") as fo:
        fo.write(json.dumps(res) + "\n")


if __name__ == "__main__":
    mode = sys.argv[1]
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == "pseudo":
        mode_pseudo(out)
    elif mode == "literal":
        mode_literal(out)
    elif mode == "points":
        mode_points(out, sys.argv[3])
    elif mode == "run":
        # python rev334.py run OUT RESULTS MINUTOS HILOS [solo_esta_etiqueta archivo_de_salida]
        mode_run(out, sys.argv[3], float(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 3,
                 sys.argv[6] if len(sys.argv) > 6 else None, sys.argv[7] if len(sys.argv) > 7 else "blocks.jsonl")
    elif mode == "compare":
        mode_compare(out, sys.argv[3])
    elif mode == "list":
        mode_list(out)
    elif mode == "exhaust":
        mode_exhaust(out, int(sys.argv[3]), int(sys.argv[4]))
    elif mode == "one":      # prueba: python rev334.py one OUT y n_lo n_hi
        low_priority()
        t0 = time.time()
        print(process_range(int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], out), time.time() - t0)
