"""Compara un censo (results/census_2^K.txt) con tabla_independiente.txt.
uso: python compara_censo.py ../results/census_2^36.txt tabla_independiente.txt"""
import sys


def parse(path):
    A, a, mode = {}, {}, None
    for line in open(path, encoding="utf-8"):
        p = line.split()
        if line.startswith("k "): mode = "A"; continue
        if line.startswith("n "): mode = "a"; continue
        if len(p) == 2 and p[0].isdigit() and p[1].isdigit() and mode:
            (A if mode == "A" else a)[int(p[0])] = int(p[1])
    return A, a


A1, a1 = parse(sys.argv[1]); A2, a2 = parse(sys.argv[2])
bad = 0
for name, d1, d2 in (("A(2^k)", A1, A2), ("a(n)", a1, a2)):
    common = sorted(set(d1) & set(d2))
    diff = [(x, d1[x], d2[x]) for x in common if d1[x] != d2[x]]
    bad += len(diff)
    print(f"{name}: {len(common)} entradas comunes ({common[0]}..{common[-1]}), discrepancias: {diff}")
    print(f"   solo en el censo (sin comprobar): {sorted(set(d1) - set(d2))}")
sys.exit(1 if bad else 0)
