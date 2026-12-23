# Erdos #423 - revision independiente. Comparacion de listas de huecos.
#
#   python compara423.py descarga <carpeta>            baja https://oeis.org/A048973/b048973.txt y guarda su SHA-256
#   python compara423.py compara <lista.txt> <b048973.txt> <checkpoint.json>
#       lista.txt: un hueco por linea (salida de denso423.mjs o etapas423.mjs)
import hashlib
import json
import sys
import urllib.request

URL = "https://oeis.org/A048973/b048973.txt"


def descarga(carpeta):
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (script de comprobacion)"})
    data = urllib.request.urlopen(req, timeout=60).read()
    sha = hashlib.sha256(data).hexdigest()
    with open(carpeta + "/b048973.txt", "wb") as f:
        f.write(data)
    with open(carpeta + "/b048973.txt.sha256", "w") as f:
        f.write(sha + "  b048973.txt\n")
    print(f"{URL}: {len(data)} bytes, sha256={sha}")


def lee_bfile(path):
    vals = []
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        n, v = line.split()[:2]
        vals.append(int(v))
        assert int(n) == len(vals), "indices del b-file no consecutivos"
    return vals


def primera_diferencia(a, b):
    for k, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return k, x, y
    return None


def compara(lista, bfile, checkpoint):
    raw = open(lista, "rb").read()
    mia = [int(x) for x in raw.split()]
    assert all(mia[k] < mia[k + 1] for k in range(len(mia) - 1))
    print(f"lista propia: {len(mia)} huecos, maximo {mia[-1]}, sha256(archivo)={hashlib.sha256(raw).hexdigest()}")

    oe = lee_bfile(bfile)
    print(f"OEIS b048973: {len(oe)} terminos, maximo {oe[-1]}")
    cota = 10 ** 8
    mia_o = [h for h in mia if h < cota]
    print(f"  huecos propios < 10^8: {len(mia_o)}; iguales a OEIS: {mia_o == oe}")
    if mia_o != oe:
        print("  PRIMERA DIFERENCIA (indice, propio, OEIS):", primera_diferencia(mia_o, oe), "longitudes", len(mia_o), len(oe))
        print("  solo en la lista propia:", sorted(set(mia_o) - set(oe))[:20])
        print("  solo en OEIS:", sorted(set(oe) - set(mia_o))[:20])

    ck = json.load(open(checkpoint))
    T, hk = ck["T"], ck["holes"]
    assert all(hk[k] < hk[k + 1] for k in range(len(hk) - 1)), "checkpoint no creciente"
    assert hk[-1] < T
    print(f"checkpoint: T={T}, {len(hk)} huecos")
    print(f"  huecos del checkpoint < 10^8: {sum(1 for h in hk if h < cota)}; iguales a OEIS: {[h for h in hk if h < cota] == oe}")
    return mia, hk, T


def compara_prefijo(mia, hk, T, cota_mia):
    """cota_mia: la lista propia contiene todos los huecos <= cota_mia."""
    c = min(cota_mia, T - 1)
    a = [h for h in mia if h <= c]
    b = [h for h in hk if h <= c]
    txt = ("\n".join(map(str, a)) + "\n").encode()
    print(f"prefijo comun 1..{c}: propios={len(a)} checkpoint={len(b)} iguales={a == b} sha256(lista propia <= cota)={hashlib.sha256(txt).hexdigest()}")
    if a != b:
        print("  PRIMERA DIFERENCIA (indice, propio, checkpoint):", primera_diferencia(a, b))
        print("  solo en la lista propia:", sorted(set(a) - set(b))[:20])
        print("  solo en el checkpoint:", sorted(set(b) - set(a))[:20])
    k = 1
    fila = []
    while 2 ** k <= c:
        fila.append(f"{k}:{sum(1 for h in a if h <= 2 ** k)}")
        k += 1
    print("  H(2^k) propio: " + " ".join(fila))


if __name__ == "__main__":
    if sys.argv[1] == "descarga":
        descarga(sys.argv[2])
    else:
        mia, hk, T = compara(sys.argv[2], sys.argv[3], sys.argv[4])
        compara_prefijo(mia, hk, T, int(sys.argv[5]))
